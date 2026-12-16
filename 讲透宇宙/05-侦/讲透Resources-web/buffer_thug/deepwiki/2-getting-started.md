<!-- source: DeepWiki mcp.deepwiki.com · repo buffer/thug · page 2 Getting Started · fetched 2026-11-16 -->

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


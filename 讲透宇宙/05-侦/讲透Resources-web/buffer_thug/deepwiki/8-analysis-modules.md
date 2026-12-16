<!-- source: DeepWiki mcp.deepwiki.com · repo buffer/thug · page 8 Analysis Modules · fetched 2026-11-16 -->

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


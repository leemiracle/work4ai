<!-- source: DeepWiki mcp.deepwiki.com · repo buffer/thug · page 4 Core Analysis Engine · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo buffer/thug · page 9 Extensibility · fetched 2026-11-16 -->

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


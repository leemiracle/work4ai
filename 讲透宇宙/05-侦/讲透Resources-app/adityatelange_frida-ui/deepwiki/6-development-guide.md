<!-- source: DeepWiki mcp.deepwiki.com · repo adityatelange/frida-ui · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [frida_ui/__init__.py](frida_ui/__init__.py)
- [setup.py](setup.py)

</details>



This guide is intended for developers who want to contribute to or modify frida-ui. It covers the package structure, development environment setup, and key extension points for adding functionality.

For general usage instructions, see [Getting Started](#2). For details on the backend architecture, see [Backend Architecture](#4). For frontend architecture details, see [Frontend Architecture](#3).

---

## Package Structure

The frida-ui project follows standard Python package conventions with a specific directory layout designed for distribution via PyPI.

### Directory Layout

```mermaid
graph TB
    Root["frida-ui/<br/>(Repository Root)"]
    
    Root --> Setup["setup.py<br/>Package Configuration"]
    Root --> ReadMe["README.md<br/>Documentation"]
    Root --> GitIgnore[".gitignore<br/>VCS Exclusions"]
    
    Root --> FridaUI["frida_ui/<br/>(Python Package)"]
    
    FridaUI --> InitPy["__init__.py<br/>Package Metadata"]
    FridaUI --> ServerPy["server.py<br/>FastAPI Application"]
    FridaUI --> StaticDir["static/<br/>(Bundled Assets)"]
    FridaUI --> ModulesDir["modules/<br/>(Backend Logic)"]
    
    StaticDir --> IndexHTML["index.html"]
    StaticDir --> ScriptJS["script.js"]
    StaticDir --> StylesCSS["styles.css"]
    StaticDir --> FaviconICO["favicon.ico"]
    
    ModulesDir --> FridaMgr["frida_manager.py"]
    ModulesDir --> CodeShare["codeshare.py"]
    
    Setup -.defines.-> EntryPoint["Console Script<br/>'frida-ui' command"]
    EntryPoint -.executes.-> ServerMain["server:main()"]
    
    Setup -.bundles.-> StaticDir
    Setup -.specifies.-> Dependencies["Dependencies<br/>- fastapi<br/>- uvicorn<br/>- frida<br/>- pydantic"]
```

**Sources:** [setup.py:1-44](), [frida_ui/__init__.py:1-4](), [README.md:1-215]()

### Package Configuration (setup.py)

The [setup.py:1-44]() file defines the package metadata, dependencies, and installation behavior:

| Configuration | Value/Purpose |
|--------------|---------------|
| **Package Name** | `frida-ui` |
| **Version Source** | Imported from [frida_ui/__init__.py:3]() using `__version__` |
| **Package Discovery** | `find_packages()` automatically discovers the `frida_ui` package |
| **Static Asset Bundling** | [setup.py:23-25]() `package_data` includes `frida_ui/static/*` |
| **Dependencies** | [setup.py:26-31]() lists `fastapi`, `uvicorn`, `frida`, `pydantic` |
| **Console Script** | [setup.py:32-36]() creates `frida-ui` command pointing to `frida_ui.server:main` |
| **Python Requirement** | [setup.py:42]() requires Python >= 3.7 |

The `include_package_data=True` flag at [setup.py:22]() combined with `package_data` ensures that the entire `static/` directory is included in the distribution package, allowing the FastAPI server to serve frontend files after installation.

**Sources:** [setup.py:1-44]()

### Console Script Entry Point Mechanism

```mermaid
sequenceDiagram
    participant User as "Developer/User"
    participant Shell as "Shell Environment"
    participant EntryPoint as "frida-ui<br/>Console Script"
    participant SetupTools as "setuptools<br/>Entry Point System"
    participant ServerMain as "frida_ui.server:main()"
    participant Uvicorn as "uvicorn.run()"
    
    User->>Shell: $ frida-ui --reload
    Shell->>EntryPoint: Execute console script
    EntryPoint->>SetupTools: Lookup entry_points['console_scripts']
    SetupTools->>ServerMain: Import and call main()
    ServerMain->>ServerMain: Parse CLI arguments (--host, --port, --reload)
    ServerMain->>Uvicorn: uvicorn.run(app, host, port, reload=True)
    Uvicorn-->>User: Server listening on host:port
```

The console script mechanism defined at [setup.py:32-36]() creates an executable `frida-ui` command that:

1. Is installed to the Python environment's `bin/` or `Scripts/` directory
2. Imports the `main` function from `frida_ui.server` module
3. Executes `main()` with command-line arguments passed through

This allows users to run `frida-ui` from any directory after installation, without needing to know the module path.

**Sources:** [setup.py:32-36](), [README.md:106-119]()

### Package Version Management

The package version is centrally defined in [frida_ui/__init__.py:3]():

```python
__version__ = "1.1.0"
```

This version string is:
- Imported by [setup.py:12]() for package registration
- Used in [setup.py:19-20]() to construct the download URL
- Available at runtime for version checking

When releasing a new version, only [frida_ui/__init__.py:3]() needs to be updated.

**Sources:** [frida_ui/__init__.py:1-4](), [setup.py:12](), [setup.py:19-20]()

---

## Development Setup

### Installing from Source

For development work, install the package in editable mode to avoid reinstalling after each code change:

```bash
# Clone the repository
git clone https://github.com/adityatelange/frida-ui.git
cd frida-ui

# Install in editable mode with uv (recommended)
uv pip install -e .

# Or with pip
pip install -e .
```

The `-e` flag creates an editable installation where changes to source files are immediately reflected without reinstalling. This is essential for iterative development.

**Customizing Frida Version During Development:**

Match your `frida-server` version by specifying the frida package version:

```bash
# Install with specific Frida version
uv pip install -e . --override frida==16.7.19

# Or with pip
pip install -e . frida==16.7.19
```

**Sources:** [README.md:88-98]()

### Running the Development Server

The `--reload` flag enables auto-reload, which automatically restarts the server when source files change:

```bash
frida-ui --reload
```

This invokes `uvicorn.run()` with `reload=True`, which watches Python files for changes. When a file is modified, Uvicorn restarts the worker process, loading the updated code.

**Available CLI Arguments:**

| Argument | Default | Purpose |
|----------|---------|---------|
| `--host` | `127.0.0.1` | Bind address for the server |
| `--port` | `8000` | Port to listen on |
| `--reload` | `False` | Enable auto-reload on code changes |

Example with all options:

```bash
frida-ui --host 0.0.0.0 --port 9000 --reload
```

**Sources:** [README.md:106-121]()

### Development Workflow Diagram

```mermaid
graph LR
    subgraph "Development Cycle"
        Edit["Edit Source Files<br/>- server.py<br/>- frida_manager.py<br/>- codeshare.py<br/>- static files"]
        
        Save["Save Changes"]
        
        Reload["Uvicorn Detects Change<br/>(if --reload enabled)"]
        
        Restart["Server Restarts<br/>Automatically"]
        
        Test["Test in Browser<br/>http://localhost:8000"]
        
        Debug["Debug Issues<br/>- Console logs<br/>- Browser DevTools<br/>- Python exceptions"]
        
        Edit --> Save
        Save --> Reload
        Reload --> Restart
        Restart --> Test
        Test --> Debug
        Debug --> Edit
    end
    
    subgraph "Static File Changes"
        EditStatic["Edit static/<br/>- index.html<br/>- script.js<br/>- styles.css"]
        
        RefreshBrowser["Refresh Browser<br/>(no server restart needed)"]
        
        EditStatic --> Save
        Save --> RefreshBrowser
        RefreshBrowser --> Test
    end
```

**Key Points:**

- **Backend changes** (`.py` files) require server restart, which is automatic with `--reload`
- **Frontend changes** (files in `static/`) only require browser refresh, no server restart needed
- FastAPI serves static files directly from [frida_ui/static/](), so changes are immediately visible

**Sources:** [README.md:106-121]()

### Understanding .gitignore Patterns

The [.gitignore:1-208]() file excludes development artifacts and build outputs from version control:

**Critical Patterns for Development:**

| Pattern | Purpose |
|---------|---------|
| `__pycache__/` | Excludes Python bytecode cache directories |
| `*.py[cod]` | Excludes compiled Python files |
| `build/`, `dist/` | Excludes package build artifacts |
| `*.egg-info/` | Excludes package metadata generated during installation |
| `.venv/`, `venv/` | Excludes virtual environments |
| `.ruff_cache/` | Excludes Ruff linter cache |

**When working on the package:**

1. Build artifacts (`dist/`, `build/`) are regenerated by `python setup.py sdist bdist_wheel`
2. `.egg-info` directories are created during `pip install -e .`
3. `__pycache__` directories are automatically created by Python runtime
4. Virtual environments should be created outside the repository or in ignored directories

These patterns ensure that only source code and configuration files are tracked, not generated artifacts.

**Sources:** [.gitignore:1-208]()

---

## Key Extension Points

This section identifies where to add new functionality to frida-ui.

### Adding New API Endpoints

```mermaid
graph TB
    subgraph "API Endpoint Addition Flow"
        Requirement["New Feature Requirement<br/>(e.g., 'List installed certificates')"]
        
        Step1["1. Add Method to FridaManager<br/>frida_ui/modules/frida_manager.py"]
        Step2["2. Define Pydantic Model<br/>frida_ui/server.py<br/>(if needed for request/response)"]
        Step3["3. Create FastAPI Endpoint<br/>frida_ui/server.py<br/>@app.get() or @app.post()"]
        Step4["4. Update Frontend<br/>frida_ui/static/script.js<br/>Add API call + UI handler"]
        Step5["5. Update UI Structure<br/>frida_ui/static/index.html<br/>(if new controls needed)"]
        Step6["6. Style New Elements<br/>frida_ui/static/styles.css<br/>(if new controls added)"]
        
        Requirement --> Step1
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
        Step4 --> Step5
        Step5 --> Step6
    end
    
    Example["Example: Get Device Battery<br/>1. frida_manager.get_battery(device_id)<br/>2. BatteryResponse model<br/>3. @app.get('/api/devices/{id}/battery')<br/>4. apiCall('/api/devices/...', 'GET')<br/>5. Add battery indicator to header<br/>6. Style battery indicator"]
    
    Step6 -.example.-> Example
```

**Detailed Steps:**

**1. Backend Logic (FridaManager):**

Add new methods to `frida_manager.py` to encapsulate Frida operations. Follow the existing pattern:

```python
def new_frida_operation(self, device_id, ...):
    """
    Description of operation.
    Returns dict with operation results.
    """
    with self._lock:
        # Thread-safe state access
        device = self._get_device(device_id)
        # Frida operation
        result = device.some_frida_method()
        return {"status": "success", "data": result}
```

**2. Request/Response Models (server.py):**

Define Pydantic models for type validation if the endpoint has structured input/output.

**3. FastAPI Endpoint (server.py):**

Create the endpoint following REST conventions:

```python
@app.get("/api/devices/{device_id}/new-operation")
async def new_operation(device_id: str):
    result = frida_manager.new_frida_operation(device_id)
    return result
```

**4-6. Frontend Updates:**

Update `script.js` to call the endpoint, `index.html` for UI elements, and `styles.css` for styling.

**Sources:** Architecture diagrams

### Frontend Modification Points

**Key Files and Their Roles:**

| File | Modification Type | Examples |
|------|------------------|----------|
| **index.html** | Add UI elements | New buttons, forms, panels, modals |
| **script.js** | Add behavior | Event handlers, API calls, state management |
| **styles.css** | Add styles | Component styling, layout adjustments, theme colors |

**Common Modification Patterns:**

**Adding a New Button:**
1. Add button element to `index.html` with unique ID
2. Add click event listener in `script.js`
3. Implement handler function that calls backend API
4. Update UI based on response
5. Style button in `styles.css` using existing CSS variables

**Adding State Tracking:**
1. Create global variable in `script.js` (e.g., `let newFeatureState = {};`)
2. Implement `saveToLocalStorage()` and `loadFromLocalStorage()` for persistence
3. Update state in response to user actions
4. Restore state on page load

**Sources:** Architecture diagrams

### Backend Service Extension Points

```mermaid
graph TB
    subgraph "FridaManager Extension Points"
        StateTracking["Thread-Safe State<br/>- sessions: dict<br/>- scripts: dict<br/>- message_queues: dict<br/>- _lock: threading.Lock"]
        
        DeviceOps["Device Operations<br/>- add_remote_device()<br/>- remove_remote_device()<br/>- _get_device()"]
        
        SessionOps["Session Operations<br/>- attach()<br/>- spawn_and_attach()<br/>- spawn_and_run()<br/>- detach()"]
        
        ScriptOps["Script Operations<br/>- create_script()<br/>- _wrap_script()<br/>- list_script_messages()"]
        
        NewDeviceOp["New Device Op<br/>(e.g., list_certs)"]
        NewSessionOp["New Session Op<br/>(e.g., trace_method)"]
        NewScriptOp["New Script Op<br/>(e.g., hot_reload)"]
        
        DeviceOps -.extend.-> NewDeviceOp
        SessionOps -.extend.-> NewSessionOp
        ScriptOps -.extend.-> NewScriptOp
        
        NewDeviceOp -.accesses.-> StateTracking
        NewSessionOp -.accesses.-> StateTracking
        NewScriptOp -.accesses.-> StateTracking
    end
    
    subgraph "External Integration Points"
        CodeShareFetch["codeshare.py<br/>fetch_codeshare_script()"]
        
        NewExternal["New External Service<br/>(e.g., fetch from GitHub Gists)"]
        
        CodeShareFetch -.pattern.-> NewExternal
    end
```

**Adding New FridaManager Operations:**

1. **Device-level operations:** Add methods that call `self._get_device(device_id)` and use Frida device APIs
2. **Session-level operations:** Add methods that track sessions in `self.sessions` dict and use Frida session APIs
3. **Script-level operations:** Add methods that manage scripts in `self.scripts` dict and handle message queues

**Thread Safety:**

All state modifications must be protected by `self._lock`:

```python
def new_operation(self, ...):
    with self._lock:
        # Safe to read/write self.sessions, self.scripts, etc.
        pass
```

**Adding External Service Integrations:**

Follow the pattern established in `codeshare.py`:
1. Create new module in `frida_ui/modules/`
2. Implement fetch function with error handling
3. Return standardized response format
4. Import and use in `server.py` endpoints

**Sources:** Architecture diagrams

### Testing Changes

**Manual Testing Workflow:**

1. **Start development server:** `frida-ui --reload`
2. **Connect target device:** Ensure `frida-server` is running and device is visible
3. **Test in browser:** Navigate to `http://localhost:8000`
4. **Check browser console:** Open DevTools (F12) to see JavaScript errors and API responses
5. **Check server logs:** Uvicorn prints logs to terminal, including Python exceptions
6. **Test edge cases:** Try invalid inputs, network failures, device disconnections

**Debugging Tools:**

- **Browser DevTools:** Network tab shows API requests/responses, Console shows JS errors
- **Python print/logging:** Add `print()` statements in backend code (visible in server logs)
- **Frida errors:** `FridaManager` catches and returns Frida exceptions as error responses

**Common Issues:**

| Issue | Cause | Solution |
|-------|-------|----------|
| Static files not updating | Browser cache | Hard refresh (Ctrl+Shift+R) |
| API endpoint not found | Route not defined or typo | Check FastAPI routes and browser Network tab |
| Session disconnected | Frida version mismatch | Ensure frida-ui and frida-server versions match |
| Script injection fails | JavaScript syntax error | Check script syntax and Frida console output |

**Sources:** [README.md:100-101]()

---

## Build and Distribution

### Creating Distribution Packages

To build distributable packages for PyPI:

```bash
# Install build tools
pip install build twine

# Create source distribution and wheel
python -m build

# This creates:
# - dist/frida-ui-<version>.tar.gz (source distribution)
# - dist/frida_ui-<version>-py3-none-any.whl (wheel)
```

The build process:
1. Reads [setup.py:1-44]() for package configuration
2. Includes all Python files from `find_packages()`
3. Bundles static assets specified in [setup.py:23-25]() `package_data`
4. Creates importable package with console script entry point

**Sources:** [setup.py:1-44]()

### Package Distribution Structure

After installation via pip, the package structure in the Python environment:

```
site-packages/
└── frida_ui/
    ├── __init__.py
    ├── server.py
    ├── modules/
    │   ├── frida_manager.py
    │   └── codeshare.py
    └── static/
        ├── index.html
        ├── script.js
        ├── styles.css
        └── favicon.ico

Scripts/  (or bin/ on Unix)
└── frida-ui  (executable console script)
```

The console script at `Scripts/frida-ui` contains auto-generated code that imports and calls `frida_ui.server:main`, enabling users to run `frida-ui` from any directory.

**Sources:** [setup.py:21-36]()

---


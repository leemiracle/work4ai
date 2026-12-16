<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/dash · page 2 Core Framework · fetched 2026-11-19 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dash/__init__.py](dash/__init__.py)
- [dash/_callback.py](dash/_callback.py)
- [dash/_callback_context.py](dash/_callback_context.py)
- [dash/_utils.py](dash/_utils.py)
- [dash/_validate.py](dash/_validate.py)
- [dash/dash.py](dash/dash.py)
- [dash/dependencies.py](dash/dependencies.py)
- [dash/exceptions.py](dash/exceptions.py)
- [dash/resources.py](dash/resources.py)

</details>



## Purpose and Scope

The Core Framework encompasses the Python-side components that form the foundation of Dash applications. This includes the `Dash` application class, callback registration and execution, dependency management, configuration handling, and Flask server integration. The core framework manages the server-side application lifecycle from initialization through request handling and callback execution.

For frontend rendering and state management, see [Frontend Implementation](#3). For component generation and structure, see [Component System](#4). For multi-page application features specifically, see [Multi-page Applications](#2.6).

**Sources:** [dash/dash.py:232-648](), [dash/_callback.py:1-50]()

---

## Architecture Overview

The core framework consists of several interconnected systems that work together to manage the application lifecycle:

```mermaid
graph TB
    subgraph "Application Initialization"
        DashClass["Dash().__init__<br/>(dash.py:435-648)"]
        Config["AttributeDict config<br/>(dash.py:512-564)"]
        Server["Flask server<br/>(dash.py:499-506)"]
    end
    
    subgraph "Callback Registration"
        CallbackDecorator["@app.callback()<br/>(dash.py:1315-1357)"]
        GlobalCallback["@dash.callback()<br/>(_callback.py:68-234)"]
        CallbackMap["callback_map dict<br/>(dash.py:577)"]
        CallbackList["_callback_list<br/>(dash.py:579)"]
    end
    
    subgraph "Dependency Objects"
        Input["Input<br/>(dependencies.py:150-162)"]
        Output["Output<br/>(dependencies.py:135-148)"]
        State["State<br/>(dependencies.py:165-177)"]
        DashDependency["DashDependency base<br/>(dependencies.py:40-133)"]
    end
    
    subgraph "Request Handling"
        Routes["Flask routes<br/>(dash.py:767-797)"]
        Dispatch["dispatch() or async_dispatch()<br/>(dash.py:1440-1610)"]
        ServeLayout["serve_layout()<br/>(dash.py:909-920)"]
    end
    
    subgraph "Callback Execution"
        ContextVar["context_value ContextVar<br/>(_callback_context.py:13-16)"]
        CallbackContext["CallbackContext<br/>(_callback_context.py:53-316)"]
        InvokeCallback["_invoke_callback()<br/>(_callback.py:57-58)"]
    end
    
    DashClass --> Config
    DashClass --> Server
    DashClass --> CallbackMap
    DashClass --> CallbackList
    
    CallbackDecorator --> CallbackMap
    CallbackDecorator --> CallbackList
    GlobalCallback --> CallbackMap
    GlobalCallback --> CallbackList
    
    Input --> DashDependency
    Output --> DashDependency
    State --> DashDependency
    
    CallbackDecorator --> Input
    CallbackDecorator --> Output
    CallbackDecorator --> State
    
    Server --> Routes
    Routes --> Dispatch
    Routes --> ServeLayout
    
    Dispatch --> ContextVar
    Dispatch --> InvokeCallback
    ContextVar --> CallbackContext
```

**Sources:** [dash/dash.py:232-648](), [dash/_callback.py:68-234](), [dash/dependencies.py:40-177](), [dash/_callback_context.py:13-316]()

---

## Dash Application Class

The `Dash` class at [dash/dash.py:232]() is the main application object that developers instantiate to create a Dash application. It inherits from `ObsoleteChecker` and manages:

- Flask server instance (`self.server`)
- Application configuration (`self.config` - an `AttributeDict`)
- Callback registration (`self.callback_map` and `self._callback_list`)
- Layout management (`self._layout`)
- Resource serving (CSS/JS via `self.css` and `self.scripts`)

For detailed documentation on initialization parameters, methods, and lifecycle, see [Dash Application Class](#2.1).

**Sources:** [dash/dash.py:232-648]()

---

## Callback System

### Registration Mechanisms

Dash provides two primary methods for registering callbacks:

1. **Instance method:** `@app.callback()` at [dash/dash.py:1315-1357]()
2. **Global decorator:** `@dash.callback()` at [dash/_callback.py:68-234]()

Both ultimately call `register_callback()` at [dash/_callback.py:599-823]() which handles:
- Dependency extraction and validation
- Callback ID generation via `create_callback_id()` at [dash/_utils.py:138-166]()
- Storage in `callback_map` and `_callback_list`
- Wrapping the user function with context management

### Callback Storage

```mermaid
graph LR
    subgraph "Callback Registry"
        CBMap["callback_map<br/>{callback_id: metadata}"]
        CBList["_callback_list<br/>[{output, inputs, state, ...}]"]
    end
    
    subgraph "Metadata in callback_map"
        Inputs["inputs: list"]
        State["state: list"]
        OutputsIdx["outputs_indices"]
        InputsStateIdx["inputs_state_indices"]
        CallbackFunc["callback: wrapped function"]
        Background["background: config or None"]
    end
    
    CBMap --> Inputs
    CBMap --> State
    CBMap --> OutputsIdx
    CBMap --> InputsStateIdx
    CBMap --> CallbackFunc
    CBMap --> Background
```

**Callback ID Format:**
- Single output: `"component_id.property"`
- Multiple outputs: `"..output1_id.prop1...output2_id.prop2.."`
- With `allow_duplicate`: adds `@<hash>` suffix

**Sources:** [dash/_callback.py:264-324](), [dash/_utils.py:138-166]()

### Callback Execution Flow

```mermaid
sequenceDiagram
    participant Client as "Browser"
    participant Flask as "Flask Route"
    participant Dispatch as "dispatch()<br/>(dash.py:1440)"
    participant Wrapper as "add_context()<br/>(_callback.py:673)"
    participant UserFunc as "User Callback"
    participant Context as "context_value<br/>ContextVar"
    
    Client->>Flask: "POST /_dash-update-component"
    Flask->>Dispatch: "Request with inputs/outputs"
    Dispatch->>Dispatch: "Extract callback_id from request"
    Dispatch->>Dispatch: "Lookup callback in callback_map"
    Dispatch->>Wrapper: "Call wrapped callback"
    Wrapper->>Context: "Set context_value.set(callback_ctx)"
    Wrapper->>UserFunc: "_invoke_callback(func, *args, **kwargs)"
    UserFunc-->>Wrapper: "Return output value(s)"
    Wrapper->>Wrapper: "_prepare_response()"
    Wrapper-->>Dispatch: "JSON response"
    Dispatch-->>Flask: "Response with {response, multi, ...}"
    Flask-->>Client: "JSON"
```

**Sources:** [dash/dash.py:1440-1610](), [dash/_callback.py:673-742](), [dash/_callback.py:47-58]()

For detailed information on callback execution, see [Callback System](#2.2). For pattern-matching callbacks, see [Pattern-Matching Callbacks](#2.3). For background callbacks, see [Background Callbacks](#2.4).

---

## Dependency System

### Dependency Classes

The dependency system is defined in [dash/dependencies.py]() and consists of three main classes, all inheriting from `DashDependency`:

| Class | Purpose | Allowed Wildcards | Key Methods |
|-------|---------|-------------------|-------------|
| `Output` | Callback output target | `MATCH`, `ALL` | `to_dict()`, `component_id_str()` |
| `Input` | Triggers callback execution | `MATCH`, `ALL`, `ALLSMALLER` | `has_wildcard()` |
| `State` | Provides data without triggering | `MATCH`, `ALL`, `ALLSMALLER` | `__eq__()`, `__hash__()` |

### DashDependency Base Class

At [dash/dependencies.py:40-133](), `DashDependency` provides:

- **`component_id`**: String or dict (for pattern-matching)
- **`component_property`**: Property name as string
- **`allow_duplicate`**: Boolean flag for outputs only
- **`allow_optional`**: Boolean flag for inputs/states

Key methods:
- `component_id_str()`: Converts ID to string via `stringify_id()`
- `to_dict()`: Serializes for JSON transmission
- `has_wildcard()`: Checks if ID contains `MATCH`, `ALL`, or `ALLSMALLER`

### Wildcard Enumeration

```mermaid
graph TB
    Wildcard["Wildcard Enum<br/>(dependencies.py:13-32)"]
    MATCH["MATCH<br/>Matches single instance"]
    ALL["ALL<br/>Matches all instances"]
    ALLSMALLER["ALLSMALLER<br/>Matches smaller indices"]
    
    Wildcard --> MATCH
    Wildcard --> ALL
    Wildcard --> ALLSMALLER
    
    MATCH --> OutputUse["Used in: Output, Input, State"]
    ALL --> OutputUse
    ALLSMALLER --> InputStateOnly["Used in: Input, State only"]
```

**Sources:** [dash/dependencies.py:13-32](), [dash/dependencies.py:40-177]()

### Dependency Grouping

Callbacks support grouped dependencies (lists, tuples, dicts) for flexible callback signatures. The grouping system at [dash/_grouping.py]() provides:

- `flatten_grouping()`: Flattens nested structures
- `make_grouping_by_index()`: Creates index mappings
- `grouping_len()`: Counts total dependencies

**Sources:** [dash/dependencies.py:198-363](), [dash/_grouping.py]()

---

## Callback Context

The `callback_context` object provides access to callback execution information. It uses `contextvars.ContextVar` for thread-safe context storage.

### Context Access Pattern

```mermaid
graph LR
    UserCallback["User Callback Function"]
    ContextAPI["callback_context<br/>(_callback_context.py:318)"]
    ContextVar["context_value<br/>ContextVar"]
    
    UserCallback -->|"Access via"| ContextAPI
    ContextAPI -->|"Reads from"| ContextVar
    
    subgraph "Available Properties"
        Triggered["triggered: list"]
        TriggeredID["triggered_id: str|dict"]
        TriggeredPropIDs["triggered_prop_ids: dict"]
        Inputs["inputs: dict"]
        States["states: dict"]
        ArgsGrouping["args_grouping: dict"]
        SetProps["set_props(id, props)"]
    end
    
    ContextAPI --> Triggered
    ContextAPI --> TriggeredID
    ContextAPI --> TriggeredPropIDs
    ContextAPI --> Inputs
    ContextAPI --> States
    ContextAPI --> ArgsGrouping
    ContextAPI --> SetProps
```

### Key Context Properties

| Property | Type | Description | Location |
|----------|------|-------------|----------|
| `triggered` | `list` | Changed inputs that triggered callback | [_callback_context.py:66-84]() |
| `triggered_id` | `str\|dict` | ID of component that triggered | [_callback_context.py:121-137]() |
| `triggered_prop_ids` | `dict` | Map of prop_id → component_id | [_callback_context.py:88-117]() |
| `inputs` | `dict` | All input values | [_callback_context.py:55-57]() |
| `states` | `dict` | All state values | [_callback_context.py:60-62]() |
| `args_grouping` | `dict` | Grouped inputs/states with metadata | [_callback_context.py:141-166]() |

### Side Effect Updates

The `set_props()` function at [_callback_context.py:321-325]() allows updating component properties outside the declared callback outputs:

```python
from dash import callback_context as ctx

@app.callback(Output("output", "children"), Input("button", "n_clicks"))
def update(n_clicks):
    # Update a component not in the output
    ctx.set_props("other-component", {"value": 42})
    return f"Clicked {n_clicks} times"
```

**Sources:** [dash/_callback_context.py:13-326]()

---

## Configuration System

The `Dash` class uses an `AttributeDict` at [dash/_utils.py:64-136]() for configuration, which provides:
- Attribute-style access: `app.config.title`
- Dictionary-style access: `app.config["title"]`
- Read-only enforcement via `set_read_only()`
- Finalization to prevent new keys via `finalize()`

### Configuration Flow

```mermaid
graph TB
    Constructor["Dash.__init__()<br/>(dash.py:435)"]
    EnvVars["Environment Variables<br/>DASH_*"]
    ConfigParams["Constructor Parameters"]
    GetCombined["get_combined_config()<br/>(_configs.py)"]
    PathnameConfigs["pathname_configs()<br/>(_configs.py)"]
    ConfigDict["self.config: AttributeDict<br/>(dash.py:512-564)"]
    
    EnvVars --> GetCombined
    ConfigParams --> GetCombined
    GetCombined --> ConfigDict
    
    ConfigParams --> PathnameConfigs
    PathnameConfigs --> ConfigDict
    
    ConfigDict --> ReadOnly["Set read-only keys<br/>(dash.py:549-560)"]
    ReadOnly --> Finalized["Finalized config<br/>(dash.py:561-564)"]
```

### Key Configuration Options

| Configuration | Type | Default | Set At | Description |
|--------------|------|---------|--------|-------------|
| `name` | `str` | `__main__` | Constructor | Application name |
| `assets_folder` | `str` | `assets` | Constructor | Path to static assets |
| `url_base_pathname` | `str` | `/` | Constructor | Base URL prefix |
| `routes_pathname_prefix` | `str` | `/` | Constructor | Prefix for JSON routes |
| `requests_pathname_prefix` | `str` | `/` | Constructor | Prefix for file requests |
| `serve_locally` | `bool` | `True` | Constructor | Serve dependencies locally |
| `suppress_callback_exceptions` | `bool` | `False` | Constructor/Env | Skip callback validation |
| `prevent_initial_callbacks` | `bool` | `False` | Constructor | Prevent initial callback execution |
| `title` | `str` | `Dash` | Constructor | Document title |
| `update_title` | `str` | `Updating...` | Constructor | Title during callback execution |

**Environment Variable Mapping:**
- `DASH_APP_NAME` → `name`
- `DASH_ASSETS_EXTERNAL_PATH` → `assets_external_path`
- `DASH_URL_BASE_PATHNAME` → `url_base_pathname`
- `DASH_REQUESTS_PATHNAME_PREFIX` → `requests_pathname_prefix`
- `DASH_ROUTES_PATHNAME_PREFIX` → `routes_pathname_prefix`
- `DASH_SUPPRESS_CALLBACK_EXCEPTIONS` → `suppress_callback_exceptions`
- `DASH_INCLUDE_ASSETS_FILES` → `include_assets_files`
- `DASH_COMPRESS` → `compress`

For more details on configuration options, see [Application Configuration](#2.5).

**Sources:** [dash/dash.py:512-564](), [dash/_configs.py](), [dash/_utils.py:64-136]()

---

## Flask Integration

Dash is built on top of Flask and integrates tightly with it. The relationship is established during initialization:

### Server Creation

```mermaid
graph TB
    DashInit["Dash.__init__(server=...)"]
    
    ServerTrue["server=True<br/>(default)"]
    ServerFalse["server=False"]
    ServerFlask["server=Flask instance"]
    
    DashInit --> ServerTrue
    DashInit --> ServerFalse
    DashInit --> ServerFlask
    
    ServerTrue --> CreateFlask["Create Flask(name)<br/>(dash.py:504)"]
    ServerFalse --> DeferServer["Defer to init_app()<br/>(dash.py:684-752)"]
    ServerFlask --> UseProvided["Use provided server<br/>(dash.py:500)"]
    
    CreateFlask --> InitApp["init_app()<br/>(dash.py:684)"]
    DeferServer --> InitApp
    UseProvided --> InitApp
    
    InitApp --> Blueprint["Register assets blueprint<br/>(dash.py:705-713)"]
    InitApp --> ErrorHandler["Register error handlers<br/>(dash.py:739-747)"]
    InitApp --> SetupRoutes["_setup_routes()<br/>(dash.py:767-797)"]
```

### Flask Routes

The `_setup_routes()` method at [dash/dash.py:767-797]() registers these endpoints:

| Route | Method | Handler | Purpose |
|-------|--------|---------|---------|
| `/_dash-component-suites/<package>/<path>` | GET | `serve_component_suites()` | Serve component JS/CSS |
| `/_dash-layout` | GET | `serve_layout()` | Serve current layout |
| `/_dash-dependencies` | GET | `dependencies()` | Serve callback definitions |
| `/_dash-update-component` | POST | `dispatch()` or `async_dispatch()` | Execute callbacks |
| `/_reload-hash` | GET | `serve_reload_hash()` | Hot reload support |
| `/_favicon.ico` | GET | `_serve_default_favicon()` | Default favicon |
| `/<path:path>` | GET | `index()` | Catch-all for pages |

### Async Support

If `use_async=True` is passed to the constructor (or `asgiref` is installed), Dash creates async endpoints:

```python
# Synchronous dispatch (default)
self._add_url("_dash-update-component", self.dispatch, ["POST"])

# Asynchronous dispatch (when use_async=True)
self._add_url("_dash-update-component", self.async_dispatch, ["POST"])
```

At [dash/dash.py:1611-1720](), `async_dispatch()` handles async callback execution using `await` for coroutine functions.

**Sources:** [dash/dash.py:499-506](), [dash/dash.py:684-752](), [dash/dash.py:767-797](), [dash/dash.py:1440-1720]()

---

## Application Lifecycle

### Initialization Phase

```mermaid
graph TB
    Start["app = Dash(__name__)"]
    Init["__init__()<br/>(dash.py:435-648)"]
    Config["Create config<br/>(dash.py:512-564)"]
    Server["Create/assign Flask server<br/>(dash.py:499-506)"]
    DevTools["_setup_dev_tools()<br/>(dash.py:1066-1120)"]
    Hooks["_setup_hooks()<br/>(dash.py:652-683)"]
    InitApp["init_app()<br/>(dash.py:684-752)"]
    Blueprint["Register Flask blueprint<br/>(dash.py:705-713)"]
    Routes["_setup_routes()<br/>(dash.py:767-797)"]
    
    Start --> Init
    Init --> Config
    Init --> Server
    Init --> DevTools
    Init --> Hooks
    Server --> InitApp
    InitApp --> Blueprint
    InitApp --> Routes
```

### Request Handling Phase

```mermaid
graph TB
    Request["Browser Request"]
    Route["Flask Route Handler"]
    
    LayoutReq["GET /_dash-layout"]
    DepsReq["GET /_dash-dependencies"]
    UpdateReq["POST /_dash-update-component"]
    IndexReq["GET /"]
    
    Request --> Route
    Route --> LayoutReq
    Route --> DepsReq
    Route --> UpdateReq
    Route --> IndexReq
    
    LayoutReq --> ServeLayout["serve_layout()<br/>(dash.py:909-920)"]
    DepsReq --> Dependencies["dependencies()<br/>(dash.py:1359-1387)"]
    UpdateReq --> Dispatch["dispatch()<br/>(dash.py:1440-1610)"]
    IndexReq --> Index["index()<br/>(dash.py:1128-1275)"]
    
    ServeLayout --> LayoutHooks["Apply layout hooks<br/>(dash.py:913-914)"]
    ServeLayout --> ToJSON["to_json(layout)<br/>(dash.py:918)"]
    
    Dispatch --> LookupCallback["Lookup in callback_map<br/>(dash.py:1469-1475)"]
    LookupCallback --> ExecuteCallback["Execute wrapped callback<br/>(dash.py:1554-1560)"]
    ExecuteCallback --> Response["Return JSON response"]
```

### Callback Execution Phase

```mermaid
sequenceDiagram
    participant Route as "Flask Route"
    participant Dispatch as "dispatch()"
    participant Wrapper as "add_context()"
    participant Setup as "_initialize_context()"
    participant Invoke as "_invoke_callback()"
    participant User as "User Function"
    participant Prepare as "_prepare_response()"
    
    Route->>Dispatch: "POST with inputs/states"
    Dispatch->>Dispatch: "Extract callback_id"
    Dispatch->>Dispatch: "Lookup in callback_map"
    Dispatch->>Wrapper: "Call wrapped callback"
    Wrapper->>Setup: "Parse args, create context"
    Setup-->>Wrapper: "func_args, callback_ctx"
    Wrapper->>Wrapper: "Set context_value.set()"
    Wrapper->>Invoke: "_invoke_callback(func, *args)"
    Invoke->>User: "Call user function"
    User-->>Invoke: "Return output value"
    Invoke-->>Wrapper: "output_value"
    Wrapper->>Prepare: "_prepare_response()"
    Prepare-->>Wrapper: "response dict"
    Wrapper->>Wrapper: "to_json(response)"
    Wrapper-->>Dispatch: "JSON string"
    Dispatch-->>Route: "Flask Response"
```

**Sources:** [dash/dash.py:435-648](), [dash/dash.py:909-920](), [dash/dash.py:1440-1610](), [dash/_callback.py:335-358](), [dash/_callback.py:522-595]()

---

## Validation System

Dash includes comprehensive validation at multiple stages:

### Callback Validation

At [dash/_validate.py:21-85](), the `validate_callback()` function checks:
- Correct argument types (must be `Input`, `Output`, or `State`)
- Correct ordering (all Outputs first, then Inputs, then States)
- Valid component properties (must be strings)
- Valid component IDs (strings or dicts)
- No invalid characters in string IDs (`.` and `{` not allowed)

### Layout Validation

At [dash/_validate.py:417-457](), the `validate_layout()` function ensures:
- Layout is not `None`
- No duplicate component IDs
- All components are valid Dash components

### Output Validation

At [dash/_validate.py:562-587](), `validate_duplicate_output()` checks:
- Outputs with `allow_duplicate=True` must have `prevent_initial_call=True`
- Or use `prevent_initial_call='initial_duplicate'` globally

### Return Value Validation

At [dash/_validate.py:214-349](), `fail_callback_output()` validates:
- Callback returns are JSON serializable
- Component trees are valid
- Return value structure matches output specification

**Sources:** [dash/_validate.py:21-588]()

---

## Exception Handling

### Exception Hierarchy

```mermaid
graph TB
    DashException["DashException<br/>(exceptions.py:4-6)"]
    
    CallbackException["CallbackException<br/>(exceptions.py:21-22)"]
    NoLayoutException["NoLayoutException<br/>(exceptions.py:17-18)"]
    DuplicateIdError["DuplicateIdError<br/>(exceptions.py:50-51)"]
    InvalidConfig["InvalidConfig<br/>(exceptions.py:58-59)"]
    
    DashException --> CallbackException
    DashException --> NoLayoutException
    DashException --> DuplicateIdError
    DashException --> InvalidConfig
    
    CallbackException --> PreventUpdate["PreventUpdate<br/>(exceptions.py:46-47)"]
    CallbackException --> IncorrectTypeException["IncorrectTypeException<br/>(exceptions.py:29-30)"]
    CallbackException --> InvalidCallbackReturnValue["InvalidCallbackReturnValue<br/>(exceptions.py:54-55)"]
    CallbackException --> MissingCallbackContextException["MissingCallbackContextException<br/>(exceptions.py:78-79)"]
```

### PreventUpdate Exception

`PreventUpdate` at [dash/exceptions.py:46-47]() is a special exception that halts callback execution without updating outputs:

```python
from dash import Input, Output, callback
from dash.exceptions import PreventUpdate

@callback(Output("output", "children"), Input("button", "n_clicks"))
def update(n_clicks):
    if not n_clicks:
        raise PreventUpdate
    return f"Clicked {n_clicks} times"
```

Flask registers an error handler at [dash/dash.py:739-742]() that returns an empty 204 response for `PreventUpdate`.

### Error Handling in Callbacks

Callbacks can have custom error handlers via the `on_error` parameter at [dash/_callback.py:79]():

```python
def error_handler(error):
    print(f"Callback error: {error}")
    return "An error occurred"

@callback(
    Output("output", "children"),
    Input("button", "n_clicks"),
    on_error=error_handler
)
def update(n_clicks):
    raise ValueError("Something went wrong")
```

**Sources:** [dash/exceptions.py:1-112](), [dash/dash.py:739-742](), [dash/_callback.py:714-720]()

---

## Resource Management

The core framework manages JavaScript and CSS resources through the `Scripts` and `Css` classes at [dash/resources.py]().

### Resource Loading Strategy

```mermaid
graph TB
    Config["ResourceConfig<br/>serve_locally, eager_loading"]
    
    Scripts["Scripts<br/>(resources.py:158-170)"]
    Css["Css<br/>(resources.py:143-155)"]
    
    Config --> Scripts
    Config --> Css
    
    ComponentRegistry["ComponentRegistry<br/>(base_component.py)"]
    AppResources["app.scripts._resources<br/>app.css._resources"]
    
    ComponentRegistry -->|"get_resources()"| Scripts
    ComponentRegistry -->|"get_resources()"| Css
    
    AppResources --> Scripts
    AppResources --> Css
    
    Filter["_filter_resources()<br/>(resources.py:51-128)"]
    Scripts --> Filter
    Css --> Filter
    
    Filter --> ServeLocally{"serve_locally?"}
    Filter --> Dynamic{"dynamic loading?"}
    
    ServeLocally -->|"True"| LocalPath["relative_package_path"]
    ServeLocally -->|"False"| External["external_url"]
    
    Dynamic -->|"True"| Lazy["Load on demand"]
    Dynamic -->|"False"| Eager["Load immediately"]
```

### Resource Types

Resources are defined as `TypedDict` at [dash/resources.py:14-31]() with these keys:

- `namespace`: Component library namespace
- `async`: Loading strategy (`True`, `False`, `'eager'`, `'lazy'`)
- `dynamic`: Whether to load dynamically
- `relative_package_path`: Path within package
- `external_url`: CDN URL
- `dev_package_path`: Development bundle path
- `absolute_path`: Absolute file system path
- `asset_path`: Path in assets folder
- `attributes`: HTML tag attributes

### Resource Serving

Component resources are served via the route:
```
GET /_dash-component-suites/<package_name>/<fingerprinted_path>
```

The `serve_component_suites()` method at [dash/dash.py:1892-1985]() handles:
- Fingerprint validation via `check_fingerprint()` at [dash/fingerprint.py]()
- Path security checks
- MIME type detection
- File serving with appropriate headers

**Sources:** [dash/resources.py:1-171](), [dash/dash.py:1892-1985](), [dash/fingerprint.py]()

---

## Global State Management

The core framework maintains several global registries and state:

### Global Callback Registry

At [dash/_callback.py:61-64](), global state allows callbacks registered via `@dash.callback()` without an app instance:

```python
GLOBAL_CALLBACK_LIST: List[Any] = []
GLOBAL_CALLBACK_MAP: Dict[str, Any] = {}
GLOBAL_INLINE_SCRIPTS: List[Any] = []
GLOBAL_API_PATHS: Dict[str, Any] = {}
```

These are transferred to app instances via `setup_apis()` at [dash/dash.py:799-845]().

### Component Registry

The `ComponentRegistry` at [dash/development/base_component.py]() maintains:
- All registered component libraries
- Resource definitions (`_js_dist`, `_css_dist`)
- Component metadata

### Application Context

The `_get_app` module at [dash/_get_app.py]() provides:
- `APP`: Global app instance reference
- `with_app_context()`: Decorator for functions needing app access
- `with_app_context_async()`: Async version
- `get_app()`: Retrieve current app instance

**Sources:** [dash/_callback.py:61-64](), [dash/_get_app.py](), [dash/development/base_component.py]()

---

## Summary

The Core Framework provides the foundational Python-side infrastructure for Dash applications:

1. **Dash Class**: Main application object managing configuration, routes, and lifecycle
2. **Callback System**: Registration, validation, and execution of reactive callbacks
3. **Dependencies**: `Input`, `Output`, `State` objects defining callback relationships
4. **Flask Integration**: Route handling, request processing, and server management
5. **Configuration**: Flexible configuration via `AttributeDict` with environment variable support
6. **Context Management**: Thread-safe callback context via `contextvars`
7. **Validation**: Comprehensive validation of layouts, callbacks, and return values
8. **Resource Management**: CSS/JS loading with local/CDN serving strategies

The framework handles the complete lifecycle from initialization through request handling and callback execution, providing the foundation for interactive Dash applications.

For specific details on subsystems, refer to the child pages:
- [Dash Application Class](#2.1)
- [Callback System](#2.2)
- [Pattern-Matching Callbacks](#2.3)
- [Background Callbacks](#2.4)
- [Application Configuration](#2.5)
- [Multi-page Applications](#2.6)
- [Layout and Validation](#2.7)

**Sources:** [dash/dash.py:1-3000](), [dash/_callback.py:1-883](), [dash/dependencies.py:1-410](), [dash/_callback_context.py:1-326]()

---


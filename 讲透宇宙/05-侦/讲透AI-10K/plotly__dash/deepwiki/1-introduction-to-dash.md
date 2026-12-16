<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/dash · page 1 Introduction to Dash · fetched 2026-11-19 -->

# Introduction to Dash

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [components/dash-core-components/package-lock.json](components/dash-core-components/package-lock.json)
- [components/dash-core-components/package.json](components/dash-core-components/package.json)
- [components/dash-html-components/package-lock.json](components/dash-html-components/package-lock.json)
- [components/dash-html-components/package.json](components/dash-html-components/package.json)
- [components/dash-table/package-lock.json](components/dash-table/package-lock.json)
- [components/dash-table/package.json](components/dash-table/package.json)
- [dash/_dash_renderer.py](dash/_dash_renderer.py)
- [dash/dash-renderer/package-lock.json](dash/dash-renderer/package-lock.json)
- [dash/dash-renderer/package.json](dash/dash-renderer/package.json)
- [dash/development/__init__.py](dash/development/__init__.py)
- [dash/renovate.json](dash/renovate.json)
- [dash/version.py](dash/version.py)
- [tests/integration/callbacks/test_prevent_update.py](tests/integration/callbacks/test_prevent_update.py)

</details>



Dash is a Python web application framework built on Flask, React, and Plotly.js. It enables creation of interactive web applications through a component-based architecture where Python backend code communicates with a React frontend via a callback system. This document provides a technical overview of Dash's system architecture, core components, and implementation details.

Current version: `3.2.0`

Sources: [dash/version.py:1](), [README.md:9-11]()

## Framework Overview

Dash provides a multi-layered architecture for building web applications with Python. The framework handles the communication between Python backend logic and React frontend components through a sophisticated callback and state management system.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Core Application Layer"
        DASH_PY["dash/dash.py::Dash"]
        CALLBACK_PY["dash/_callback.py::CallbackManager"]
        DEPS_PY["dash/dependencies.py::{Input,Output,State}"]
        CONFIG_PY["dash/_configs.py"]
        PAGES_PY["dash/_pages.py"]
    end
    
    subgraph "Client-Side Rendering Engine"
        RENDERER_JS["dash-renderer/src/index.js"]
        REDUCER_JS["dash-renderer/src/reducer.js"]
        WRAPPER_TSX["dash-renderer/src/components/DashWrapper.tsx"]
        CALLBACKS_TS["dash-renderer/src/actions/callbacks.ts"]
    end
    
    subgraph "Component Libraries"
        DCC_PKG["dash-core-components v3.2.0"]
        HTML_PKG["dash-html-components v3.0.4"] 
        TABLE_PKG["dash-table v6.0.4"]
    end
    
    subgraph "Component Generation System"
        COMPONENT_GEN["dash/development/component_generator.py"]
        PY_GEN["dash/development/_py_components_generation.py"]
        R_GEN["dash/development/_r_components_generation.py"]
        JL_GEN["dash/development/_jl_components_generation.py"]
    end
    
    subgraph "Development Infrastructure"
        PKG_JSON["package.json::build scripts"]
        TESTING_PY["dash/testing/browser.py"]
        CIRCLECI_YML[".circleci/config.yml"]
    end
    
    DASH_PY --> CALLBACK_PY
    DASH_PY --> CONFIG_PY
    DASH_PY --> PAGES_PY
    CALLBACK_PY --> DEPS_PY
    
    DASH_PY --> RENDERER_JS
    RENDERER_JS --> REDUCER_JS
    RENDERER_JS --> WRAPPER_TSX
    CALLBACKS_TS --> REDUCER_JS
    
    RENDERER_JS --> DCC_PKG
    RENDERER_JS --> HTML_PKG
    RENDERER_JS --> TABLE_PKG
    
    COMPONENT_GEN --> PY_GEN
    COMPONENT_GEN --> R_GEN
    COMPONENT_GEN --> JL_GEN
    
    PY_GEN --> DCC_PKG
    PY_GEN --> HTML_PKG
    PY_GEN --> TABLE_PKG
    
    PKG_JSON --> RENDERER_JS
    TESTING_PY --> DASH_PY
    CIRCLECI_YML --> PKG_JSON
```

Sources: [dash/version.py:1](), [dash/dash-renderer/package.json:1-94](), [components/dash-core-components/package.json:1-106](), [components/dash-html-components/package.json:1-63](), [components/dash-table/package.json:1-124]()

## Core Architecture

### Backend-Frontend Communication Flow

```mermaid
flowchart TD
    subgraph "Server-Side Python"
        DASH_PY["dash/dash.py::Dash.run"]
        FLASK_SERVER["flask.Flask::__call__"]
        CALLBACK_MAP["dash/_callback.py::CallbackMap.register"]
        LAYOUT_FUNC["dash/dash.py::Dash.layout"]
        UPDATE_ROUTE["dash/dash.py::_dash_update_component"]
    end
    
    subgraph "Client-Side Browser"
        RENDERER_MIN["dash-renderer/build/dash_renderer.min.js"]
        REDUX_STORE["dash-renderer/src/reducer.js::store"]
        DASH_WRAPPER["dash-renderer/src/components/DashWrapper.tsx::render"]
        CALLBACK_ACTION["dash-renderer/src/actions/callbacks.ts::executeCallback"]
    end
    
    DASH_PY --> FLASK_SERVER
    DASH_PY --> CALLBACK_MAP
    DASH_PY --> LAYOUT_FUNC
    CALLBACK_MAP --> UPDATE_ROUTE
    
    FLASK_SERVER <--"HTTP POST /_dash-update-component"--> RENDERER_MIN
    RENDERER_MIN --> REDUX_STORE
    REDUX_STORE --> DASH_WRAPPER
    CALLBACK_ACTION --> REDUX_STORE
    
    UPDATE_ROUTE -.callback execution.-> CALLBACK_MAP
    LAYOUT_FUNC -.initial layout.-> FLASK_SERVER
```

### Core Implementation Components

| Component | File Location | Purpose |
|-----------|---------------|---------|
| Main Application Class | `dash/dash.py` | Core `Dash` class and app lifecycle |
| Callback System | `dash/_callback.py` | Callback registration and execution |
| Dependency Classes | `dash/dependencies.py` | `Input`, `Output`, `State` classes |
| Client Renderer | `dash-renderer/src/` | React app managing frontend |
| Redux Store | `dash-renderer/src/reducer.js` | Client-side state management |
| Component Wrapper | `dash-renderer/src/components/DashWrapper.tsx` | React component lifecycle |

Sources: [dash/_dash_renderer.py:3-77](), [CHANGELOG.md:1-550]()

## Component Libraries

### Component Package Structure

```mermaid
graph TB
    subgraph "components/dash-core-components"
        DCC_PKG["package.json v3.2.0"]
        DCC_SRC["src/components/"]
        DCC_BUILD_SCRIPT["npm run build:backends"]
        DCC_BUILT["dash_core_components/"]
    end
    
    subgraph "components/dash-html-components"
        HTML_PKG["package.json v3.0.4"]
        HTML_SRC["src/components/"]
        HTML_BUILD_SCRIPT["npm run build:backends"]
        HTML_BUILT["dash_html_components/"]
    end
    
    subgraph "components/dash-table"
        TABLE_PKG["package.json v6.0.4"]
        TABLE_SRC["src/dash-table/"]
        TABLE_BUILD_SCRIPT["npm run private::build:backends"]
        TABLE_BUILT["dash_table/"]
    end
    
    DCC_SRC --> DCC_BUILD_SCRIPT
    DCC_BUILD_SCRIPT --> DCC_BUILT
    HTML_SRC --> HTML_BUILD_SCRIPT
    HTML_BUILD_SCRIPT --> HTML_BUILT
    TABLE_SRC --> TABLE_BUILD_SCRIPT
    TABLE_BUILD_SCRIPT --> TABLE_BUILT
```

### Component Library Details

| Library | Version | Main File | Package Directory |
|---------|---------|-----------|------------------|
| dash-core-components | `3.2.0` | `dash_core_components.js` | `components/dash-core-components/` |
| dash-html-components | `3.0.4` | `lib/index.js` | `components/dash-html-components/` |
| dash-table | `6.0.4` | `bundle.js` | `components/dash-table/` |

**Core Components Include:**
- **dcc**: `Graph`, `Dropdown`, `DatePickerRange`, `Slider`, `Input`, `Upload`
- **html**: All HTML elements (`Div`, `H1`, `Button`, `A`, etc.)
- **dash_table**: `DataTable` with sorting, filtering, editing capabilities

**Build Process:**
Each component library uses webpack and babel to compile from TypeScript/JavaScript source to distributable bundles, then generates Python, R, and Julia bindings.

Sources: [components/dash-core-components/package.json:1-106](), [components/dash-html-components/package.json:1-65](), [components/dash-table/package.json:1-125]()

## Callback System

The callback system is the core mechanism that makes Dash apps interactive. It connects user interface components to Python functions on the server.

```mermaid
flowchart TD
    subgraph "Client-Side (Browser)"
        A["User Interaction"]
        B["Component Event"]
        C["Dash Renderer"]
        D["Ajax Request"]
    end
    
    subgraph "Server-Side (Python)"
        E["Flask Endpoint"]
        F["Callback Registry"]
        G["Python Callback Function"]
        H["Output Update"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I["JSON Response"]
    I --> C
    C --> J["Component Update"]
```

When a user interacts with a component:

1. The interaction triggers an event in the browser.
2. Dash Renderer intercepts this event and sends an AJAX request to the server.
3. The server identifies the relevant callback function based on the inputs.
4. The callback function executes and returns new values for the specified outputs.
5. The response is sent back to the browser.
6. Dash Renderer updates the relevant components in the UI.

Sources: [CHANGELOG.md:1-550]()

## Component Generation System

### Multi-Language Component Generation Pipeline

```mermaid
flowchart LR
    subgraph "Source Components"
        REACT_SRC["src/components/*.tsx"]
        PROP_TYPES["PropTypes definitions"]
        DOCGEN["react-docgen metadata"]
    end
    
    subgraph "Generation Pipeline"
        EXTRACT_META["dash-generate-components CLI"]
        COMPONENT_GEN["dash/development/component_generator.py::ComponentGenerator"]
        TYPING_MODULE["dash/development/_py_prop_typing.py"]
    end
    
    subgraph "Python Output"
        PY_GEN["dash/development/_py_components_generation.py::write_class"]
        PY_CLASSES["__init__.py with Component classes"]
    end
    
    subgraph "R Output"
        R_GEN["dash/development/_r_components_generation.py::write_r_file"]
        R_FUNCTIONS["R package functions"]
    end
    
    subgraph "Julia Output"
        JL_GEN["dash/development/_jl_components_generation.py::write_jl_file"]
        JL_STRUCTS["Julia module structs"]
    end
    
    REACT_SRC --> EXTRACT_META
    PROP_TYPES --> EXTRACT_META
    EXTRACT_META --> DOCGEN
    DOCGEN --> COMPONENT_GEN
    COMPONENT_GEN --> TYPING_MODULE
    TYPING_MODULE --> PY_GEN
    COMPONENT_GEN --> R_GEN
    COMPONENT_GEN --> JL_GEN
    
    PY_GEN --> PY_CLASSES
    R_GEN --> R_FUNCTIONS
    JL_GEN --> JL_STRUCTS
```

### Generation Command Line Tools

**dash-generate-components CLI:**
- Extracts component metadata from React source files
- Generates Python classes with proper type hints via `_py_prop_typing.py`
- Creates R package functions with documentation
- Builds Julia module definitions

**Example Build Commands:**
```bash
# From components/dash-core-components/package.json build script
dash-generate-components ./src/components dash_core_components -p package-info.json

# Multi-language generation with prefixes
dash-generate-components ./src/components dash_core_components \
  --r-prefix 'dcc' --r-suggests 'dash,dashHtmlComponents,jsonlite,plotly' \
  --jl-prefix 'dcc'

# Custom typing module support (v3.0.0+)
dash-generate-components ./src/components dash_core_components \
  -t dash_prop_typing
```

### Type System Integration

The generation system now includes comprehensive Python type hints (added in v3.0.0) through the `_py_prop_typing.py` module, enabling static type checking and better IDE support.

Sources: [components/dash-core-components/package.json:27-28](), [components/dash-html-components/package.json:21-22](), [components/dash-table/package.json:20-21](), [CHANGELOG.md:95-100]()

## Dash Renderer

### Client-Side Runtime Architecture

```mermaid
flowchart TD
    subgraph "dash-renderer v2.2.0"
        INDEX_JS["dash-renderer/src/index.js"]
        APP_PROVIDER["dash-renderer/src/AppProvider.jsx"]
        REDUCER_JS["dash-renderer/src/reducer.js"]
        CALLBACKS_TS["dash-renderer/src/actions/callbacks.ts"]
        DASH_WRAPPER["dash-renderer/src/components/DashWrapper.tsx"]
    end
    
    subgraph "React Dependencies"
        REACT_18["react@18.3.1"]
        REACTDOM_18["react-dom@18.3.1"]
        REDUX_4["redux@4.2.1"]
        REACT_REDUX_8["react-redux@8.0.5"]
        PROP_TYPES["prop-types@15.8.1"]
    end
    
    subgraph "Build Output"
        MIN_JS["dash-renderer/build/dash_renderer.min.js"]
        DEV_JS["dash-renderer/build/dash_renderer.dev.js"]
        SOURCE_MAP["dash-renderer/build/dash_renderer.min.js.map"]
    end
    
    INDEX_JS --> APP_PROVIDER
    APP_PROVIDER --> REDUCER_JS
    REDUCER_JS --> CALLBACKS_TS
    DASH_WRAPPER --> REDUCER_JS
    
    REACT_18 --> INDEX_JS
    REACTDOM_18 --> INDEX_JS
    REDUX_4 --> REDUCER_JS
    REACT_REDUX_8 --> APP_PROVIDER
    PROP_TYPES --> INDEX_JS
    
    INDEX_JS --> MIN_JS
    INDEX_JS --> DEV_JS
    INDEX_JS --> SOURCE_MAP
```

### Renderer Configuration

**React Version Management:**
The renderer supports multiple React versions via `dash/_dash_renderer.py::_set_react_version()`:
- `18.3.1` (default)
- `18.2.0` 
- `16.14.0`

**Runtime Dependencies Configuration:**
```python
# dash/_dash_renderer.py lines 21-53
_js_dist_dependencies = [
    "deps/polyfill@7.12.1.min.js",
    "deps/react@{v_react}.min.js", 
    "deps/react-dom@{v_reactdom}.min.js",
    "deps/prop-types@15.8.1.min.js"
]
```

**Component Developer API (v3.0.0+):**
- `window.dash_component_api` - Global API replacing deprecated `_dashprivate`
- `dash_component_api.useDashContext()` - React hook for accessing Redux store
- `dash_component_api.ExternalWrapper` - Renders components outside layout tree
- `dash_component_api.getLayout(path)` - Access layout components by path

Sources: [dash/dash-renderer/package.json:1-94](), [dash/_dash_renderer.py:10-77](), [CHANGELOG.md:128-138]()

## Application Structure Example

A simple Dash application has the following structure:

```python
import dash
from dash import dcc, html
import plotly.express as px

# Initialize the app
app = dash.Dash(__name__)

# Define the layout
app.layout = html.Div([
    html.H1('Hello Dash'),
    dcc.Graph(
        id='example-graph',
        figure=px.line(x=[1, 2, 3], y=[1, 4, 9])
    )
])

# Run the app
if __name__ == '__main__':
    app.run()
```

The application consists of:
1. A Dash application instance
2. A layout defining the UI components
3. (Optionally) Callbacks to make the app interactive
4. A server runner to start the application

Sources: [README.md:11-33]()

## Key Features

### Multi-Page Applications

Dash provides a pages system for building multi-page applications with routing:

```mermaid
flowchart TD
    subgraph "Dash Pages System"
        A["register_page()"]
        B["PAGE_REGISTRY"]
        C["dcc.Location"]
        D["URL Path"]
        E["path_to_page()"]
        F["Page Container"]
        G["Dynamic Layout"]
    end
    
    A --> B
    C --> D
    D --> E
    E --> B
    B --> F
    F --> G
```

Sources: [CHANGELOG.md:505-516]()

### Background Callbacks

For long-running operations, Dash offers background callbacks:

```mermaid
flowchart LR
    subgraph "Background Callbacks"
        A["@app.background_callback"]
        B["Background Task"]
        C["Progress Updates"]
        D["Task Completion"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E["UI Progress Indicator"]
    D --> F["Final Output Update"]
```

Sources: [CHANGELOG.md:83-91](), [CHANGELOG.md:512-527]()

### Pattern-Matching Callbacks

Dash supports dynamic callbacks with pattern matching:

```mermaid
flowchart LR
    subgraph "Pattern Matching"
        A["MATCH"] 
        B["ALL"]
        C["ALLSMALLER"]
    end
    
    A --> D["Dynamic Component IDs"]
    B --> E["Multiple Components"]
    C --> F["Hierarchical Updates"]
```

Sources: [CHANGELOG.md:1-550]()

## Development and Testing Infrastructure

### Build System

```mermaid
flowchart TB
    subgraph "Build Pipeline"
        NPM["npm ci"]
        WEBPACK["webpack --mode production"]
        BABEL["@babel/cli"]
        GENERATE["dash-generate-components"]
    end
    
    subgraph "Testing Infrastructure (606.33 importance)"
        PYTEST["pytest"]
        SELENIUM["ChromeDriver + Selenium"]
        KARMA["karma + mocha"]
        PERCY["Percy Visual Testing"]
    end
    
    subgraph "CI/CD (.circleci/config.yml)"
        PARALLEL["Parallel Test Execution"]
        PYVERSIONS["Python 3.8, 3.12"]
        ENVS["Multiple Environments"]
    end
    
    NPM --> WEBPACK
    WEBPACK --> BABEL
    BABEL --> GENERATE
    
    PYTEST --> SELENIUM
    KARMA --> PERCY
    
    PARALLEL --> PYVERSIONS
    PYVERSIONS --> ENVS
```

### Testing Framework Components

| Test Type | Framework | Location | Purpose |
|-----------|-----------|----------|---------|
| Integration Tests | `pytest` + `selenium` | `tests/integration/` | Browser-based testing |
| Unit Tests | `pytest` | `tests/unit/` | Python component testing |
| JS Unit Tests | `karma` + `mocha` | `dash-renderer/tests/` | Renderer testing |
| Visual Tests | `Percy` | Various | UI regression testing |

**Testing Utilities:**
- `dash.testing.application_runners` - Test app lifecycle management
- `dash_duo`, `dash_br` fixtures - Browser automation helpers
- `ThreadedRunner`, `ProcessRunner` - App execution environments

### Development Commands

**Component Development:**
```bash
# Build all components
npm run build

# Update specific component
dash-update-components "dash-core-components"

# Setup test dependencies  
npm run setup-tests.py
```

Sources: [CONTRIBUTING.md:92-156](), [CHANGELOG.md:1-550]()

## Conclusion

Dash provides a comprehensive framework for building interactive web applications using Python. Its architecture combines the power of Python data processing with the interactivity of modern web applications through React and Plotly.js. The component system, callback mechanism, and renderer work together to create a seamless development experience for data scientists and developers.

For more specific details about each subsystem, refer to the following wiki pages:
- [Core Architecture](#1.1)
- [Component Libraries](#1.2)
- [Callback System](#2.2)
- [Pattern-Matching Callbacks](#2.3)
- [Background Callbacks](#2.4)
- [Multi-page Applications](#5.1)

---


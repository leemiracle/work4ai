<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/fava · page 4 Extension System · fetched 2026-11-12 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/extension-api.d.ts](frontend/src/extension-api.d.ts)
- [src/fava/application.py](src/fava/application.py)
- [src/fava/core/attributes.py](src/fava/core/attributes.py)
- [src/fava/core/budgets.py](src/fava/core/budgets.py)
- [src/fava/core/extensions.py](src/fava/core/extensions.py)
- [src/fava/core/misc.py](src/fava/core/misc.py)
- [src/fava/core/query_shell.py](src/fava/core/query_shell.py)
- [src/fava/ext/__init__.py](src/fava/ext/__init__.py)
- [src/fava/ext/auto_commit.py](src/fava/ext/auto_commit.py)
- [src/fava/ext/fava_ext_test/FavaExtTest.js](src/fava/ext/fava_ext_test/FavaExtTest.js)
- [src/fava/ext/fava_ext_test/templates/FavaExtTestInclude.html](src/fava/ext/fava_ext_test/templates/FavaExtTestInclude.html)
- [src/fava/ext/portfolio_list/PortfolioList.js](src/fava/ext/portfolio_list/PortfolioList.js)
- [src/fava/ext/portfolio_list/__init__.py](src/fava/ext/portfolio_list/__init__.py)
- [src/fava/ext/portfolio_list/templates/PortfolioList.html](src/fava/ext/portfolio_list/templates/PortfolioList.html)
- [src/fava/help/__init__.py](src/fava/help/__init__.py)
- [src/fava/help/_index.md](src/fava/help/_index.md)
- [src/fava/help/beancount_syntax.md](src/fava/help/beancount_syntax.md)
- [src/fava/help/budgets.md](src/fava/help/budgets.md)
- [src/fava/help/conversion.md](src/fava/help/conversion.md)
- [src/fava/help/extensions.md](src/fava/help/extensions.md)
- [src/fava/help/features.md](src/fava/help/features.md)
- [src/fava/help/import.md](src/fava/help/import.md)
- [src/fava/templates/_query_table.html](src/fava/templates/_query_table.html)
- [src/fava/templates/macros/_commodity_macros.html](src/fava/templates/macros/_commodity_macros.html)
- [tests/data/extension-report-example.beancount](tests/data/extension-report-example.beancount)
- [tests/test_application.py](tests/test_application.py)
- [tests/test_core_budgets.py](tests/test_core_budgets.py)
- [tests/test_ext.py](tests/test_ext.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_help.py](tests/test_help.py)

</details>



Fava's extension system allows developers to customize and extend Fava's functionality through Python modules. This document explains how the extension system works, how to create and configure extensions, and the various capabilities extensions can provide.

## Overview of the Extension System

The extension system allows developers to:
- Hook into various Fava events (file loading, entry modifications, etc.)
- Create custom report pages that integrate with Fava's UI
- Add JavaScript functionality to enhance the frontend
- Define custom endpoints to handle specific HTTP requests

The extension system is designed to be modular, allowing users to add functionality without modifying Fava's core code.

## Extension System Architecture

### Components and Relationships

```mermaid
graph TB
    subgraph "Fava Core [src/fava/core/]"
        FL["FavaLedger"]
        EM["ExtensionModule"]
        FL --> EM
    end
    
    subgraph "Extension API [src/fava/ext/]"
        FEB["FavaExtensionBase"]
        FE["find_extensions()"]
        EE["extension_endpoint"]
        
        EM -- calls --> FE
        EM -- manages --> FEB
    end
    
    subgraph "Extension Features"
        HKS["Hooks (after_load_file, etc.)"]
        REP["report_title / Templates"]
        JSM["has_js_module / JS Files"]
        ENP["endpoints dict"]
        
        FEB --> HKS
        FEB --> REP
        FEB --> JSM
        FEB --> ENP
    end
```

Sources: [src/fava/ext/__init__.py:45-135](), [src/fava/core/extensions.py:32-40]()

The extension system centers around the `FavaExtensionBase` class, which serves as the foundation for all extensions. When Fava initializes, the `ExtensionModule` discovers and loads extensions registered in the Beancount file via `find_extensions`, instantiates them, and integrates them into the application.

### Extension Discovery and Loading Process

```mermaid
sequenceDiagram
    participant BF as "Beancount File"
    participant EM as "ExtensionModule"
    participant FE as "find_extensions()"
    participant FEB as "FavaExtensionBase Subclass"
    
    EM->>BF: query Custom entries for "fava-extension"
    loop For each extension entry
        EM->>FE: find_extensions(ledger_path, extension_name)
        FE->>FE: sys.path.insert(0, base_path)
        FE->>FE: importlib.import_module(name)
        FE-->>EM: return list[type[FavaExtensionBase]]
        
        loop For each class found
            EM->>FEB: Instantiate(ledger, config_string)
            FEB->>FEB: ast.literal_eval(config)
            FEB->>FEB: inspect members for endpoint_key
            FEB-->>EM: return instance
            EM->>EM: store in self._instances
        end
    end
```

Sources: [src/fava/ext/__init__.py:137-182](), [src/fava/core/extensions.py:41-82](), [src/fava/ext/__init__.py:76-89]()

## Registering Extensions

Extensions are registered in the Beancount file using the `fava-extension` custom directive:

```beancount
2010-01-01 custom "fava-extension" "extension-name"
2010-01-01 custom "fava-extension" "extension-with-options" "{'option': 'config_value'}"
```

The first argument is the module name to load. The second (optional) argument is a configuration string parsed as a Python literal using `ast.literal_eval()`. Fava ensures that duplicate extensions are not loaded and reports `FavaExtensionError` if loading fails.

Sources: [src/fava/help/extensions.md:39-55](), [src/fava/core/extensions.py:47-59](), [src/fava/ext/__init__.py:86-89]()

## Creating Extensions

To create a custom extension:

1. Create a Python module (file or package).
2. Define a class that inherits from `FavaExtensionBase`.
3. Add desired functionality by overriding methods or defining attributes.
4. Register the extension in your Beancount file.

### Basic Extension Structure

```python
from fava.ext import FavaExtensionBase

class MyExtension(FavaExtensionBase):
    """My custom Fava extension."""
    
    # Optional: Add a report page
    report_title = "My Custom Report"
    
    # Optional: Include JavaScript functionality
    has_js_module = True
    
    def after_load_file(self) -> None:
        """Hook called after a ledger file has been loaded."""
        # Custom processing logic here
```

Sources: [src/fava/ext/__init__.py:45-135](), [src/fava/help/extensions.md:9-19]()

## Extension Hooks

Extensions can implement various hook methods to execute code at specific points in Fava's operation. These are managed by `ExtensionModule` which iterates through all loaded instances to trigger the hooks.

| Hook Method | Trigger Description |
| :--- | :--- |
| `after_load_file()` | Called after a ledger file has been loaded. |
| `before_request()` | Called before each client request (Flask lifecycle). |
| `after_entry_modified(entry, new_lines)` | Called after an entry has been modified via the UI. |
| `after_insert_entry(entry)` | Called after a new entry has been inserted. |
| `after_delete_entry(entry)` | Called after an entry has been deleted. |
| `after_insert_metadata(entry, key, value)` | Called after metadata has been added to an entry. |
| `after_write_source(path, source)` | Called after source text has been written to disk. |

Sources: [src/fava/ext/__init__.py:110-134](), [src/fava/core/extensions.py:99-137](), [src/fava/help/extensions.md:62-96]()

## Extension Reports

Extensions can add custom report pages to Fava by:

1. Setting the `report_title` attribute in the extension class.
2. Creating a template file in a `templates` subdirectory with the same name as the extension class.

### Template Discovery and Loading

The extension system uses a custom Jinja environment via `jinja_env` that overlays the extension's template directory onto the main Flask application's loader.

```python
    @cached_property
    def jinja_env(self) -> jinja2.Environment:
        """Jinja env for this extension."""
        ext_loader = jinja2.FileSystemLoader(self.extension_dir / "templates")
        loader = jinja2.ChoiceLoader([ext_loader, current_app.jinja_loader])
        return current_app.jinja_env.overlay(loader=loader)
```

Sources: [src/fava/ext/__init__.py:96-108](), [src/fava/help/extensions.md:14-18]()

## Extension Endpoints

Extensions can define custom API endpoints using the `extension_endpoint` decorator. These are collected into the `self.endpoints` dictionary during initialization by inspecting class members.

```python
from fava.ext import FavaExtensionBase, extension_endpoint

class MyExtension(FavaExtensionBase):
    @extension_endpoint
    def my_endpoint(self):
        """Handle requests to /extension/MyExtension/my_endpoint"""
        return "Response data"
        
    @extension_endpoint("custom_name", ["GET", "POST"])
    def another_endpoint(self):
        """Handle GET/POST requests to /extension/MyExtension/custom_name"""
        return "Response data"
```

Sources: [src/fava/ext/__init__.py:76-82](), [src/fava/ext/__init__.py:189-232]()

## JavaScript Integration

Extensions can include JavaScript modules for frontend functionality by setting `has_js_module = True`. The JavaScript file must match the class name (e.g., `PortfolioList.js` for `class PortfolioList`).

### JavaScript Lifecycle Events
The frontend extension API (defined in `extension-api.d.ts`) supports the following functions:
- `init`: Called when a Fava report is first opened.
- `onPageLoad`: Called when any page in Fava is loaded (navigation).
- `onExtensionPageLoad`: Called specifically when the extension's report page is loaded.

Sources: [src/fava/help/extensions.md:20-31](), [src/fava/ext/portfolio_list/__init__.py:17-22]()

## Built-in Extensions Examples

### Portfolio List
A sample extension that provides a custom report. It sets `report_title = "Portfolio List"` and `has_js_module = True`. It implements a method `portfolio_accounts` to process ledger data for its custom template.
Sources: [src/fava/ext/portfolio_list/__init__.py:1-29]()

### Auto Commit
An extension that hooks into `after_write_source` and `after_insert_entry` to automatically perform `git commit` operations when the ledger file is updated.
Sources: [src/fava/ext/auto_commit.py:1-56]()

## Extension System Integration with Fava

```mermaid
graph TB
    subgraph "Fava Request Lifecycle [src/fava/application.py]"
        REQ["HTTP Request"]
        BR_CALL["ExtensionModule.before_request()"]
        JSON_API["json_api Blueprint"]
        REQ --> BR_CALL
        BR_CALL --> JSON_API
    end
    
    subgraph "Internal Processing [src/fava/core/extensions.py]"
        AIE["after_insert_entry()"]
        AEM["after_entry_modified()"]
        AWS["after_write_source()"]
    end

    subgraph "Data Flow"
        FL["FavaLedger"] -- provides --> FEB["FavaExtensionBase.ledger"]
        FEB -- hooks into --> AIE
        FEB -- hooks into --> AEM
        FEB -- hooks into --> AWS
    end
```

Sources: [src/fava/ext/__init__.py:45-135](), [src/fava/core/extensions.py:99-137](), [src/fava/application.py:1-15]()

---


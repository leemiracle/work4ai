<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · extra page Block Editor and Diagnostics API · fetched 2026-11-19 -->

# Block Editor and Diagnostics API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/web/api/block/diagnostics/base_diagnostic.py](kirara_ai/web/api/block/diagnostics/base_diagnostic.py)
- [kirara_ai/web/api/block/diagnostics/import_check.py](kirara_ai/web/api/block/diagnostics/import_check.py)
- [kirara_ai/web/api/block/diagnostics/jedi_syntax_check.py](kirara_ai/web/api/block/diagnostics/jedi_syntax_check.py)
- [kirara_ai/web/api/block/diagnostics/mandatory_function.py](kirara_ai/web/api/block/diagnostics/mandatory_function.py)
- [kirara_ai/web/api/block/diagnostics/pyflakes_check.py](kirara_ai/web/api/block/diagnostics/pyflakes_check.py)
- [kirara_ai/web/api/block/python_lsp.py](kirara_ai/web/api/block/python_lsp.py)
- [kirara_ai/web/api/block/routes.py](kirara_ai/web/api/block/routes.py)
- [kirara_ai/workflow/core/block/type_system.py](kirara_ai/workflow/core/block/type_system.py)

</details>



## Purpose and Scope
This page details the implementation of the Block Editor and Diagnostics API within the `kirara-ai` web subsystem. It covers the block registry REST API endpoints, the real-time Python Language Server Protocol (LSP) integration over WebSockets using `pygls`, and the multi-layered diagnostic checking system (comprising Jedi syntax checks, Pyflakes semantic analysis, import validation, and mandatory function enforcement) that empowers the visual workflow block editor.

Sources: `[kirara_ai/web/api/block/routes.py:1-147]()`, `[kirara_ai/web/api/block/python_lsp.py:1-158]()`

---

## 1. Block Registry REST API

The block registry REST API exposes workflow block metadata, type configurations, and compatibility matrices to the frontend visual editor. Defined under the `block_bp` Quart Blueprint (`[kirara_ai/web/api/block/routes.py:14-17]()`), all endpoints require authentication via the `require_auth` decorator (`[kirara_ai/web/api/block/routes.py:19]()`).

### Key Endpoints and Handlers

| Route | Method | Handler Function | Description |
| :--- | :--- | :--- | :--- |
| `/types` | `GET` | `list_block_types()` | Resolves all block types from `BlockRegistry`, extracts inputs/outputs/configs, and executes dynamic options providers (`[kirara_ai/web/api/block/routes.py:18-47]()`). |
| `/types/<type_name>` | `GET` | `get_block_type()` | Retrieves detailed metadata, configuration schemas, and options for a specific block type (`[kirara_ai/web/api/block/routes.py:50-77]()`). |
| `/types/compatibility` | `GET` | `get_type_compatibility()` | Returns the type compatibility map computed by `TypeSystem` (`[kirara_ai/web/api/block/routes.py:80-85]()`, `[kirara_ai/workflow/core/block/type_system.py:109-124]()`). |

```mermaid
graph TD
    Client["Client WebUI"] -->|GET /types| ListRoute["list_block_types()"]
    Client -->|GET /types/<type_name>| GetRoute["get_block_type()"]
    Client -->|GET /types/compatibility| CompatRoute["get_type_compatibility()"]
    
    ListRoute --> Container["g.container"]
    GetRoute --> Container
    CompatRoute --> Container
    
    Container --> Reg["BlockRegistry"]
    Reg --> TS["TypeSystem"]
    TS --> Map["get_compatibility_map()"]
```
*Figure 1: Block Registry REST API Data Flow*

Sources: `[kirara_ai/web/api/block/routes.py:18-86]()`, `[kirara_ai/workflow/core/block/type_system.py:109-124]()`

---

## 2. Python LSP Integration & WebSocket Transport

To support inline Python editing inside custom script blocks, `kirara-ai` embeds a lightweight Python Language Server (`PythonLanguageServer`) communicating over Quart WebSockets (`[kirara_ai/web/api/block/routes.py:87-147]()`).

### Transport Architecture

Because `pygls` expects synchronous transport write operations while Quart WebSockets are asynchronous, `QuartWsTransport` bridges the gap by routing messages through an `asyncio.Queue` (`[kirara_ai/web/api/block/python_lsp.py:29-44]()`).

```mermaid
graph TD
    Client["Frontend Monaco Editor"] -->|WebSocket /code/lsp| QuartWs["Quart Websocket Handler"]
    QuartWs -->|receiver() json.loads| LSP["PythonLanguageServer"]
    LSP -->|QuartWsTransport.write| Queue["asyncio.Queue"]
    Queue -->|sender() websocket.send| QuartWs
    QuartWs --> Client
```
*Figure 2: WebSocket LSP Transport Architecture*

### Handled LSP Features
`PythonLanguageServer` registers standard LSP features configured via `pygls` decorators (`[kirara_ai/web/api/block/python_lsp.py:93-158]()`):
* `TEXT_DOCUMENT_COMPLETION`: Contextual autocompletion powered by Jedi (`[kirara_ai/web/api/block/python_lsp.py:97-101]()`).
* `TEXT_DOCUMENT_HOVER`: Type and documentation tooltips (`[kirara_ai/web/api/block/python_lsp.py:103-107]()`).
* `TEXT_DOCUMENT_SIGNATURE_HELP`: Parameter help on trigger characters (`[kirara_ai/web/api/block/python_lsp.py:109-113]()`).
* `TEXT_DOCUMENT_DEFINITION`: Jump-to-definition support (`[kirara_ai/web/api/block/python_lsp.py:115-119]()`).
* `TEXT_DOCUMENT_DOCUMENT_SYMBOL`: Symbol indexing (`[kirara_ai/web/api/block/python_lsp.py:121-125]()`).
* Lifecycle Hooks (`did_open`, `did_change`, `did_save`) which trigger diagnostic publishers (`[kirara_ai/web/api/block/python_lsp.py:127-148]()`).

Sources: `[kirara_ai/web/api/block/routes.py:87-148]`, `[kirara_ai/web/api/block/python_lsp.py:1-158]()`

---

## 3. Diagnostics Engine & Checkers

The diagnostics subsystem performs static analysis on user-written block scripts. All checkers inherit from `BaseDiagnostic` (`[kirara_ai/web/api/block/diagnostics/base_diagnostic.py:13-91]()`), which provides utility methods like `_create_diagnostic()` and AST type stringification (`_ast_node_to_string()`).

```mermaid
graph TD
    Doc["Workspace Document"] --> LS["PythonLanguageServer"]
    LS --> Imp["ImportDiagnostic"]
    LS --> Jed["JediSyntaxErrorDiagnostic"]
    LS --> Pyf["PyflakesDiagnostic"]
    LS --> Man["MandatoryFunctionDiagnostic"]
    
    Imp --> |"ast & importlib.util"| Diags["List[Diagnostic]"]
    Jed --> |"jedi.Script"| Diags
    Pyf --> |"pyflakes_api.check"| Diags
    Man --> |"ast.FunctionDef"| Diags
```
*Figure 3: Diagnostic Checkers Execution Architecture*

### Checker Modules

1. **Base Diagnostic (`BaseDiagnostic`)**:
   Defines the abstract `check(doc)` interface and code action registration hooks (`[kirara_ai/web/api/block/diagnostics/base_diagnostic.py:13-46]()`). Also contains robust helpers to map AST node positions to LSP `Range` structures (`[kirara_ai/web/api/block/diagnostics/base_diagnostic.py:47-91]()`).

2. **Jedi Syntax Error Diagnostic (`JediSyntaxErrorDiagnostic`)**:
   Leverages `jedi.Script(code=source, path=path)` to extract syntax errors even in incomplete code snippets, mapping Jedi's 1-based coordinates to LSP 0-based ranges (`[kirara_ai/web/api/block/diagnostics/jedi_syntax_check.py:14-86]()`).

3. **Pyflakes Code Check (`PyflakesDiagnostic`)**:
   Uses a custom `_LspReporter` to capture warnings, unused imports, undefined names, and syntax problems reported by `pyflakes` (`[kirara_ai/web/api/block/diagnostics/pyflakes_check.py:17-127]()`). It also populates diagnostic `data` fields to support quick fixes such as removing unused imports (`[kirara_ai/web/api/block/diagnostics/pyflakes_check.py:112-174]()`).

4. **Import Check (`ImportDiagnostic`)**:
   Parses import statements using `ast` and validates module resolution via `importlib.util.find_spec()` and `importlib.util.resolve_name()` for relative imports within the file package context (`[kirara_ai/web/api/block/diagnostics/import_check.py:16-145]()`).

5. **Mandatory Function Diagnostic (`MandatoryFunctionDiagnostic`)**:
   Ensures that script blocks implement specific required function signatures (such as main execution entry points) by comparing expected name, parameter lists, parameter type hints, and return annotations against AST function definitions (`[kirara_ai/web/api/block/diagnostics/mandatory_function.py:15-158]()`).

Sources: `[kirara_ai/web/api/block/diagnostics/base_diagnostic.py:1-157]()`, `[kirara_ai/web/api/block/diagnostics/jedi_syntax_check.py:1-86]()`, `[kirara_ai/web/api/block/diagnostics/import_check.py:1-145]()`, `[kirara_ai/web/api/block/diagnostics/pyflakes_check.py:1-174]()`, `[kirara_ai/web/api/block/diagnostics/mandatory_function.py:1-158]()`, `[kirara_ai/web/api/block/python_lsp.py:45-92]()`

---


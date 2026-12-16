<!-- source: DeepWiki mcp.deepwiki.com · repo c3rb3ru5d3d53c/binlex · page 5 IDA Pro Integration · fetched 2026-11-16 -->

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/ida/.gitignore](plugins/ida/.gitignore)
- [plugins/ida/README.md](plugins/ida/README.md)
- [plugins/ida/binlex_ida.py](plugins/ida/binlex_ida.py)
- [plugins/ida/core/config.py](plugins/ida/core/config.py)
- [plugins/ida/core/context.py](plugins/ida/core/context.py)
- [plugins/ida/core/copying.py](plugins/ida/core/copying.py)
- [plugins/ida/core/disassembly.py](plugins/ida/core/disassembly.py)
- [plugins/ida/core/indexing.py](plugins/ida/core/indexing.py)
- [plugins/ida/core/plugin_runtime.py](plugins/ida/core/plugin_runtime.py)
- [plugins/ida/pyproject.toml](plugins/ida/pyproject.toml)
- [plugins/ida/ui/config_editor.py](plugins/ida/ui/config_editor.py)
- [plugins/ida/ui/dialogs.py](plugins/ida/ui/dialogs.py)
- [plugins/ida/ui/results.py](plugins/ida/ui/results.py)

</details>



The Binlex IDA Pro plugin provides a minimal frontend for `binlex-web`, enabling local disassembly and genetic trait extraction within IDA Pro while leveraging a remote server for indexing, similarity search, and symbol-backed rename suggestions.

For details on the features provided by this integration, see [Plugin Features](#5.1). For documentation on the graphical interface and menus, see [Plugin UI](#5.2).

## Architecture Overview

The plugin is designed to bridge the IDA Pro environment with the Binlex genetic analysis framework and the `binlex-web` server. It performs local disassembly using the `binlex` Python library and communicates with the server via the `Web` client class.

### System Component Bridge
The following diagram illustrates how IDA Pro entities map to Binlex code entities and how they are processed through the plugin architecture.

```mermaid
graph TD
    subgraph "IDA Pro Space"
        A["Screen Cursor / Selection"] -- "ida_kernwin.get_screen_ea()" --> B["EA (Address)"]
        B -- "ida_funcs.get_func()" --> C["ida_funcs.func_t"]
    end

    subgraph "Plugin Core Space"
        C -- "resolve_function_context()" --> D["ResolvedContext"]
        D -- "disassemble_function_graph()" --> E["binlex.controlflow.Graph"]
        E -- "Function(address, graph)" --> F["binlex.controlflow.Function"]
    end

    subgraph "Remote Space (binlex-web)"
        F -- "web.index_graph()" --> G["LanceDB / Vector Store"]
        F -- "web.add_collection_symbol()" --> H["LocalDB (Metadata)"]
    end

    [plugins/ida/core/context.py:150-170]()
    [plugins/ida/core/disassembly.py:90-93]()
    [plugins/ida/core/indexing.py:115-134]()
```
Sources: [plugins/ida/core/context.py:150-170](), [plugins/ida/core/disassembly.py:90-93](), [plugins/ida/core/indexing.py:115-134]().

## Plugin Runtime and Hooks

The plugin lifecycle is managed by the `PluginController` class, which handles action registration, configuration loading, and UI hooks. It uses `ida_kernwin.UI_Hooks` to inject Binlex functionality into IDA's context menus.

### UI Integration Flow
```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Hooks as "PopupHooks"
    participant Ctrl as "PluginController"
    participant Web as "binlex-web"

    IDA->>Hooks: finish_populating_widget_popup()
    Hooks->>Ctrl: attach_disasm_popup()
    Ctrl->>IDA: attach_action_to_popup("binlex:mvp:index.block")
    Note over IDA, Ctrl: User selects "Index Block"
    Ctrl->>Ctrl: action_index_block()
    Ctrl->>Web: index_block(sha256, entity)
```
Sources: [plugins/ida/core/plugin_runtime.py:36-47](), [plugins/ida/core/plugin_runtime.py:49-120]().

## Configuration

The plugin relies on two configuration layers:
1.  **Plugin Configuration (`ida.toml`)**: Managed by the `PluginConfig` class, this stores `web_url`, `web_api_key`, and default indexing settings like `default_corpus`.
2.  **Binlex Configuration (`binlex.toml`)**: Standard Binlex configuration used for local trait extraction and embedding generation.

The plugin provides a built-in editor via `open_config_editor` to modify these files without leaving IDA Pro.

| Configuration Field | Type | Description |
| :--- | :--- | :--- |
| `web_url` | `str` | The URL of the `binlex-web` instance. |
| `web_api_key` | `str` | API key generated from the Binlex web user profile. |
| `default_corpus` | `str` | The target corpus for indexing and searches. |
| `default_threads` | `int` | Number of threads for local disassembly tasks. |

Sources: [plugins/ida/core/config.py:35-43](), [plugins/ida/ui/config_editor.py:13-20]().

## Integration Workflows

### Indexing and Symbols
When indexing functions or blocks, the plugin can optionally "push" symbols to the server. This is controlled by the `IndexRequest` parameters. If `symbol_push_mode` is set to `all` or `prefix`, the plugin uses `web.add_collection_symbol` to associate meaningful names (names not matching `AUTO_NAME_PATTERNS`) with the indexed traits.

### Local Trait Extraction
Before sending data to the server, the plugin performs local analysis:
- **Disassembly**: Uses `binlex.disassemblers.capstone.Disassembler` to build a `Graph`.
- **Genetics**: Extracts `Chromosome` patterns for instructions, blocks, and functions.
- **Hashing**: Generates `MinHash32` and `TLSH` locally for copy/paste or quick comparison.
- **Embeddings**: If local processors are configured, it generates vectors for similarity search.

Sources: [plugins/ida/core/indexing.py:19-25](), [plugins/ida/core/disassembly.py:81-87](), [plugins/ida/core/copying.py:138-160](), [plugins/ida/core/config.py:22-31]().

## Installation

The plugin includes a helper script `binlex_ida.py` to automate installation. It detects the IDA Pro plugins directory across Windows, macOS, and Linux and copies the runtime files.

```bash
# Standard installation
python -m binlex_ida install
```

Sources: [plugins/ida/binlex_ida.py:130-135](), [plugins/ida/README.md:31-37]().

---


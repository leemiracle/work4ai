<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 4 Plugins and Extensions · fetched 2026-11-12 -->

# Plugins and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)

</details>



## Purpose and Overview

This document provides a technical overview of Beancount's plugin system, which allows for extending and customizing the core behavior of Beancount. Plugins provide a powerful mechanism to transform, validate, and enhance financial data as it flows through the system. They operate between the parsing of entries and the validation phase, allowing for modifications to the stream of directives.

For information on importing external financial data, see [Data Import Framework](#4.1).

## Plugin System Architecture

Plugins form a crucial part of Beancount's processing pipeline, acting as transformation steps that can modify the stream of directives. The plugin system is orchestrated by [beancount/loader.py]() and operates on directives after parsing and booking but before final validation.

### Four-Stage Plugin Pipeline

Beancount's plugin architecture provides four distinct extension points, executed in sequence:

```mermaid
flowchart TD
    subgraph "Plugin Pipeline Stages"
        raw["Parsed Entries"] --> pre["PLUGINS_PRE Stage"]
        pre --> book["Booking & Interpolation"]
        book --> user["User Plugins Stage"]
        user --> auto["PLUGINS_AUTO Stage"]
        auto --> post["PLUGINS_POST Stage"]
        post --> final["Final Entries"]
    end
    
    subgraph "Stage Examples"
        pre_ex["beancount.ops.documents"] -.-> pre
        user_ex["User-defined plugins\n(via 'plugin' option)"] -.-> user
        auto_ex["beancount.plugins.auto"] -.-> auto
        post_ex["beancount.ops.pad\nbeancount.ops.balance"] -.-> post
    end
```

**Plugin Stage Characteristics:**

| Stage | Timing | Purpose | Examples |
|-------|--------|---------|----------|
| `PLUGINS_PRE` | Before booking | Auto-generate directives from files | `beancount.ops.documents` |
| User Plugins | After booking | Custom transformations | User-specified via `plugin` option |
| `PLUGINS_AUTO` | After user plugins | Convenience auto-features | `beancount.plugins.auto` |
| `PLUGINS_POST` | Final stage | Operations requiring complete booking | `beancount.ops.pad`, `beancount.ops.balance` |

The `plugin_processing_mode` option in [beancount/parser/options.py:625]() controls which stages are active. Future versions will support preset configurations like `PEDANTIC` and `AUTO`.

Sources: [beancount/parser/options.py:625-631](), [TODO:18-22](), Diagram 4 from context

Each plugin receives the complete list of entries, options map, and optional configuration string. Plugins can:

1. Add new entries (e.g., automatic transactions, padding)
2. Remove or filter existing entries
3. Modify entry attributes (postings, metadata, tags)
4. Validate entries and generate errors/warnings
5. Generate implicit entries from existing data

## Plugin Processing Mechanism

### Plugin Function Signature

Every Beancount plugin module must define a `__plugins__` attribute listing the transformation functions to run. Each function has this signature:

```python
def my_plugin(entries, options_map, config=None):
    """
    Args:
      entries: A list of directive instances.
      options_map: A dict of options parsed from the input file.
      config: Optional configuration string provided by user.
    Returns:
      A tuple of (new_entries, errors) where:
        new_entries: Modified list of directives
        errors: List of new error instances
    """
    new_entries = []
    errors = []
    # Transform entries...
    return new_entries, errors
```

The `__plugins__` attribute at module level specifies which functions to invoke:

```python
__plugins__ = ('my_plugin',)  # Tuple of function names
```

Sources: [beancount/parser/options.py:276-299](), [beancount/ops/pad.py:18](), [beancount/ops/balance.py:17]()

### Sequential Processing Flow

```mermaid
flowchart LR
    subgraph "Sequential Plugin Execution"
        entries0["entries₀"] --> plugin1["Plugin₁(entries, options)"]
        plugin1 --> entries1["entries₁\nerrors₁"]
        entries1 --> plugin2["Plugin₂(entries, options)"]
        plugin2 --> entries2["entries₂\nerrors₂"]
        entries2 --> pluginN["PluginN(entries, options)"]
        pluginN --> entriesN["entriesN\nerrorsN"]
    end
    
    errors1 -.accumulated.-> error_list["Combined\nError List"]
    errors2 -.accumulated.-> error_list
    errorsN -.accumulated.-> error_list
```

Plugins are processed sequentially, with each plugin receiving the output entries from the previous plugin. Errors accumulate across all plugins and are reported together.

### Processing Modes

The `plugin_processing_mode` option in [beancount/parser/options.py:625-630]() controls plugin execution:

```
option "plugin_processing_mode" "default"
```

| Mode | Behavior | Use Case |
|------|----------|----------|
| `default` | Runs preset plugins + user plugins | Standard usage |
| `raw` | Only user plugins, no presets | Full control over plugin ordering |

Future modes under development (per [TODO:18-22]()):
- `pedantic`: Include all validation plugins by default
- Additional preset configurations for common use cases

Sources: [beancount/parser/options.py:615-631](), [TODO:18-22]()

## Plugin Configuration

### Adding Plugins via Options

Plugins are configured in the Beancount file using the `plugin` option:

```
plugin "beancount.plugins.plugin_name"
plugin "beancount.plugins.plugin_name" "custom_config_string"
```

The configuration is validated by [beancount/parser/options.py:39-57]():
- First argument: Python module path (e.g., `beancount.plugins.check_commodity`)
- Second argument (optional): Configuration string passed to the plugin function

### Plugin Loading Process

```mermaid
flowchart TD
    option["'plugin' option in .beancount file"] --> validate["options_validate_plugin()"]
    validate --> tuple["(plugin_name, plugin_config)"]
    tuple --> store["Stored in options_map['plugin']"]
    store --> load["loader.py imports module"]
    load --> extract["Extract __plugins__ functions"]
    extract --> invoke["Invoke each function with\n(entries, options_map, config)"]
```

The loader [beancount/loader.py]() imports each plugin module and invokes the functions listed in its `__plugins__` attribute. Configuration strings are passed as the third argument to plugin functions.

### Configuration Example: check_average_cost

```python
# In .beancount file:
plugin "beancount.plugins.check_average_cost" "0.01"

# In plugin module:
def validate_average_cost(entries, options_map, config_str=None):
    if config_str and config_str.strip():
        tolerance = float(config_str)
    else:
        tolerance = DEFAULT_TOLERANCE
    # ... validation logic
```

Sources: [beancount/parser/options.py:39-57](), [beancount/parser/options.py:289-298](), [beancount/plugins/check_average_cost.py:38-57]()

## Core Plugins

Beancount includes several built-in plugins organized by their processing stage and purpose.

### PLUGINS_PRE Stage

These run before booking and are located in [beancount/ops/]():

| Plugin | Module | Purpose |
|--------|--------|---------|
| `process_documents` | [beancount/ops/documents.py:35-67]() | Auto-generates Document directives from files in configured directories matching pattern `YYYY-MM-DD.*` |
| `verify_document_files_exist` | [beancount/ops/documents.py:70-89]() | Validates that Document directives reference existing files |

The `documents` plugin uses the `documents` option from [beancount/parser/options.py:580-586]() to locate document directories.

### PLUGINS_POST Stage

These run after booking is complete and are located in [beancount/ops/]():

| Plugin | Module | Purpose |
|--------|--------|---------|
| `pad` | [beancount/ops/pad.py:29-203]() | Inserts Transaction entries to fulfill Balance checks by padding accounts |
| `check` | [beancount/ops/balance.py:48-185]() | Validates Balance directives against computed account balances |

Both plugins use tolerances from [beancount/core/interpolate.py:97-218]() to determine acceptable balance differences.

### User-Stage Plugins

These are explicitly loaded via `plugin` options and located in [beancount/plugins/]():

#### Validation Plugins

| Plugin | File | Purpose | Configuration |
|--------|------|---------|---------------|
| `check_commodity` | [beancount/plugins/check_commodity.py]() | Validates commodity declarations and metadata | None |
| `unique_prices` | [beancount/plugins/unique_prices.py]() | Ensures Price entries are unique | None |
| `commodity_attr` | [beancount/plugins/commodity_attr.py]() | Asserts metadata attributes on Commodity directives | Attribute name and valid values |
| `check_average_cost` | [beancount/plugins/check_average_cost.py:38-97]() | Validates cost basis in NONE booking accounts | Tolerance (default: 0.01) |

#### Automation Plugins

| Plugin | File | Purpose |
|--------|------|---------|
| `implicit_prices` | [beancount/plugins/implicit_prices.py]() | Generates Price directives from transaction costs |
| `auto_accounts` | [beancount/plugins/auto_accounts.py]() | Auto-creates Open directives for referenced accounts |
| `fill_account` | [beancount/plugins/fill_account.py]() | Inserts posting with default account for single-posting transactions |

#### Transaction Modification Plugins

| Plugin | File | Purpose | Configuration |
|--------|------|---------|---------------|
| `split_expenses` | [beancount/plugins/split_expenses.py]() | Splits expenses across accounts by ratio | Account mapping |
| `divert_expenses` | [beancount/plugins/divert_expenses.py]() | Diverts expenses to alternate accounts | Account/pattern pairs |
| `currency_accounts` | [beancount/plugins/currency_accounts.py]() | Implements trading accounts for currency conversions | None |
| `onecommodity` | [beancount/plugins/onecommodity.py]() | Enforces single commodity per account | Regex pattern for accounts |

The `onecommodity` plugin (per [CHANGES:287-290]()) supports options to:
- Skip accounts with explicit commodity declarations
- Exclude via `onecommodity: FALSE` metadata
- Filter accounts by regex pattern

#### Forecasting

| Plugin | File | Purpose |
|--------|------|---------|
| `forecast` | [beancount/plugins/forecast.py]() | Projects recurring transactions into the future |

Sources: [beancount/ops/documents.py:17](), [beancount/ops/pad.py:18](), [beancount/ops/balance.py:17](), [beancount/plugins/check_average_cost.py:25](), [CHANGES:155-156](), [CHANGES:287-290](), [CHANGES:401](), [CHANGES:435-447](), [CHANGES:761-765]()

## Creating Custom Plugins

### Plugin Module Structure

A Beancount plugin is a Python module with this structure:

```python
"""Plugin description."""

__plugins__ = ('plugin_function_name',)

# Define error types as NamedTuples
from typing import NamedTuple
from beancount.core import data

class MyPluginError(NamedTuple):
    source: data.Meta
    message: str
    entry: data.Directive

def plugin_function_name(entries, options_map, config=None):
    """Plugin implementation.
    
    Args:
      entries: List of directive instances.
      options_map: Dict from beancount.parser.options.
      config: Optional configuration string from 'plugin' option.
    Returns:
      Tuple of (new_entries, errors).
    """
    new_entries = []
    errors = []
    
    for entry in entries:
        # Transform/validate entries
        pass
    
    return new_entries, errors
```

### Error Reporting

Plugins report errors using NamedTuple classes with these fields:
- `source`: `data.Meta` - The entry's metadata (filename, line number)
- `message`: `str` - Human-readable error description
- `entry`: Directive instance or `None`

Examples from core plugins:
- [beancount/ops/pad.py:21-26]() defines `PadError`
- [beancount/core/interpolate.py:38-43]() defines `BalanceError`
- [beancount/parser/booking.py:20-23]() defines `BookingError`

### Metadata Fields for Generated Entries

Plugins can mark auto-generated postings using special metadata keys defined in [beancount/core/interpolate.py:220-228]():

```python
# Mark posting as automatically inserted
AUTOMATIC_META = '__automatic__'
meta = {AUTOMATIC_META: True}

# Mark posting as absorbing residual/rounding
AUTOMATIC_RESIDUAL = '__residual__'
meta = {AUTOMATIC_META: True, AUTOMATIC_RESIDUAL: True}

# Store inferred tolerances
AUTOMATIC_TOLERANCES = '__tolerances__'
```

These markers affect subsequent processing:
- `__automatic__` postings are skipped when inferring tolerances ([beancount/core/interpolate.py:169]())
- `__residual__` postings are ignored in residual calculations ([beancount/core/interpolate.py:90-91]())

### Common Plugin Patterns

```mermaid
flowchart TD
    subgraph "Plugin Implementation Patterns"
        iter["Iterate entries"] --> check{"Entry type?"}
        check -->|Transaction| process_txn["Process transaction\npostings"]
        check -->|Balance| validate["Validate balance"]
        check -->|Other| pass["Pass through"]
        
        process_txn --> modify["Modify/add postings"]
        validate --> error["Generate error if invalid"]
        
        modify --> accumulate["Add to new_entries"]
        error --> err_list["Add to errors"]
        pass --> accumulate
    end
```

### Accessing Options

Plugins commonly access these options from `options_map`:

| Option | Usage | Reference |
|--------|-------|-----------|
| `booking_method` | Default booking strategy | [beancount/parser/options.py:656-661]() |
| `tolerance_multiplier` | For inferring tolerances | [beancount/parser/options.py:537-542]() |
| `inferred_tolerance_default` | Explicit tolerance overrides | [beancount/parser/options.py:505-511]() |
| `operating_currency` | Main currencies | [beancount/parser/options.py:605]() |
| `account_rounding` | Account for residuals | [beancount/parser/options.py:432-437]() |

### Plugin Error Handling

Exceptions from plugins are caught by the loader and rendered with full stack traces (per [CHANGES:77-79]()). This aids debugging but means plugins should:
1. Catch expected exceptions internally
2. Return errors in the errors list
3. Let unexpected exceptions bubble up for debugging

Sources: [beancount/core/interpolate.py:220-228](), [beancount/ops/pad.py:21-26](), [beancount/core/interpolate.py:38-43](), [beancount/parser/booking.py:20-23](), [beancount/parser/options.py:656-661](), [CHANGES:77-79]()

## Advanced Plugin Topics

### Plugin Processing Mode Evolution

The `plugin_processing_mode` option is under active development to provide preset plugin configurations:

```
option "plugin_processing_mode" "default|raw"
```

Current modes:
- `default`: Runs preset PRE/POST plugins + user plugins
- `raw`: Only user-specified plugins for full control

Future modes (per [TODO:18-22]()):
- `pedantic`: Will include all validation plugins by default to catch more errors
- Additional presets for common use cases

### Interaction with Booking

Plugins in different stages interact with the booking system differently:

```mermaid
flowchart LR
    subgraph "Booking Integration"
        pre["PLUGINS_PRE"] --> unbooked["Unbooked\nEntries"]
        unbooked --> booking["booking.book()"]
        booking --> booked["Booked\nEntries"]
        booked --> user["User Plugins"]
        user --> interpolate["Interpolation"]
        interpolate --> post["PLUGINS_POST"]
    end
    
    booking -.uses.-> methods["booking_methods\nfrom Open directives"]
    interpolate -.uses.-> tolerances["infer_tolerances()"]
```

- PRE plugins: Work with raw, unbooked entries from parser
- User plugins: Receive entries after booking via [beancount/parser/booking.py:26-54]()
- POST plugins: Can rely on complete booking and interpolation

Booking uses `CostSpec` → `Cost` conversion ([beancount/parser/booking.py:195-212]()) and applies methods from [beancount/core/data.py]() like `STRICT`, `FIFO`, `LIFO`, `NONE`.

### Plugin Chaining and State

Plugins execute sequentially without shared state. To pass information between plugins:

1. **Use metadata**: Add custom metadata to entries
2. **Use specialized directive types**: Create custom directive classes
3. **Document dependencies**: Ensure correct plugin ordering

Example from core plugins:
- `implicit_prices` adds metadata to generated Price directives ([CHANGES:155-156]())
- `fill_account` uses `AUTOMATIC_META` marker ([beancount/core/interpolate.py:222]())

Sources: [TODO:18-22](), [beancount/parser/booking.py:26-54](), [beancount/parser/booking.py:195-212](), [beancount/core/interpolate.py:222](), [CHANGES:155-156]()

## Moving Core Functionality to Plugins

Beancount has been gradually refactoring some of its core functionality into plugins for better modularity:

1. Document directives processing
2. Balance checks
3. Open/Close directives
4. Pad directives

This approach allows for more flexibility in how these features are implemented and configured.

Sources: TODO file lines 591-714

## Conclusion

Beancount's plugin system provides a powerful mechanism for extending and customizing the processing of financial data. By understanding how plugins fit into the overall architecture and how they can be configured, users can leverage the built-in plugins or create custom ones to meet their specific accounting needs.

Sources: The overall system architecture diagrams and plugin references throughout the provided context.

---


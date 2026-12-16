<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 9 Configuration and Options · fetched 2026-11-12 -->

# Configuration and Options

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



## Purpose and Scope

This document describes Beancount's configuration system, which controls how the parser interprets input files, how tolerances are calculated for balance checks, how numbers are displayed, and how plugins are loaded and executed. Options are set using the `option` directive in Beancount input files and are processed into an `options_map` dictionary that is passed throughout the system.

For information about the display formatting system that uses these options, see [Display Context and Number Formatting](#2.3). For information about the plugin system controlled by options, see [Plugin Architecture](#4.2). For details on booking methods configured via options, see [Booking System](#3.2).

## Option System Architecture

### Core Data Structures

Beancount's option system is built around two primary data structures defined in [beancount/parser/options.py:151-179]():

```mermaid
classDiagram
    class OptDesc {
        +str name
        +Any default_value
        +Any example_value
        +Callable converter
        +str deprecated
        +str alias
    }
    
    class OptGroup {
        +str description
        +list~OptDesc~ options
    }
    
    class OptionsMap {
        <<dict>>
        +filename
        +include
        +plugin
        +booking_method
        +tolerance_multiplier
        +...
    }
    
    OptGroup --> OptDesc : contains
    OptDesc --> OptionsMap : populates
```

**Sources:** [beancount/parser/options.py:151-216]()

The `OptDesc` namedtuple defines a single option with its validation function (`converter`), default value, and optional deprecation message. The `Opt()` function at [beancount/parser/options.py:193-215]() provides a convenient constructor with sensible defaults.

### Validation Functions

Each option can specify a `converter` function that validates and transforms the input string. Common validators include:

| Validator Function | Purpose | Example |
|-------------------|---------|---------|
| `options_validate_boolean` | Parse true/false values | "TRUE" → True |
| `options_validate_tolerance` | Parse Decimal tolerance | "0.005" → D("0.005") |
| `options_validate_tolerance_map` | Parse currency:tolerance pairs | "USD:0.01" → ("USD", D("0.01")) |
| `options_validate_booking_method` | Validate booking method enum | "STRICT" → Booking.STRICT |
| `options_validate_root_account` | Validate root account names | "Assets" → "Assets" |
| `options_validate_leaf_account` | Validate leaf account names | "Opening-Balances" → "Opening-Balances" |
| `options_validate_plugin` | Parse plugin with config | "module:config" → ("module", "config") |
| `options_validate_processing_mode` | Validate processing mode | "raw" → "raw" |

**Sources:** [beancount/parser/options.py:24-149]()

### Option Processing Flow

```mermaid
flowchart TD
    Input["Input File\n(example.beancount)"]
    Parser["Parser\nLexer & Grammar"]
    OptionDirectives["Option Directives\noption 'name' 'value'"]
    Validator["Validator Function\n(converter)"]
    OptionsMap["options_map\n(dict)"]
    Loader["Loader"]
    Systems["Parser\nBooking\nPlugins\nDisplay"]
    
    Input --> Parser
    Parser --> OptionDirectives
    OptionDirectives --> Validator
    Validator -->|"Validated Value"| OptionsMap
    OptionsMap --> Loader
    Loader --> Systems
    
    DefaultValues["DEFAULT_OPTIONS\n(options.py)"] -.->|"Initialize"| OptionsMap
```

**Sources:** [beancount/parser/options.py:1-699](), [beancount/parser/parser.py]()

## Option Categories

### 1. Output Options (Read-Only State)

These options are produced by the parser and loader, not set by users:

```mermaid
graph LR
    subgraph "Output Options"
        Filename["filename\n(str)"]
        Include["include\n(list of files)"]
        InputHash["input_hash\n(cache key)"]
        DContext["dcontext\n(DisplayContext)"]
        Commodities["commodities\n(set)"]
        Plugins["plugin\n(list of tuples)"]
    end
    
    Parser["Parser"] --> Filename
    Parser --> Include
    Loader["Loader"] --> InputHash
    Parser --> DContext
    Parser --> Commodities
    Parser --> Plugins
```

**Sources:** [beancount/parser/options.py:224-300]()

| Option | Type | Description |
|--------|------|-------------|
| `filename` | str | Top-level input file path |
| `include` | list | All included file paths (absolute) |
| `input_hash` | str | Cache key for file contents |
| `dcontext` | DisplayContext | Number formatting context |
| `commodities` | set | All currencies seen in file |
| `plugin` | list | Loaded plugins as (module, config) tuples |

### 2. Account Type Configuration

Beancount allows customization of the five account type root names:

```mermaid
graph TD
    subgraph "Default Account Types"
        Assets["name_assets\n'Assets'"]
        Liabilities["name_liabilities\n'Liabilities'"]
        Equity["name_equity\n'Equity'"]
        Income["name_income\n'Income'"]
        Expenses["name_expenses\n'Expenses'"]
    end
    
    subgraph "Custom Example"
        Actif["name_assets\n'Actif'"]
        Passif["name_liabilities\n'Passif'"]
        Capital["name_equity\n'Capital'"]
        Revenu["name_income\n'Revenu'"]
        Depenses["name_expenses\n'Dépenses'"]
    end
    
    Parser["Parser\n(validates account names)"] --> Assets
    Parser --> Actif
```

**Sources:** [beancount/parser/options.py:304-331]()

These options must be set **before** any account names appear in the file, as the parser validates account names against these root types as it encounters them.

#### Special Equity Account Leaves

Six additional options configure the leaf names of special equity accounts used by reporting:

| Option | Default | Purpose |
|--------|---------|---------|
| `account_previous_balances` | "Opening-Balances" | Opening balances for new periods |
| `account_previous_earnings` | "Earnings:Previous" | Previous period income/expenses |
| `account_previous_conversions` | "Conversions:Previous" | Conversion fixes before opening |
| `account_current_earnings` | "Earnings:Current" | Current period net income |
| `account_current_conversions` | "Conversions:Current" | Conversion fixes during period |
| `account_unrealized_gains` | "Earnings:Unrealized" | Unrealized gains from pricing |

**Sources:** [beancount/parser/options.py:333-423]()

### 3. Tolerance and Precision Options

These options control how Beancount handles numerical precision and balance checking tolerances:

```mermaid
flowchart LR
    subgraph "Tolerance Configuration"
        DisplayPrec["display_precision\n{currency: example}"]
        InferredDef["inferred_tolerance_default\n{currency: tolerance}"]
        TolMult["tolerance_multiplier\n(Decimal, default 0.5)"]
        InferCost["infer_tolerance_from_cost\n(bool, default False)"]
    end
    
    subgraph "Usage"
        BalanceCheck["Balance\nDirective Check"]
        Interpolation["Transaction\nInterpolation"]
        Display["Number\nFormatting"]
    end
    
    DisplayPrec --> Display
    InferredDef --> BalanceCheck
    InferredDef --> Interpolation
    TolMult --> BalanceCheck
    TolMult --> Interpolation
    InferCost --> Interpolation
```

**Sources:** [beancount/parser/options.py:449-578](), [beancount/core/interpolate.py:97-218]()

#### Display Precision

The `display_precision` option fixes the number of fractional digits for a currency:

```
option "display_precision" "USD:0.01"
option "display_precision" "BTC:0.00000001"
```

When set, this overrides the automatic precision inference. The value format is `<currency>:<example>` where the example shows the desired precision.

#### Tolerance Configuration

Tolerances determine how much deviation is allowed when checking if transactions balance and when verifying `balance` directives:

```
option "inferred_tolerance_default" "USD:0.005"
option "inferred_tolerance_default" "*:0.5"
option "tolerance_multiplier" "0.5"
option "infer_tolerance_from_cost" "TRUE"
```

The tolerance calculation in [beancount/core/interpolate.py:97-218]() works as follows:

1. For each currency in a transaction, examine the smallest fractional digit (exponent)
2. Multiply by `tolerance_multiplier` (default 0.5)
3. Use `inferred_tolerance_default` as a fallback for currencies without data
4. If `infer_tolerance_from_cost` is true, include cost/price contributions

**Sources:** [beancount/core/interpolate.py:30-36](), [beancount/core/interpolate.py:97-218](), [beancount/ops/balance.py:20-45]()

### 4. Display and Formatting Options

```mermaid
graph TD
    subgraph "Display Options"
        Title["title\n'Beancount'"]
        OpCurr["operating_currency\n(list)"]
        Commas["render_commas\n(bool)"]
        ConvCurr["conversion_currency\n'NOTHING'"]
    end
    
    subgraph "Effects"
        WebTitle["Web Interface\nTitle"]
        Reports["Reports\nDedicated Columns"]
        NumFormat["Number\nFormatting"]
        Conversions["Zero-Rate\nConversions"]
    end
    
    Title --> WebTitle
    OpCurr --> Reports
    Commas --> NumFormat
    ConvCurr --> Conversions
```

**Sources:** [beancount/parser/options.py:304-613]()

| Option | Default | Description |
|--------|---------|-------------|
| `title` | "Beancount" | Ledger title for reports |
| `operating_currency` | [] | Main currencies (list, repeatable) |
| `render_commas` | False | Render thousands separators |
| `conversion_currency` | "NOTHING" | Currency for zero-rate conversions |

The `render_commas` option affects the `DisplayContext.set_commas()` behavior at [beancount/core/display_context.py:266-268]().

### 5. Plugin Processing Options

```mermaid
flowchart TD
    Mode["plugin_processing_mode\n'default' or 'raw'"]
    Plugins["plugin directives\n(list of tuples)"]
    
    Decision{Mode?}
    
    DefaultPlugins["Default Plugins\n- documents\n- pad\n- balance"]
    UserPlugins["User Plugins\n(from option directives)"]
    RawMode["User Plugins Only"]
    
    Mode --> Decision
    Decision -->|"default"| DefaultPlugins
    Decision -->|"raw"| RawMode
    
    DefaultPlugins --> UserPlugins
    UserPlugins --> Execute["Plugin Execution"]
    RawMode --> Execute
    
    Plugins --> UserPlugins
```

**Sources:** [beancount/parser/options.py:614-631](), [TODO:18-23]()

The `plugin_processing_mode` option controls which plugins are automatically loaded:

- **`"default"`** (current): Automatically loads core plugins (documents, pad, balance) before user plugins
- **`"raw"`**: Only loads plugins explicitly specified by user via `option "plugin"` directives

From [TODO:18-23](), there is a plan to make "pedantic" the default mode in V3, which would include all core validation plugins by default.

The `plugin` option specifies plugins to load:

```
option "plugin" "beancount.plugins.check_commodity"
option "plugin" "my.custom.plugin:config-string"
```

The format is `module_name` or `module_name:config_string`. The validation function at [beancount/parser/options.py:39-57]() parses this into a tuple `(plugin_name, plugin_config)`.

### 6. Document and Path Options

```mermaid
graph LR
    subgraph "Document Options"
        Docs["documents\n(list of directories)"]
        Insert["insert_pythonpath\n(bool)"]
        LongStr["long_string_maxlines\n(int, default 64)"]
    end
    
    subgraph "Processing"
        DocPlugin["documents plugin"]
        PathMod["sys.path modification"]
        Parser["Parser warning"]
    end
    
    Docs --> DocPlugin
    Insert --> PathMod
    LongStr --> Parser
```

**Sources:** [beancount/parser/options.py:579-639]()

| Option | Default | Description |
|--------|---------|-------------|
| `documents` | [] | Directories to search for document files |
| `insert_pythonpath` | (implicit) | Prepend input file directory to sys.path |
| `long_string_maxlines` | 64 | Warning threshold for multi-line strings |

The `documents` option is used by the documents plugin at [beancount/ops/documents.py:35-67]() to automatically create `Document` directives from files matching the pattern `YYYY-MM-DD.*` in the specified directories.

### 7. Booking Method Configuration

```mermaid
flowchart TD
    GlobalOpt["booking_method\n(option directive)"]
    OpenBooking["booking field\n(Open directive)"]
    
    Default["Default Method\ndata.Booking.STRICT"]
    
    Methods["Booking Methods\n- STRICT\n- FIFO\n- LIFO\n- HIFO\n- NONE"]
    
    BookingLogic["booking_full.book()"]
    
    GlobalOpt --> Default
    OpenBooking --> Methods
    Default --> Methods
    Methods --> BookingLogic
```

**Sources:** [beancount/parser/options.py:640-662](), [beancount/parser/booking.py:26-54]()

The `booking_method` option sets the global default for how ambiguous lot reductions are resolved:

```
option "booking_method" "STRICT"
option "booking_method" "FIFO"
```

Valid values are enum members from `data.Booking`:

- **STRICT**: Error if reduction is ambiguous
- **FIFO**: First-in, first-out
- **LIFO**: Last-in, first-out  
- **HIFO**: Highest-in, first-out
- **NONE**: Allow any reduction (can create mixed inventories)

Individual accounts can override this with the `booking` field on `Open` directives. The booking process at [beancount/parser/booking.py:40-44]() builds a map of account-specific booking methods.

### 8. Rounding Account Configuration

```mermaid
graph TD
    RoundOpt["account_rounding\n(None by default)"]
    
    Decision{Set?}
    
    NoRound["No automatic\nrounding postings"]
    AutoRound["Automatic rounding\npostings inserted"]
    
    Residual["Residual\nCalculation"]
    Insert["get_residual_postings()"]
    
    RoundOpt --> Decision
    Decision -->|"None"| NoRound
    Decision -->|"Account Name"| AutoRound
    
    AutoRound --> Residual
    Residual --> Insert
```

**Sources:** [beancount/parser/options.py:424-438](), [beancount/core/interpolate.py:231-246]()

The `account_rounding` option enables automatic insertion of postings to absorb residuals from rounding errors:

```
option "account_rounding" "Equity:Rounding"
```

When set, the `get_residual_postings()` function at [beancount/core/interpolate.py:231-246]() creates postings with metadata `AUTOMATIC_RESIDUAL = True` to balance out any remaining amounts after tolerance checks.

## Options Processing Lifecycle

```mermaid
sequenceDiagram
    participant File as Input File
    participant Parser as Parser
    participant Options as Options Module
    participant Loader as Loader
    participant Systems as Systems
    
    File->>Parser: Read directives
    Parser->>Options: Parse option directive
    Options->>Options: Validate with converter()
    Options->>Parser: Return validated value
    Parser->>Parser: Build options_map
    Parser->>Loader: Return entries + options_map
    Loader->>Loader: Process includes
    Loader->>Loader: Run plugins
    Loader->>Systems: Distribute options_map
    
    Note over Systems: Parser, Booking,<br/>Interpolation, Display,<br/>Reports, etc.
```

**Sources:** [beancount/parser/parser.py](), [beancount/loader.py]()

### Default Options

All options start with default values defined in `OPTIONS_DEFAULTS` at the bottom of [beancount/parser/options.py]():

```python
OPTIONS_DEFAULTS = {
    option.name: option.default_value
    for group in (OUTPUT_OPTION_GROUPS + PUBLIC_OPTION_GROUPS)
    for option in group.options
}
```

### Option Precedence

1. **Default values** from `OPTIONS_DEFAULTS`
2. **Option directives** in input files (processed in order)
3. **Include files** can set options (processed recursively)
4. **Account-specific overrides** (e.g., `booking` field on Open directives)

### Deprecated and Aliased Options

The system supports option deprecation and aliasing via the `deprecated` and `alias` fields:

```python
Opt("inferred_tolerance_multiplier", 
    D("0.5"), "0.5", converter=D,
    deprecated="Renamed to 'tolerance_multiplier'.",
    alias="tolerance_multiplier")
```

**Sources:** [beancount/parser/options.py:544-560]()

## Options Usage Across Systems

### In the Parser

The parser uses options immediately during parsing:

| Option | Usage |
|--------|-------|
| `name_assets`, `name_liabilities`, etc. | Validate account names at parse time |
| `long_string_maxlines` | Warn about excessively long strings |
| `render_commas` | Initialize DisplayContext |

### In the Loader

The loader uses options for caching and plugin processing:

| Option | Usage |
|--------|-------|
| `input_hash` | Cache key generation |
| `plugin_processing_mode` | Determine plugin execution order |
| `plugin` | Load and execute plugins |

### In Booking and Interpolation

[beancount/parser/booking.py:40-44]() and [beancount/core/interpolate.py:97-218]():

| Option | Usage |
|--------|-------|
| `booking_method` | Default lot matching strategy |
| `inferred_tolerance_default` | Fallback tolerance values |
| `tolerance_multiplier` | Scale inferred tolerances |
| `infer_tolerance_from_cost` | Include cost in tolerance calculation |
| `account_rounding` | Auto-insert rounding postings |

### In Display and Reporting

[beancount/core/display_context.py]():

| Option | Usage |
|--------|-------|
| `dcontext` | Number formatting context |
| `display_precision` | Fixed precision per currency |
| `render_commas` | Thousands separator flag |
| `operating_currency` | Dedicated report columns |

## Implementation Details

### Options Map Structure

The `options_map` is a regular Python dictionary with string keys:

```python
options_map: Dict[str, Any] = {
    'filename': '/path/to/file.beancount',
    'title': 'My Ledger',
    'booking_method': Booking.STRICT,
    'tolerance_multiplier': Decimal('0.5'),
    'render_commas': False,
    'plugin': [
        ('beancount.plugins.auto', None),
        ('my.plugin', 'config-string')
    ],
    # ... etc
}
```

### Tolerance Calculation Example

From [beancount/core/interpolate.py:97-218](), tolerance calculation:

```python
# Transaction with posting: 100.00 USD
# - Smallest digit is 0.01
# - tolerance_multiplier = 0.5
# - Inferred tolerance = 0.01 * 0.5 = 0.005 USD

# With infer_tolerance_from_cost=True and cost:
# Posting: 10 HOOL {50.123 USD}
# - Unit tolerance: 1 * 0.5 = 0.5 HOOL
# - Cost tolerance: 0.001 * 50.123 * 0.5 = 0.0250615 USD
# - Added to currency tolerance
```

### Display Precision Handling

The `display_precision` option creates `_FixedPrecisionContext` instances at [beancount/core/display_context.py:227-250]() instead of the default `_CurrencyContext` that learns precision from numbers.

**Sources:** [beancount/core/display_context.py:295-296](), [beancount/core/display_context_test.py:59-124]()

## Testing and Validation

Test files demonstrate option behavior:

- [beancount/parser/options_test.py](): Tests for option validation and custom account names
- [beancount/core/display_context_test.py:59-124](): Tests for `set_fixed_precision()`
- [beancount/core/interpolate_test.py:287-380](): Tests for tolerance inference

Example test showing tolerance validation:

```python
@parser.parse_doc()
def test_tolerances__dubious_precision(self, entries, errors, options_map):
    """
    2014-02-25 *
      Assets:Account1       5.0000 USD
      Assets:Account2       5.000 USD
      Assets:Account3       5.00 USD
      Assets:Account4      -5.0 USD
    """
    tolerances = interpolate.infer_tolerances(
        entries[-1].postings, options_map)
    # Most common precision is 1 digit (three postings)
    # Multiplier is 0.5, so tolerance = 0.1 * 0.5 = 0.05
    self.assertEqual({"USD": D("0.05")}, tolerances)
```

**Sources:** [beancount/core/interpolate_test.py:299-316]()

## Common Configuration Patterns

### Minimal Configuration

```
option "title" "Personal Ledger"
option "operating_currency" "USD"
```

### Multi-Currency with Fixed Precision

```
option "operating_currency" "USD"
option "operating_currency" "EUR"
option "display_precision" "USD:0.01"
option "display_precision" "EUR:0.01"
option "display_precision" "BTC:0.00000001"
option "inferred_tolerance_default" "USD:0.01"
option "inferred_tolerance_default" "EUR:0.01"
```

### Custom Account Names (Non-English)

```
option "name_assets" "Actif"
option "name_liabilities" "Passif"
option "name_equity" "Capital"
option "name_income" "Revenu"
option "name_expenses" "Dépenses"

; Must come AFTER setting account type names
2024-01-01 open Actif:Banque:Checking
```

### Strict Booking with Rounding

```
option "booking_method" "STRICT"
option "account_rounding" "Equity:Rounding"
option "inferred_tolerance_default" "*:0.005"
```

### Raw Plugin Mode

```
option "plugin_processing_mode" "raw"
option "plugin" "beancount.ops.documents"
option "plugin" "beancount.ops.pad"  
option "plugin" "beancount.ops.balance"
option "plugin" "my.custom.plugin:config"
```

## Future Evolution

From [TODO:18-23](), plans for V3 include:

1. Make `plugin_processing_mode` default to "PEDANTIC" which includes all core validation plugins
2. Convert more core features (documents, balance, pad) into optional plugins
3. Potentially add presets beyond "default" and "raw" (e.g., "PEDANTIC", "AUTO")

**Sources:** [TODO:18-23](), [CHANGES:10-42]()

---


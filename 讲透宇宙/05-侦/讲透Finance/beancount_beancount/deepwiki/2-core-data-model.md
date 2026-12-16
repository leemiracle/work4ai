<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 2 Core Data Model · fetched 2026-11-12 -->

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the fundamental data structures that represent financial information in Beancount. These immutable types form the foundation upon which all other processing—parsing, booking, validation, and reporting—is built.

For information about account naming conventions and commodity declarations, see [Accounts and Commodities](#2.1). For details on inventory operations and lot matching, see [Inventory and Position Management](#2.2). For the various directive types and their specific usage, see [Directives and Transactions](#2.4).

---

## Data Model Hierarchy

The core data model follows a strict layered architecture, where each layer builds upon the previous one. All types are implemented as immutable `NamedTuple` instances to ensure data integrity throughout the processing pipeline.

**Foundation Layer: Precise Numbers**

```mermaid
graph TB
    Decimal["Decimal<br/>(from decimal module)"]
    Number["beancount.core.number<br/>D(), ZERO, MISSING"]
    
    Decimal --> Number
    
    style Decimal fill:#f9f9f9
    style Number fill:#f9f9f9
```

The foundation uses Python's `Decimal` type for all numeric values. The [`beancount/core/number.py`](beancount/core/number.py:1-93) module provides the `D()` function for creating Decimal instances and constants like `ZERO`, `ONE`, and the special `MISSING` marker for incomplete data.

**Sources:** [beancount/core/number.py:1-93]()

**Typed Amount Layer**

```mermaid
graph TB
    Number["Decimal + Constants<br/>(number.py)"]
    Amount["Amount<br/>(number: Decimal, currency: str)"]
    
    Number --> Amount
    
    style Number fill:#f9f9f9
    style Amount fill:#e8f4f8
```

An `Amount` pairs a `Decimal` number with a currency string, defined in [`beancount/core/amount.py:40-152`](beancount/core/amount.py:40-152). This is the fundamental typed quantity in the system.

**Sources:** [beancount/core/amount.py:40-152]()

**Position and Cost Layer**

```mermaid
graph TB
    Amount["Amount"]
    Cost["Cost<br/>(number, currency, date, label)"]
    CostSpec["CostSpec<br/>(number_per, number_total, currency,<br/>date, label, merge)"]
    Position["Position<br/>(units: Amount, cost: Cost | None)"]
    
    Amount --> Position
    Cost --> Position
    CostSpec --> Position
    
    style Amount fill:#e8f4f8
    style Cost fill:#fff4e6
    style CostSpec fill:#fff4e6
    style Position fill:#e6f3ff
```

A `Position` represents units held at an optional cost basis. The `Cost` type stores complete lot information, while `CostSpec` is used during parsing for incomplete specifications that will be resolved during booking.

**Sources:** [beancount/core/position.py:28-68](), [beancount/core/position.py:159-295]()

**Inventory Layer**

```mermaid
graph TB
    Position["Position"]
    Inventory["Inventory<br/>dict[(currency, cost), Position]"]
    
    Position --> Inventory
    
    style Position fill:#e6f3ff
    style Inventory fill:#f0e6ff
```

An `Inventory` is a specialized dictionary that aggregates positions, keyed by `(currency, cost)` tuples. It provides operations for adding positions, checking balances, and performing conversions.

**Sources:** [beancount/core/inventory.py:81-555]()

---

## Type Definitions and Key Classes

### Number and Amount

The number system uses `Decimal` exclusively to avoid floating-point errors in financial calculations.

| Type | Purpose | Defined In | Key Operations |
|------|---------|------------|----------------|
| `Decimal` | Arbitrary precision decimal | Python stdlib | All arithmetic |
| `ZERO`, `ONE`, `HALF` | Constants | [number.py:22-25](beancount/core/number.py:22-25) | Comparisons |
| `MISSING` | Incomplete data marker | [number.py:31-32](beancount/core/number.py:31-32) | Parser output |
| `D()` | Constructor function | [number.py:41-71](beancount/core/number.py:41-71) | Strips commas, handles None |

**Amount Structure:**

```python
# From beancount/core/amount.py:40
class Amount(NamedTuple):
    number: Optional[Decimal]
    currency: str
```

Key characteristics:
- Immutable `NamedTuple` instance
- `number` can be `None` or `MISSING` for incomplete postings
- `currency` is a string matching `[A-Z][A-Z0-9'._-]*[A-Z0-9]?`
- Implements comparison, hashing, and negation operators

**Sources:** [beancount/core/number.py:1-93](), [beancount/core/amount.py:1-234]()

### Position, Cost, and CostSpec

**Position** combines units with optional cost basis:

```mermaid
graph LR
    Position["Position"]
    Units["units: Amount"]
    CostInfo["cost: Cost | CostSpec | None"]
    
    Position --> Units
    Position --> CostInfo
    
    style Position fill:#e6f3ff
    style Units fill:#e8f4f8
    style CostInfo fill:#fff4e6
```

**Cost** represents a fully-specified lot:

```python
# From beancount/core/position.py:28
class Cost(NamedTuple):
    number: Decimal        # Per-unit cost
    currency: str          # Cost currency
    date: datetime.date    # Lot acquisition date
    label: Optional[str]   # User-defined label
```

**CostSpec** represents a potentially incomplete cost specification from the parser:

```python
# From beancount/core/position.py:45
class CostSpec(NamedTuple):
    number_per: Optional[Decimal]      # Per-unit cost
    number_total: Optional[Decimal]    # Total cost
    currency: Optional[str]            # Cost currency
    date: Optional[datetime.date]      # Lot date
    label: Optional[str]               # Lot label
    merge: Optional[bool]              # Average cost flag
```

The distinction between `Cost` and `CostSpec` is crucial:
- **Cost**: Always complete, used after booking resolution
- **CostSpec**: May have `None` fields, resolved during booking in [`beancount/parser/booking_full.py`](beancount/parser/booking_full.py:1-130)

**Sources:** [beancount/core/position.py:28-68](), [beancount/core/position.py:159-400]()

### Inventory

The `Inventory` class is a specialized dictionary for tracking positions:

```python
# From beancount/core/inventory.py:81
class Inventory(dict[tuple[str, Optional[Cost]], Position]):
    """An Inventory is a set of positions, indexed for efficiency."""
```

**Key Structure:**

```mermaid
graph TB
    Inv["Inventory"]
    Key1["Key: ('USD', None)"]
    Key2["Key: ('HOOL', Cost(...))"]
    Pos1["Position(Amount(100, 'USD'), None)"]
    Pos2["Position(Amount(10, 'HOOL'), Cost(...))"]
    
    Inv --> Key1
    Inv --> Key2
    Key1 --> Pos1
    Key2 --> Pos2
    
    style Inv fill:#f0e6ff
    style Key1 fill:#fff9e6
    style Key2 fill:#fff9e6
    style Pos1 fill:#e6f3ff
    style Pos2 fill:#e6f3ff
```

**Core Operations:**

| Method | Purpose | Defined At |
|--------|---------|------------|
| `add_amount(units, cost)` | Add to inventory with lot matching | [inventory.py:402-457](beancount/core/inventory.py:402-457) |
| `add_position(position)` | Add a Position instance | [inventory.py:459-483](beancount/core/inventory.py:459-483) |
| `reduce(reducer, *args)` | Convert inventory (e.g., to cost) | [inventory.py:336-350](beancount/core/inventory.py:336-350) |
| `get_currency_units(currency)` | Sum all positions in currency | [inventory.py:277-290](beancount/core/inventory.py:277-290) |
| `is_empty()` | Check if inventory has positions | [inventory.py:132-138](beancount/core/inventory.py:132-138) |
| `is_mixed()` | Check for mixed +/- positions | [inventory.py:171-184](beancount/core/inventory.py:171-184) |

**MatchResult Enumeration:**

When adding positions, `add_amount()` returns a `MatchResult` indicating how the operation was applied:

```python
# From beancount/core/inventory.py:66
class MatchResult(enum.Enum):
    CREATED = 1      # New lot created
    REDUCED = 2      # Existing lot reduced
    AUGMENTED = 3    # Existing lot augmented
    IGNORED = 4      # No change (zero amount)
```

**Sources:** [beancount/core/inventory.py:81-555]()

---

## Directives: The Entry Types

All parsed data is represented as **directives**—dated entries that form the ledger. Each directive type is an immutable `NamedTuple` defined in [`beancount/core/data.py`](beancount/core/data.py:1-849).

### Common Attributes

Every directive has these fields prepended:

| Field | Type | Purpose |
|-------|------|---------|
| `meta` | `dict[str, Any]` | Metadata including `filename` and `lineno` |
| `date` | `datetime.date` | The directive's date |

**Metadata Requirements:**

```python
# From beancount/core/data.py:84-90
# Common Attributes (prepended to declared list):
#   meta: A dict of strings to objects... always present: 'filename' and 'lineno'.
#   date: A datetime.date instance; all directives have an associated date.
```

### Directive Type Hierarchy

```mermaid
graph TB
    Directive["Directive<br/>(Union type)"]
    
    Open["Open<br/>(account, currencies, booking)"]
    Close["Close<br/>(account)"]
    Commodity["Commodity<br/>(currency)"]
    Transaction["Transaction<br/>(flag, payee, narration, tags,<br/>links, postings)"]
    
    Balance["Balance<br/>(account, amount, tolerance,<br/>diff_amount)"]
    Pad["Pad<br/>(account, source_account)"]
    
    Price["Price<br/>(currency, amount)"]
    Event["Event<br/>(type, description)"]
    Query["Query<br/>(name, query_string)"]
    Note["Note<br/>(account, comment, tags, links)"]
    Document["Document<br/>(account, filename, tags, links)"]
    Custom["Custom<br/>(type, values)"]
    
    Directive --> Open
    Directive --> Close
    Directive --> Commodity
    Directive --> Transaction
    Directive --> Balance
    Directive --> Pad
    Directive --> Price
    Directive --> Event
    Directive --> Query
    Directive --> Note
    Directive --> Document
    Directive --> Custom
    
    style Directive fill:#e6f3e6
    style Transaction fill:#ffe6e6
```

**All Directive Types:**

| Type | Purpose | Key Fields | Defined At |
|------|---------|------------|------------|
| `Open` | Open an account | `account`, `currencies`, `booking` | [data.py:93-115](beancount/core/data.py:93-115) |
| `Close` | Close an account | `account` | [data.py:118-130](beancount/core/data.py:118-130) |
| `Commodity` | Declare a commodity | `currency` | [data.py:133-152](beancount/core/data.py:133-152) |
| `Pad` | Auto-pad between balances | `account`, `source_account` | [data.py:155-174](beancount/core/data.py:155-174) |
| `Balance` | Assert account balance | `account`, `amount`, `tolerance` | [data.py:177-203](beancount/core/data.py:177-203) |
| `Transaction` | Financial transaction | `postings`, `flag`, `payee`, `narration` | [data.py:239-269](beancount/core/data.py:239-269) |
| `Note` | Attach text to account | `account`, `comment` | [data.py:287-310](beancount/core/data.py:287-310) |
| `Event` | Track variable changes | `type`, `description` | [data.py:313-347](beancount/core/data.py:313-347) |
| `Query` | Stored query | `name`, `query_string` | [data.py:350-369](beancount/core/data.py:350-369) |
| `Price` | Market price declaration | `currency`, `amount` | [data.py:372-394](beancount/core/data.py:372-394) |
| `Document` | Attach file to account | `account`, `filename` | [data.py:397-424](beancount/core/data.py:397-424) |
| `Custom` | User-extensible directive | `type`, `values` | [data.py:427-448](beancount/core/data.py:427-448) |

**Sources:** [beancount/core/data.py:80-499]()

### Transaction and Posting Structure

The `Transaction` directive is the most complex, containing multiple `Posting` legs:

```mermaid
graph TB
    Txn["Transaction"]
    Meta["meta: Meta<br/>(dict with filename, lineno)"]
    Date["date: datetime.date"]
    Flag["flag: str | None"]
    Payee["payee: str | None"]
    Narration["narration: str | None"]
    Tags["tags: frozenset[str]"]
    Links["links: frozenset[str]"]
    Postings["postings: list[Posting]"]
    
    Txn --> Meta
    Txn --> Date
    Txn --> Flag
    Txn --> Payee
    Txn --> Narration
    Txn --> Tags
    Txn --> Links
    Txn --> Postings
    
    P1["Posting"]
    P2["Posting"]
    P3["Posting"]
    
    Postings --> P1
    Postings --> P2
    Postings --> P3
    
    Account["account: str"]
    Units["units: Amount | None"]
    Cost["cost: Cost | CostSpec | None"]
    PriceInfo["price: Amount | None"]
    PFlag["flag: str | None"]
    PMeta["meta: Meta | None"]
    
    P1 --> Account
    P1 --> Units
    P1 --> Cost
    P1 --> PriceInfo
    P1 --> PFlag
    P1 --> PMeta
    
    style Txn fill:#ffe6e6
    style Postings fill:#fff9e6
    style P1 fill:#e6f3ff
    style P2 fill:#e6f3ff
    style P3 fill:#e6f3ff
```

**Posting Structure:**

```python
# From beancount/core/data.py:206
class Posting(NamedTuple):
    account: Account
    units: Optional[Amount]
    cost: Optional[Union[Cost, CostSpec]]
    price: Optional[Amount]
    flag: Optional[Flag]
    meta: Optional[Meta]
```

**Key Points:**

- **units**: The amount being posted. Can be `None` for auto-postings that balance the transaction
- **cost**: For held-at-cost postings (e.g., stock purchases). During parsing, this is a `CostSpec`; after booking, it's a `Cost`
- **price**: For price conversions without cost basis
- **flag**: Optional posting-level flag (e.g., `!` for pending)

**Sources:** [beancount/core/data.py:206-236](), [beancount/core/data.py:239-269]()

### Type Aliases and Protocols

The module defines several type aliases and protocols:

```python
# From beancount/core/data.py:28-32
Account = str
Currency = str
Flag = str
Meta = dict[str, Any]

# From beancount/core/data.py:468-481
Directive = Union[Open, Close, Commodity, Pad, Balance, 
                 Transaction, Note, Event, Query, Price, 
                 Document, Custom]

# From beancount/core/data.py:503-505
Entries = list[Directive]
Directives = list[Directive]
Options = dict[str, Any]
```

**BeancountError Protocol:**

```python
# From beancount/core/data.py:35-43
class BeancountError(Protocol):
    @property
    def source(self) -> Meta: ...
    @property
    def message(self) -> str: ...
    @property
    def entry(self) -> Directive | None: ...
```

All error types in Beancount follow this protocol, providing consistent error handling across the system.

**Sources:** [beancount/core/data.py:28-50](), [beancount/core/data.py:468-505]()

---

## Booking Methods and Special Fields

### Booking Enumeration

The `Booking` enum defines how lots are matched when reducing positions:

```python
# From beancount/core/data.py:54-78
class Booking(enum.Enum):
    STRICT = "STRICT"                    # Reject ambiguous matches
    STRICT_WITH_SIZE = "STRICT_WITH_SIZE"  # Disambiguate with size
    NONE = "NONE"                        # Allow mixed inventories
    AVERAGE = "AVERAGE"                  # Merge all matching lots
    FIFO = "FIFO"                        # First-in first-out
    LIFO = "LIFO"                        # Last-in first-out
    HIFO = "HIFO"                        # Highest-in first-out
```

This is specified on `Open` directives and controls how the booking algorithm in [`beancount/parser/booking_full.py`](beancount/parser/booking_full.py:108-246) resolves reductions.

**Sources:** [beancount/core/data.py:54-78]()

### Empty Sets and Constants

```python
# From beancount/core/data.py:46-49
EMPTY_SET: frozenset[str] = frozenset()
```

Used for `tags` and `links` fields to ensure they're never `None`, simplifying processing code.

**Sources:** [beancount/core/data.py:46-49]()

---

## Data Transformation Flow

The following diagram shows how data structures flow through the system from parsing to final output:

```mermaid
graph LR
    Input["Text File<br/>.beancount"]
    Parser["C Parser<br/>(lexer.l, grammar.y)"]
    
    RawEntries["Raw Entries<br/>(with CostSpec)"]
    Booking["Booking<br/>(booking_full.py)"]
    BookedEntries["Booked Entries<br/>(with Cost)"]
    
    Interpolation["Interpolation<br/>(interpolate.py)"]
    CompleteEntries["Complete Entries<br/>(all postings filled)"]
    
    Validation["Validation<br/>(balance.py, pad.py)"]
    Plugins["Plugins<br/>(transformations)"]
    FinalEntries["Final Entries"]
    
    Realization["Realization<br/>(realization.py)"]
    RealAccounts["RealAccount Tree<br/>(with balances)"]
    
    Input --> Parser
    Parser --> RawEntries
    RawEntries --> Booking
    Booking --> BookedEntries
    BookedEntries --> Interpolation
    Interpolation --> CompleteEntries
    CompleteEntries --> Validation
    Validation --> Plugins
    Plugins --> FinalEntries
    FinalEntries --> Realization
    Realization --> RealAccounts
    
    style Input fill:#f9f9f9
    style Parser fill:#ff9999
    style RawEntries fill:#ffe6e6
    style BookedEntries fill:#fff4e6
    style CompleteEntries fill:#fffacd
    style FinalEntries fill:#e6ffe6
    style RealAccounts fill:#e6f3ff
```

**Key Transformations:**

1. **Parsing** → Produces directives with `CostSpec` (incomplete cost specifications)
2. **Booking** → Resolves `CostSpec` to `Cost` by matching against inventory
3. **Interpolation** → Fills in missing amounts in postings
4. **Validation** → Checks balances and inserts padding entries
5. **Plugins** → User-defined transformations
6. **Realization** → Converts flat list to hierarchical account tree with computed balances

**Sources:** [beancount/loader.py:563-636](), [beancount/parser/booking_full.py:108-246](), [beancount/core/interpolate.py:1-539]()

---

## Immutability and Modification Patterns

All core data structures are **immutable** `NamedTuple` instances. Modification uses the `_replace()` method:

```python
# Example from beancount/core/data.py:822-826
new_entry = entry._replace(
    postings=[p for p in entry.postings if p.account != account]
)
```

This pattern ensures:
- Thread safety
- Predictable behavior in transformations
- Easy debugging and testing
- No accidental mutations

**Helper Functions:**

| Function | Purpose | Defined At |
|----------|---------|------------|
| `create_simple_posting()` | Create posting with units only | [data.py:526-562](beancount/core/data.py:526-562) |
| `create_simple_posting_with_cost()` | Create posting with cost | [data.py:565-597](beancount/core/data.py:565-597) |
| `new_metadata()` | Create metadata dict | [data.py:508-521](beancount/core/data.py:508-521) |

**Sources:** [beancount/core/data.py:508-597](), [beancount/core/data.py:809-828]()

---

## Sorting and Ordering

Directives are sorted by date, with special ordering for directives on the same day:

```python
# From beancount/core/data.py:695-705
SORT_ORDER = {
    Open: -2,        # Open entries first
    Balance: -1,     # Balance before transactions
    Document: 1,     # Document after transactions
    Close: 2         # Close entries last
}
```

The `entry_sortkey()` function returns `(date, sort_order, lineno)` for stable sorting:

```python
# From beancount/core/data.py:708-719
def entry_sortkey(entry: Directive) -> tuple[datetime.date, int, int]:
    return (entry.date, SORT_ORDER.get(type(entry), 0), entry.meta["lineno"])
```

**Rationale:**
- `Open` must come first to define accounts
- `Balance` assertions apply at the start of the day
- `Close` must come last after all transactions
- `Document` directives typically reference end-of-day statements

**Sources:** [beancount/core/data.py:695-730]()

---

## Summary: Key Data Types Reference

**Foundation Types:**

| Type | Module | Purpose |
|------|--------|---------|
| `Decimal` | `decimal` | Arbitrary precision arithmetic |
| `D()` | `beancount.core.number` | Create Decimal with comma stripping |
| `ZERO`, `ONE`, `MISSING` | `beancount.core.number` | Numeric constants |

**Basic Types:**

| Type | Module | Structure | Purpose |
|------|--------|-----------|---------|
| `Amount` | `beancount.core.amount` | `(number, currency)` | Typed quantity |
| `Cost` | `beancount.core.position` | `(number, currency, date, label)` | Complete lot specification |
| `CostSpec` | `beancount.core.position` | `(number_per, number_total, ...)` | Incomplete lot (from parser) |
| `Position` | `beancount.core.position` | `(units, cost)` | Units with optional cost |
| `Inventory` | `beancount.core.inventory` | `dict[(currency, cost), Position]` | Collection of positions |

**Directive Types:**

All defined in `beancount.core.data` with `(meta, date, ...)` prepended:

- **Account lifecycle**: `Open`, `Close`, `Commodity`
- **Transactions**: `Transaction` (with `Posting` list)
- **Assertions**: `Balance`, `Pad`
- **Metadata**: `Note`, `Document`, `Event`
- **Prices**: `Price`
- **Queries**: `Query`
- **Extensibility**: `Custom`

**Type Aliases:**

```python
Account = str
Currency = str
Flag = str
Meta = dict[str, Any]
Directive = Union[Open, Close, ...]
Entries = list[Directive]
```

**Sources:** [beancount/core/data.py:1-849](), [beancount/core/amount.py:1-234](), [beancount/core/position.py:1-400](), [beancount/core/inventory.py:1-555](), [beancount/core/number.py:1-93]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 6 Realization and Account Trees · fetched 2026-11-12 -->

# Realization and Account Trees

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

Realization is the process of transforming a flat list of directives (parsed and processed entries) into a hierarchical tree of accounts with computed balances. This tree structure makes it easy to navigate accounts, compute aggregated balances, and generate reports.

**What realization does:**
- Converts flat directive lists into a tree of `RealAccount` nodes
- Aggregates postings by account
- Computes running balances for each account
- Provides a hierarchical view of the account structure

**What it does not do:**
- Parse files (see [Parsing and Loading](#3))
- Book transactions or match lots (see [Booking System](#3.2))
- Generate final reports (see [Web Interface and Reporting](#7))

This module is used after all entries have been parsed, booked, validated, and transformed. The realization tree is the primary data structure consumed by reporting tools.

**Sources:** [beancount/core/realization.py:1-17]()

## Core Data Structures

### RealAccount Class

The `RealAccount` class is the fundamental building block of the realization tree. It extends Python's `dict` type to create a tree-like structure where each node represents an account.

```mermaid
classDiagram
    class RealAccount {
        +str account
        +list txn_postings
        +Inventory balance
        +__init__(account_name)
        +__setitem__(key, value)
        +copy()
    }
    class dict {
        <<Python built-in>>
    }
    RealAccount --|> dict
    RealAccount "1" o-- "*" RealAccount : children
    RealAccount o-- Inventory : balance
    RealAccount o-- "0..*" TxnPosting : txn_postings
```

**Key Attributes:**
- `account` (str): Full name of the account (e.g., "Assets:Bank:Checking")
- `txn_postings` (list): Postings associated with this specific account only (not children)
- `balance` (Inventory): Final balance computed from all postings

**Dict Interface:**
- Keys are account name components (e.g., "Bank", "Checking")
- Values are child `RealAccount` instances
- Enforces consistency between keys and child account names

**Sources:** [beancount/core/realization.py:45-127]()

### TxnPosting Pairing

Realization stores `TxnPosting` objects rather than raw `Posting` objects. This pairs each posting with its parent transaction, providing full context.

```python
# From beancount/core/data.py
class TxnPosting(NamedTuple):
    txn: Transaction      # The parent transaction
    posting: Posting      # The posting instance
```

This pairing allows reports to access transaction-level data (date, payee, narration) while iterating over account postings.

**Sources:** [beancount/core/data.py:272-285](), [beancount/core/realization.py:42]()

## The Realization Process

The `realize()` function transforms a flat list of directives into a hierarchical tree.

```mermaid
graph TB
    Entries["List of Directives<br/>(Transactions, Balance, Open, etc.)"]
    Filter["Filter relevant directives"]
    CreateTree["Create RealAccount tree<br/>realize()"]
    ProcessEntry["Process each entry"]
    AddPosting["Add TxnPosting to<br/>account.txn_postings"]
    UpdateBalance["Update account.balance<br/>with posting"]
    Tree["RealAccount Tree<br/>(hierarchical structure)"]
    
    Entries --> Filter
    Filter --> CreateTree
    CreateTree --> ProcessEntry
    ProcessEntry --> AddPosting
    ProcessEntry --> UpdateBalance
    AddPosting --> Tree
    UpdateBalance --> Tree
    
    style CreateTree fill:#f9f9f9
    style Tree fill:#f9f9f9
```

### Algorithm Overview

**Sources:** [beancount/core/realization.py:211-306]()

**Step 1: Initialize root account**
```python
# Creates empty root RealAccount
real_root = RealAccount("")
```

**Step 2: Process each entry**
- Transaction entries: Add each posting to its account's `txn_postings` list
- Balance/Note/Document entries: Add to the account they reference
- Other entries: Generally ignored in realization

**Step 3: Compute balances**
If `compute_balance=True`, aggregate postings to compute the final balance for each account. The balance is stored in the `balance` attribute as an `Inventory` object.

**Step 4: Add missing accounts**
If `min_accounts` is provided (typically from Open directives), ensure all explicitly opened accounts exist in the tree, even if they have no postings.

### Example Transformation

```mermaid
graph LR
    subgraph "Flat Entry List"
        E1["2024-01-01 Open Assets:Bank"]
        E2["2024-01-02 Open Assets:Bank:Checking"]
        E3["2024-01-03 Transaction<br/>Assets:Bank:Checking: +100 USD<br/>Income:Salary: -100 USD"]
    end
    
    subgraph "RealAccount Tree"
        Root["RealAccount('')"]
        Assets["RealAccount('Assets')"]
        Bank["RealAccount('Assets:Bank')"]
        Checking["RealAccount('Assets:Bank:Checking')<br/>txn_postings: [+100 USD]<br/>balance: 100 USD"]
        Income["RealAccount('Income')"]
        Salary["RealAccount('Income:Salary')<br/>txn_postings: [-100 USD]<br/>balance: -100 USD"]
        
        Root --> Assets
        Root --> Income
        Assets --> Bank
        Bank --> Checking
        Income --> Salary
    end
    
    E1 --> Root
    E2 --> Root
    E3 --> Root
```

**Sources:** [beancount/core/realization.py:211-306]()

## Tree Navigation Functions

The realization module provides several helper functions for navigating and querying the account tree.

### Navigation Function Reference

| Function | Purpose | Returns |
|----------|---------|---------|
| `get(real_account, account_name, default)` | Fetch child account by full name | RealAccount or default |
| `get_or_create(real_account, account_name)` | Get or create child account | RealAccount |
| `contains(real_account, account_name)` | Check if child exists | bool |
| `iter_children(real_account, leaf_only)` | Iterate all descendants | Iterator[RealAccount] |

**Sources:** [beancount/core/realization.py:146-208]()

### get() - Retrieve Child Account

```python
# Fetch a child account by full name
checking = realization.get(real_root, "Assets:Bank:Checking")
```

This function splits the account name by colons and traverses the tree. Returns `default` (typically `None`) if the account doesn't exist.

**Sources:** [beancount/core/realization.py:146-168]()

### get_or_create() - Ensure Account Exists

```python
# Get or create account (creates missing intermediate accounts)
checking = realization.get_or_create(real_root, "Assets:Bank:Checking")
```

Similar to `get()` but creates missing nodes. Useful when building the tree or ensuring accounts exist before adding postings.

**Sources:** [beancount/core/realization.py:171-194]()

### iter_children() - Traverse Tree

```python
# Iterate all accounts depth-first
for real_account in realization.iter_children(real_root):
    print(real_account.account, real_account.balance)

# Iterate only leaf accounts (no children)
for real_account in realization.iter_children(real_root, leaf_only=True):
    print(real_account.account)
```

Provides depth-first traversal. The `leaf_only` parameter filters for accounts with no children.

**Sources:** [beancount/core/realization.py:129-143]()

## Balance Computation and Aggregation

### Per-Account Balances

Each `RealAccount` stores its balance as an `Inventory` object, which is a collection of positions (amount + optional cost).

```mermaid
graph TD
    RA["RealAccount<br/>'Assets:Bank:Checking'"]
    Inv["Inventory (balance)"]
    P1["Position: 1000.00 USD"]
    P2["Position: 50 EUR"]
    
    RA --> Inv
    Inv --> P1
    Inv --> P2
    
    style RA fill:#f9f9f9
    style Inv fill:#f9f9f9
```

**Sources:** [beancount/core/realization.py:45-68](), [beancount/core/inventory.py:1-35]()

### compute_postings_balance()

Computes the balance for a specific list of postings:

```python
def compute_postings_balance(postings, *, date_start=None, date_end=None):
    """Compute balance from a list of Posting/TxnPosting instances.
    
    Args:
        postings: List of Posting or TxnPosting instances
        date_start: Optional start date filter
        date_end: Optional end date filter (exclusive)
    
    Returns:
        Inventory: The computed balance
    """
```

This function:
1. Filters postings by date range (if provided)
2. Sums all posting units into an Inventory
3. Returns the final balance

**Sources:** [beancount/core/realization.py:494-544]()

### compute_balance()

Recursively computes balances for an entire tree:

```python
def compute_balance(real_account, *, leaf_only=False):
    """Recursively compute balances for real_account and children.
    
    Args:
        real_account: Root RealAccount to start from
        leaf_only: If True, only compute for leaf accounts
    
    Returns:
        Inventory: The computed balance for this account
    """
```

The balance includes:
- All postings in the account itself (`txn_postings`)
- All postings in child accounts (recursive)

**Sources:** [beancount/core/realization.py:547-575]()

### find_balances()

Creates a mapping from account names to their balances:

```python
def find_balances(real_root, date=None):
    """Build a dict of account -> Inventory balances.
    
    Args:
        real_root: Root RealAccount
        date: Optional cutoff date
    
    Returns:
        dict[str, Inventory]: Account name to balance mapping
    """
```

This is useful for quickly looking up an account's balance without traversing the tree.

**Sources:** [beancount/core/realization.py:578-609]()

## Filtering and Unrealized Gains

### filter_real_account()

Creates a filtered copy of the tree based on a predicate:

```python
def filter_real_account(real_account, predicate):
    """Filter tree, keeping only accounts matching predicate.
    
    Args:
        real_account: Root RealAccount to filter
        predicate: Function that takes RealAccount, returns bool
    
    Returns:
        RealAccount: Filtered tree (shallow copy)
    """
```

Common use cases:
- Show only accounts with non-zero balances
- Filter to specific account types (Assets, Liabilities, etc.)
- Select accounts matching a pattern

**Sources:** [beancount/core/realization.py:677-702]()

### compute_unrealized_gains()

Computes unrealized gains for positions held at cost:

```mermaid
graph LR
    Position["Position<br/>10 HOOL {100 USD}<br/>Cost basis: 1000 USD"]
    PriceMap["Price Map<br/>HOOL: 120 USD"]
    Compute["compute_unrealized_gains()"]
    Result["Market value: 1200 USD<br/>Book value: 1000 USD<br/>Gain: 200 USD"]
    
    Position --> Compute
    PriceMap --> Compute
    Compute --> Result
```

**Sources:** [beancount/core/realization.py:705-817]()

```python
def compute_unrealized_gains(real_root, price_map, date=None):
    """Compute unrealized gains for all holdings at cost.
    
    Args:
        real_root: Root RealAccount
        price_map: Mapping of (currency, cost_currency) -> list[Price]
        date: Date to compute gains at
    
    Returns:
        RealAccount: New tree with gains postings added
    """
```

Process:
1. Traverse all accounts
2. Find positions held at cost (stocks, commodities)
3. Look up current market price
4. Calculate difference between market value and book value
5. Generate synthetic transactions for unrealized gains

## Integration with Other Systems

### Usage in Balance and Pad Operations

The `balance` and `pad` plugins use realization to compute account balances:

```mermaid
graph TD
    Entries["List of Entries"]
    Realize["realize(entries)<br/>Build RealAccount tree"]
    BalCheck["Balance Plugin<br/>Check balance assertions"]
    PadOp["Pad Plugin<br/>Insert padding transactions"]
    GetBal["get() or find_balances()<br/>Fetch account balance"]
    Compare["Compare to expected balance"]
    
    Entries --> Realize
    Realize --> BalCheck
    Realize --> PadOp
    BalCheck --> GetBal
    PadOp --> GetBal
    GetBal --> Compare
    
    style Realize fill:#f9f9f9
    style GetBal fill:#f9f9f9
```

**Balance checking:** [beancount/ops/balance.py:1-147]()
- Builds realization tree up to balance directive date
- Fetches balance for the specified account
- Compares to expected amount (with tolerance)

**Padding:** [beancount/ops/pad.py:1-189]()
- Builds realization tree between Pad and next Balance directive
- Computes difference needed to reach target balance
- Inserts synthetic transaction to fill the gap

**Sources:** [beancount/ops/balance.py:60-147](), [beancount/ops/pad.py:29-189]()

### Usage in Reporting

Report generation tools use the realization tree extensively:

```python
# Typical reporting workflow
entries, errors, options_map = loader.load_file(filename)
real_root = realization.realize(entries)

# Iterate accounts for balance sheet
for real_account in realization.iter_children(real_root):
    if real_account.balance:
        print(f"{real_account.account}: {real_account.balance}")
```

Benefits of the tree structure:
- **Hierarchical aggregation**: Parent accounts automatically include child balances
- **Efficient filtering**: Navigate to specific account subtrees
- **Balance computation**: Pre-computed balances avoid repeated calculations
- **Transaction context**: TxnPosting provides access to full transaction details

**Sources:** [beancount/core/realization.py:1-17](), [beancount/loader.py:563-636]()

## Common Patterns and Examples

### Building a Realization Tree

```python
from beancount import loader
from beancount.core import realization

# Load and realize entries
entries, errors, options_map = loader.load_file("ledger.beancount")
real_root = realization.realize(entries)

# Access specific account
checking = realization.get(real_root, "Assets:Bank:Checking")
if checking:
    print(f"Balance: {checking.balance}")
    print(f"Posting count: {len(checking.txn_postings)}")
```

**Sources:** [beancount/core/realization.py:211-306]()

### Filtering to Date Range

```python
# Realize only entries up to a date
from datetime import date
import itertools

end_date = date(2024, 12, 31)
filtered_entries = [e for e in entries if e.date <= end_date]
real_root = realization.realize(filtered_entries)
```

**Sources:** [beancount/core/realization.py:211-306]()

### Iterating All Accounts

```python
# Print all accounts with their balances
for real_acc in realization.iter_children(real_root):
    if not real_acc.balance.is_empty():
        print(f"{real_acc.account:60} {real_acc.balance}")
```

**Sources:** [beancount/core/realization.py:129-143]()

### Aggregating by Account Type

```python
from beancount.core import account_types

# Sum all asset balances
assets_total = Inventory()
for real_acc in realization.iter_children(real_root):
    if real_acc.account.startswith("Assets:"):
        assets_total.add_inventory(real_acc.balance)

print(f"Total assets: {assets_total}")
```

**Sources:** [beancount/core/realization.py:129-143](), [beancount/core/inventory.py:484-501]()

### Computing Unrealized Gains

```python
from beancount.core import prices

# Build price map
price_map = prices.build_price_map(entries)

# Compute gains at specific date
gains_root = realization.compute_unrealized_gains(
    real_root, 
    price_map, 
    date=date(2024, 12, 31)
)

# The gains_root tree now includes synthetic gain postings
```

**Sources:** [beancount/core/realization.py:705-817](), [beancount/core/prices.py:1-8]()

## Implementation Notes

### Memory Efficiency

The RealAccount tree shares `Posting` and `Inventory` objects with the original entry list rather than copying them. This makes realization memory-efficient even for large ledgers.

**Sources:** [beancount/core/realization.py:45-68]()

### Immutability Considerations

While `RealAccount` objects are mutable (they're dict subclasses), the entries and postings they reference should be treated as immutable. Modifying postings after realization can lead to inconsistent state.

**Sources:** [beancount/core/realization.py:45-127]()

### Performance Characteristics

- **Tree construction**: O(n) where n is the number of postings
- **get()**: O(d) where d is the account depth (number of colon-separated components)
- **iter_children()**: O(m) where m is the number of accounts in the subtree
- **compute_balance()**: O(m) where m is the number of accounts in the subtree

**Sources:** [beancount/core/realization.py:146-575]()

## Key Functions Reference

| Function | File | Description |
|----------|------|-------------|
| `realize()` | realization.py:211-306 | Main entry point: converts entries to tree |
| `RealAccount.__init__()` | realization.py:57-67 | Creates a new account node |
| `get()` | realization.py:146-168 | Retrieves child account by name |
| `get_or_create()` | realization.py:171-194 | Gets or creates child account |
| `iter_children()` | realization.py:129-143 | Iterates all descendants |
| `compute_postings_balance()` | realization.py:494-544 | Computes balance from postings |
| `compute_balance()` | realization.py:547-575 | Recursively computes tree balances |
| `find_balances()` | realization.py:578-609 | Creates account->balance mapping |
| `filter_real_account()` | realization.py:677-702 | Filters tree by predicate |
| `compute_unrealized_gains()` | realization.py:705-817 | Computes gains on cost positions |

**Sources:** [beancount/core/realization.py:1-817]()

---


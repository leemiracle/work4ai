<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 5 Prices and Valuation · fetched 2026-11-12 -->

# Prices and Valuation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document explains how Beancount maintains historical prices and uses them to value holdings at market rates. The price system allows you to:

- Declare explicit prices between currency pairs using `Price` directives
- Build a database of historical prices from transactions and explicit declarations
- Look up prices at specific dates or find the latest available price
- Convert amounts and positions from one currency to another
- Compute market values of holdings for reporting purposes

For information about how prices interact with the booking process (matching lots to reduce positions), see the booking documentation (page 3.2). For details on the `Inventory` and `Position` classes that represent holdings, see pages 2.2 and 2.4.

---

## Price Directives

The `Price` directive declares the exchange rate between two currencies at a specific date.

### Data Structure

The `Price` directive is defined as a NamedTuple in [beancount/core/data.py:372-394]():

| Field | Type | Description |
|-------|------|-------------|
| `meta` | `Meta` | Dictionary with `filename` and `lineno` metadata |
| `date` | `datetime.date` | Date when this price is effective |
| `currency` | `Currency` (str) | The base currency being priced (e.g., "HOOL") |
| `amount` | `Amount` | The price: number of units and quote currency (e.g., "120.00 USD") |

### Sources of Price Entries

Price entries enter the system through two mechanisms:

1. **Explicit declarations** in the input file:
   ```
   2024-01-15 price HOOL 125.00 USD
   ```

2. **Implicit creation** from transaction postings with price annotations:
   ```
   2024-01-15 * "Buy stock"
     Assets:Investments  10 HOOL @ 125.00 USD
     Assets:Cash
   ```
   This transaction automatically creates an implicit Price entry.

**Diagram: Price Entry Sources**

```mermaid
graph TB
    InputFile["Input File<br/>(*.beancount)"]
    Parser["parser.parse_string()<br/>parser.parse_file()"]
    Transactions["Transaction entries<br/>with @ price annotations"]
    ExplicitPrices["Explicit Price directives"]
    Entries["entries list"]
    
    InputFile --> Parser
    Parser --> Transactions
    Parser --> ExplicitPrices
    Transactions --> Entries
    ExplicitPrices --> Entries
    
    Entries --> PriceMap["build_price_map()"]
    PriceMap --> Database["PriceMap database"]
```

Sources: [beancount/core/data.py:372-394](), [beancount/core/prices.py:60-81]()

---

## Price Database Structure

### The PriceMap Class

The `PriceMap` is a specialized dictionary that stores historical prices, defined in [beancount/core/prices.py:46-58]():

```python
class PriceMap(dict):
    """A price map dictionary with forward_pairs attribute."""
    __slots__ = ("forward_pairs",)
```

**Key characteristics:**

- **Keys**: Tuples of `(base_currency, quote_currency)` pairs
- **Values**: Sorted lists of `(date, Decimal)` tuples representing price history
- **Bidirectionality**: Contains both forward pairs (e.g., USD/EUR) and their automatically computed inverses (EUR/USD)
- **forward_pairs**: Attribute listing which currency pairs are the original forward pairs vs computed inverses

### Building the PriceMap

The `build_price_map()` function in [beancount/core/prices.py:60-143]() constructs the price database:

**Diagram: PriceMap Construction Flow**

```mermaid
graph TD
    Entries["List of Entries<br/>(all directive types)"]
    Filter["Filter Price and<br/>Transaction entries"]
    
    BuildMap["build_price_map()"]
    
    ExtractPrices["Extract explicit<br/>Price directives"]
    ExtractTxnPrices["Extract implicit prices<br/>from Transaction postings"]
    
    GroupByPair["Group by<br/>(base, quote) pair"]
    SortByDate["Sort by date,<br/>keep latest per day"]
    
    ComputeInverse["Compute inverse pairs<br/>1/price for (quote, base)"]
    
    Reconcile["Reconcile forward/inverse:<br/>keep pair with more data points"]
    
    PriceMap["PriceMap<br/>{(base,quote): [(date,price)]}"]
    
    Entries --> BuildMap
    BuildMap --> Filter
    Filter --> ExtractPrices
    Filter --> ExtractTxnPrices
    ExtractPrices --> GroupByPair
    ExtractTxnPrices --> GroupByPair
    GroupByPair --> SortByDate
    SortByDate --> ComputeInverse
    ComputeInverse --> Reconcile
    Reconcile --> PriceMap
```

**Key behaviors** from [beancount/core/prices.py:60-143]():

1. If multiple prices exist for the same currency pair on the same date, only the latest is kept
2. Inverse pairs are automatically computed: if you have USD/CAD prices, CAD/USD is automatically available
3. When both forward and inverse pairs exist in the input, the one with fewer data points is converted to match the other
4. Zero prices are allowed but logged as warnings ([beancount/core/prices.py:106-111]())

Sources: [beancount/core/prices.py:46-143](), [CHANGES:907-909]()

---

## Price Lookup Operations

The `prices` module provides several functions to query the price database:

### Core Lookup Functions

| Function | Description | Returns |
|----------|-------------|---------|
| `get_latest_price(price_map, base_quote)` | Most recent price for a currency pair | `(date, Decimal)` or `None` |
| `get_price(price_map, base_quote, date)` | Price at or before a specific date | `(date, Decimal)` or `None` |
| `get_all_prices(price_map, base_quote)` | Complete price history | List of `(date, Decimal)` tuples |

**Diagram: Price Lookup Process**

```mermaid
graph TB
    Query["Price Query<br/>get_price(price_map, (base, quote), date)"]
    
    CheckMap["Check if<br/>(base, quote)<br/>exists in map"]
    
    NotFound["Return None"]
    Found["Get sorted list<br/>[(date, price), ...]"]
    
    BinarySearch["bisect_key.bisect_right_with_key()<br/>Find rightmost price <= date"]
    
    NoMatch["No price on or before date"]
    Match["Return (price_date, price)"]
    
    Query --> CheckMap
    CheckMap -->|"Not found"| NotFound
    CheckMap -->|"Found"| Found
    Found --> BinarySearch
    BinarySearch -->|"Index 0"| NoMatch
    BinarySearch -->|"Index > 0"| Match
    NoMatch --> NotFound
```

**Implementation details** from [beancount/core/prices.py:166-246]():

- Uses binary search via `bisect_key.bisect_right_with_key()` for efficient date-based lookups
- Returns prices on or before the requested date (not after)
- Supports both forward and inverse lookups automatically
- The `date` parameter can be `None` to get the absolute latest price

**Example usage pattern:**

```python
# Build price map from entries
price_map = prices.build_price_map(entries)

# Get latest price for HOOL in USD
latest = prices.get_latest_price(price_map, ('HOOL', 'USD'))
# Returns: (datetime.date(2024, 1, 15), Decimal('125.00'))

# Get price at specific date
historical = prices.get_price(price_map, ('HOOL', 'USD'), 
                              datetime.date(2024, 1, 10))
# Returns: (datetime.date(2024, 1, 10), Decimal('123.50'))
```

Sources: [beancount/core/prices.py:145-246](), [beancount/utils/bisect_key.py]()

---

## Currency Conversion

### Converting Individual Amounts

The `convert` module (referenced in [beancount/core/inventory.py:50]()) provides conversion functions. The basic conversion formula:

```
target_amount = source_amount * exchange_rate
```

When you have:
- 100 HOOL at 125.00 USD/HOOL
- Result: 12,500 USD

### Price Projection Across Currencies

The `project()` function in [beancount/core/prices.py:388-459]() enables multi-hop currency conversions:

**Diagram: Price Projection Process**

```mermaid
graph LR
    Base["Base Currency<br/>(e.g., HOOL)"]
    Target1["Target Currency 1<br/>(e.g., USD)"]
    Target2["Target Currency 2<br/>(e.g., CAD)"]
    
    DirectPrice["Direct price<br/>HOOL -> USD"]
    ChainPrice["Chain prices<br/>USD -> CAD"]
    
    Result["Projected prices:<br/>HOOL -> USD<br/>HOOL -> CAD"]
    
    Base --> DirectPrice
    DirectPrice --> Target1
    Target1 --> ChainPrice
    ChainPrice --> Target2
    DirectPrice --> Result
    ChainPrice --> Result
```

The `project()` function takes a base currency and projects it to multiple target currencies by chaining available prices. For example, if you have:
- HOOL priced in USD
- USD priced in CAD

You can project HOOL prices into CAD by multiplication: `HOOL_in_CAD = HOOL_in_USD * USD_in_CAD`

**Function signature** from [beancount/core/prices.py:388-396]():

```python
def project(price_map, base, date=None, currencies=None):
    """Project prices from base currency to target currencies.
    
    Args:
      price_map: PriceMap instance
      base: Base currency string
      date: Optional date; if None, uses latest prices
      currencies: Target currencies; if None, projects to all available
    Returns:
      List of (currency, Decimal) price pairs
    """
```

Sources: [beancount/core/prices.py:388-459](), [CHANGES:124-125]()

---

## Market Valuation of Holdings

### Converting Positions to Market Value

Holdings (positions in an inventory) can be valued at market price using the reduction pattern:

**Diagram: Inventory Valuation Flow**

```mermaid
graph TB
    Inventory["Inventory<br/>{(currency, cost): Position}"]
    
    PriceMap["PriceMap<br/>Historical price database"]
    
    GetValue["inventory.reduce(<br/>  convert.get_value,<br/>  price_map,<br/>  date<br/>)"]
    
    IterPositions["Iterate each Position<br/>in inventory"]
    
    Lookup["For each position:<br/>prices.get_price(<br/>  (units.currency, target),<br/>  date<br/>)"]
    
    Convert["Convert:<br/>units × price = value_amount"]
    
    Accumulate["Accumulate to new<br/>Inventory with<br/>converted amounts"]
    
    Result["Valued Inventory<br/>(all in target currency)"]
    
    Inventory --> GetValue
    PriceMap --> GetValue
    GetValue --> IterPositions
    IterPositions --> Lookup
    Lookup --> Convert
    Convert --> Accumulate
    Accumulate --> Result
```

**Implementation in code:**

The `Inventory.reduce()` method in [beancount/core/inventory.py:336-350]() applies a conversion function to each position:

```python
# Example: Value inventory at market prices in USD
price_map = prices.build_price_map(entries)
valued_inventory = inventory.reduce(
    convert.get_value,
    price_map,
    datetime.date(2024, 1, 15)
)
```

The `convert.get_value()` function (referenced from [beancount/core/inventory.py:349]()) performs the actual conversion:

1. Extracts the position's units (e.g., 10 HOOL)
2. Looks up the price in the price map (e.g., 125.00 USD per HOOL)
3. Multiplies: 10 × 125.00 = 1,250.00 USD
4. Returns an `Amount` in the target currency

### Other Conversion Methods

The `inventory.reduce()` method in [beancount/core/inventory.py:336-350]() supports multiple conversion strategies:

| Converter | Purpose | Result |
|-----------|---------|--------|
| `convert.get_cost` | Convert to cost basis | Original acquisition cost |
| `convert.get_units` | Strip costs, keep units only | Aggregate same currency |
| `convert.get_value` | Convert to market value | Current market price |

**Example pattern:**

```python
# Get cost basis (what you paid)
cost_inventory = inventory.reduce(convert.get_cost)

# Get units without costs (aggregate lots)
units_inventory = inventory.reduce(convert.get_units)

# Get market value (current worth)
market_inventory = inventory.reduce(
    convert.get_value, price_map, date
)
```

Sources: [beancount/core/inventory.py:336-350](), [beancount/core/convert.py]()

---

## Computing Unrealized Gains

Unrealized gains represent the difference between the current market value of a holding and its original cost basis.

**Calculation:**
```
Unrealized Gain = Market Value - Cost Basis
```

**Diagram: Unrealized Gains Computation**

```mermaid
graph TB
    Position["Position<br/>10 HOOL {100 USD}<br/>bought at $100/share"]
    
    CostBasis["Cost Basis Calculation<br/>convert.get_cost(position)<br/>= 1,000 USD"]
    
    MarketValue["Market Value Calculation<br/>convert.get_value(position, price_map, date)<br/>Latest price: 125 USD/HOOL<br/>= 1,250 USD"]
    
    Calculate["Unrealized Gain<br/>1,250 USD - 1,000 USD<br/>= 250 USD"]
    
    Position --> CostBasis
    Position --> MarketValue
    CostBasis --> Calculate
    MarketValue --> Calculate
```

**Implementation approach:**

While there's no single function that directly computes unrealized gains, the pattern is:

```python
# For an inventory of positions
for position in inventory:
    # Get the cost basis
    cost_amount = convert.get_cost(position)
    
    # Get the market value
    market_amount = convert.get_value(
        position, price_map, date
    )
    
    # Compute gain
    gain = market_amount.number - cost_amount.number
```

The TODO file mentions at [TODO:227-229]() that unrealized gains are typically computed via a plugin, and suggests providing a `market()` function for valuing holdings.

Sources: [beancount/core/convert.py](), [TODO:227-229](), [beancount/core/inventory.py:336-350]()

---

## Integration with Booking

Prices interact with the booking system in several ways:

### Price vs Cost in Postings

The `Posting` class in [beancount/core/data.py:206-237]() has both `cost` and `price` attributes:

| Attribute | Purpose | When Used |
|-----------|---------|-----------|
| `cost` | Acquisition cost for held-at-cost positions | Buying/selling stocks, currencies |
| `price` | Conversion rate (without cost tracking) | Currency conversions without lots |

**Example transaction showing both:**

```
2024-01-15 * "Buy stock"
  Assets:Investments  10 HOOL {100 USD}  @ 125 USD
  Assets:Cash                            -1,250 USD
```

- `{100 USD}` is the **cost** - creates a lot tracked at $100/share
- `@ 125 USD` is the **price** - market price, creates Price entry
- The price creates an implicit Price directive: `2024-01-15 price HOOL 125.00 USD`

### Price Creation from Transactions

When the parser encounters a posting with a price annotation (`@ price`), it:

1. Parses the posting normally
2. Generates an implicit Price directive
3. Adds metadata marking it as implicit: `{'lineno': -1, 'filename': '<generated>'}`

This happens during the booking process in [beancount/parser/booking_full.py]().

### Price Usage During Booking

The full booking algorithm in [beancount/parser/booking_full.py:108-246]() uses prices indirectly:

1. **Interpolation** may use prices to infer missing amounts
2. **Cost resolution** may reference recent prices to disambiguate lot matching
3. **Balance checking** uses prices to verify multi-currency balances

Sources: [beancount/core/data.py:206-237](), [beancount/parser/booking_full.py:108-246]()

---

## Common Operations and Code Examples

### Building and Querying the Price Database

```python
from beancount import loader
from beancount.core import prices
import datetime

# Load entries
entries, errors, options = loader.load_file('ledger.beancount')

# Build price database
price_map = prices.build_price_map(entries)

# Get latest price
latest = prices.get_latest_price(price_map, ('HOOL', 'USD'))
if latest:
    date, rate = latest
    print(f"Latest HOOL price: {rate} USD on {date}")

# Get price at specific date
historical = prices.get_price(
    price_map, 
    ('HOOL', 'USD'), 
    datetime.date(2024, 1, 1)
)

# Get all prices for a pair
all_prices = prices.get_all_prices(price_map, ('HOOL', 'USD'))
for date, rate in all_prices:
    print(f"{date}: {rate} USD")
```

### Valuing an Inventory at Market Prices

```python
from beancount.core import convert
from beancount.core import inventory
from beancount.core import prices
import datetime

# Build inventory (from transactions or other source)
inv = inventory.Inventory()
# ... populate inventory ...

# Build price map
price_map = prices.build_price_map(entries)

# Convert to market value in USD
target_date = datetime.date.today()
market_value_inv = inv.reduce(
    convert.get_value,
    price_map,
    target_date
)

# Get total value (sum all positions)
total = sum(
    pos.units.number 
    for pos in market_value_inv 
    if pos.units.currency == 'USD'
)
```

### Projecting Prices Across Multiple Currencies

```python
from beancount.core import prices
import datetime

# Build price map
price_map = prices.build_price_map(entries)

# Project HOOL to multiple currencies
target_date = datetime.date(2024, 1, 15)
projections = prices.project(
    price_map,
    'HOOL',
    target_date,
    ['USD', 'CAD', 'EUR']
)

# projections is a list of (currency, rate) tuples
for currency, rate in projections:
    print(f"HOOL is worth {rate} {currency}")
```

### Extracting Recent Price Entries

```python
from beancount.core import prices

# Get most recent price entry for each currency pair
latest_entries = prices.get_last_price_entries(
    entries,
    datetime.date.today()
)

# Print them
for entry in latest_entries:
    print(f"{entry.date}: {entry.currency} = "
          f"{entry.amount.number} {entry.amount.currency}")
```

Sources: [beancount/core/prices.py:1-459](), [beancount/core/inventory.py:336-350](), [beancount/core/convert.py]()

---

## Error Handling and Edge Cases

### Zero Prices

Building a price map with zero prices is explicitly allowed but generates warnings ([beancount/core/prices.py:106-111]()). This was fixed in [CHANGES:907-909]() to prevent failures.

### Missing Prices

When a price is not found for a requested date or currency pair:
- `get_price()` returns `None`
- `get_latest_price()` returns `None`
- Conversion functions should handle `None` gracefully

### Inverse Price Reconciliation

When both forward (A/B) and inverse (B/A) pairs exist:
- The pair with fewer data points is converted to match the other
- This happens automatically in `build_price_map()` [beancount/core/prices.py:116-143]()
- Ensures consistency and avoids conflicting rates

### Multiple Prices on Same Date

If multiple Price directives exist for the same currency pair on the same date:
- Only the **latest** one is kept (by file order/line number)
- Earlier prices are silently discarded during map building

Sources: [beancount/core/prices.py:60-143](), [CHANGES:907-909]()

---


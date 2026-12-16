<!-- source: DeepWiki mcp.deepwiki.com · repo ledger/ledger · page 5 Python Integration · fetched 2026-11-12 -->

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/demo.py](python/demo.py)
- [src/main.cc](src/main.cc)
- [src/py_account.cc](src/py_account.cc)
- [src/py_amount.cc](src/py_amount.cc)
- [src/py_balance.cc](src/py_balance.cc)
- [src/py_commodity.cc](src/py_commodity.cc)
- [src/py_item.cc](src/py_item.cc)
- [src/py_journal.cc](src/py_journal.cc)
- [src/py_post.cc](src/py_post.cc)
- [src/py_times.cc](src/py_times.cc)
- [src/py_utils.cc](src/py_utils.cc)
- [src/py_value.cc](src/py_value.cc)
- [src/py_xact.cc](src/py_xact.cc)
- [src/pyinterp.cc](src/pyinterp.cc)
- [src/pyinterp.h](src/pyinterp.h)
- [src/pyutils.h](src/pyutils.h)
- [src/system.hh.in](src/system.hh.in)
- [src/utils.cc](src/utils.cc)
- [src/utils.h](src/utils.h)
- [test/python/ValueTest.py](test/python/ValueTest.py)

</details>



This document explains how to use Ledger's Python bindings to access and manipulate Ledger data programmatically. The Python integration allows you to create custom reports, automate tasks, and extend Ledger's functionality using Python scripting.

## Architecture Overview

Ledger's Python integration is built using Boost.Python, which creates a bridge between C++ and Python. The integration allows Python code to access Ledger's core functionality, including journals, accounts, transactions, and commodities.

```mermaid
flowchart TD
    subgraph "Python Environment"
        PyCode["Python Script"]
        LedgerMod["ledger Module"]
    end
    
    subgraph "Ledger Core"
        PyInterp["python_interpreter_t"]
        Session["session_t"]
        Journal["journal_t"]
        Commodities["commodity_pool_t"]
        Accounts["account_t"]
    end
    
    PyCode --> LedgerMod
    LedgerMod --> PyInterp
    PyInterp --> Session
    Session --> Journal
    Journal --> Accounts
    Journal --> Commodities
```

The Python integration is implemented through a set of wrapper classes that expose Ledger's core objects to Python. The main entry point is the `python_interpreter_t` class, which extends Ledger's `session_t` class.

Sources: [src/pyinterp.h:52-155](), [src/pyinterp.cc:42-88]()

## Enabling Python Support

Python support in Ledger is enabled at build time. If Boost.Python is available during compilation, Ledger will build with Python support. You can check if your Ledger build has Python support by looking for the `python` command in the available commands.

The Python integration is conditionally compiled using the `HAVE_BOOST_PYTHON` macro in the codebase.

Sources: [src/main.cc:51-55](), [src/system.hh.in:63-64](), [src/system.hh.in:195-201]()

## Exported Classes

Ledger exports the following classes to Python:

```mermaid
classDiagram
    class Journal {
        +master: Account
        +find_account()
        +query()
    }
    
    class Account {
        +name: string
        +fullname()
        +amount()
        +total()
    }
    
    class Transaction {
        +payee: string
        +code: string
        +posts: list~Posting~
    }
    
    class Posting {
        +account: Account
        +amount: Amount
        +cost: optional~Amount~
    }
    
    class Amount {
        +commodity: Commodity
        +precision: int
        +quantity_string()
    }
    
    class Commodity {
        +symbol: string
        +add_price()
        +find_price()
    }
    
    class Value {
        +type(): ValueType
        +to_amount()
        +to_balance()
    }
    
    Journal --> Account: has
    Transaction --> Posting: has
    Posting --> Account: references
    Posting --> Amount: has
    Amount --> Commodity: references
```

Each of these classes exposes methods and properties that correspond to their C++ counterparts, allowing Python code to interact with Ledger's data model.

Sources: [src/pyinterp.cc:64-83](), [src/py_journal.cc:234-336](), [src/py_account.cc:126-249]()

## Basic Usage

To use Ledger from Python, you first need to import the `ledger` module:

```python
import ledger
```

Here's an example of basic usage:

```python
# Create a commodity
usd = ledger.commodities.find_or_create('$')

# Create an amount
amount = ledger.Amount('$100.00')

# Create a transaction
journal = ledger.Journal()
account = journal.find_account('Assets:Cash', True)

# Query the journal
results = journal.query('from 2023/01/01 to 2023/12/31')
```

Sources: [python/demo.py:10-431]()

## Key Components

### Python Interpreter

The `python_interpreter_t` class serves as the main bridge between Python and Ledger. It extends `session_t` and provides methods for evaluating Python code and managing Python modules.

Key methods include:
- `initialize()`: Initializes the Python interpreter
- `eval()`: Evaluates Python code
- `import_option()`: Imports a Python module

Sources: [src/pyinterp.h:78-152](), [src/pyinterp.cc:142-334]()

### Value Conversions

Ledger includes a comprehensive set of conversion functions to translate between C++ and Python types. These conversions handle:

- Numeric types (boolean, integer)
- String types
- Date and time types
- Custom Ledger types (Amount, Balance, Commodity)

Sources: [src/pyutils.h:47-152](), [src/py_utils.cc:43-210]()

### Python Command

Ledger includes a `python` command that allows you to execute Python code from the command line. This command is implemented in the `python_command` method of `python_interpreter_t`.

```
ledger python script.py
```

Sources: [src/pyinterp.cc:336-379]()

## Accessing Ledger Data

### Working with Journals

The `Journal` class provides access to Ledger's transaction database. Key methods include:

- `find_account(name, auto_create=False)`: Finds or creates an account
- `query(query_string)`: Executes a query against the journal
- `xacts()`: Returns all transactions in the journal

Sources: [src/py_journal.cc:127-223](), [src/py_journal.cc:234-336]()

### Working with Accounts

The `Account` class represents an account in Ledger. Key methods include:

- `fullname()`: Returns the full account name
- `amount()`: Returns the account's amount
- `total()`: Returns the account's total amount (including subaccounts)

Sources: [src/py_account.cc:48-102](), [src/py_account.cc:126-249]()

### Working with Amounts and Values

The `Amount` and `Value` classes represent monetary values in Ledger. `Amount` represents a specific quantity of a commodity, while `Value` can represent various types including amounts, balances, and commodities.

Key methods for `Amount`:
- `commodity`: The amount's commodity
- `precision`: The amount's display precision
- `to_string()`: Converts the amount to a string

Key methods for `Value`:
- `type()`: Returns the value's type
- `to_amount()`, `to_balance()`: Converts to other types
- `simplified()`: Simplifies the value

Sources: [src/py_amount.cc:47-97](), [src/py_amount.cc:108-310](), [src/py_value.cc:47-122](), [src/py_value.cc:127-417]()

## Examples

### Creating a Custom Report

Here's an example of creating a custom report using Python:

```python
import ledger

# Open a journal file
journal = ledger.Journal()
session = ledger.Session()
session.read_journal("/path/to/journal.ledger")

# Query for transactions
posts = journal.query("expenses")

# Generate a custom report
total = ledger.Amount("0")
for post in posts:
    total += post.amount

print(f"Total expenses: {total}")
```

### Adding Custom Commodity Prices

```python
import ledger
from datetime import datetime

# Get the commodity pool
commodities = ledger.commodities

# Find or create commodities
usd = commodities.find_or_create("$")
eur = commodities.find_or_create("€")

# Add a price
commodities.exchange(eur, ledger.Amount("$1.10"), datetime.now())

# Use the price
amount_eur = ledger.Amount("€100")
amount_usd = amount_eur.value(usd)
print(f"{amount_eur} = {amount_usd}")
```

## Internal Implementation

The Python integration uses several key mechanisms internally:

### Boost.Python Exports

Each Ledger class is exported to Python using Boost.Python's `class_` template. For example, the `Amount` class is exported like this:

```cpp
class_< amount_t > ("Amount")
  .def(init<long>())
  .def(init<std::string>())
  .add_property("commodity", ...)
  .def("to_string", &amount_t::to_string)
  // ...
```

Sources: [src/py_amount.cc:108-288]()

### Type Conversions

Ledger implements custom type conversions for handling various types. For example, it includes conversions between Python's date/time types and Ledger's internal representations.

Sources: [src/py_times.cc:46-225](), [src/pyutils.h:58-199]()

### Python Functor

The `python_interpreter_t::functor_t` class allows C++ code to call Python functions. It handles parameter conversion and error handling.

Sources: [src/pyinterp.h:121-142](), [src/pyinterp.cc:524-587]()

## Conclusion

Ledger's Python integration provides a powerful way to extend and customize Ledger using Python. By exposing Ledger's core objects to Python, it allows for the creation of custom reports, automation of tasks, and extension of Ledger's functionality.

Sources: [src/pyinterp.cc:66-89](), [src/main.cc:51-54]()

---


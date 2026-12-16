<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 7 Account & Portfolio System · fetched 2026-11-12 -->

# Account & Portfolio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py](rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py)
- [rqalpha/portfolio/__init__.py](rqalpha/portfolio/__init__.py)
- [rqalpha/portfolio/account.py](rqalpha/portfolio/account.py)
- [rqalpha/portfolio/position.py](rqalpha/portfolio/position.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)

</details>



This page describes the account and portfolio system in RQAlpha, which manages positions, cash, and the overall financial state of trading strategies. For position-specific details, see [Position Management](#5.1).

## Overview

The Account & Portfolio System is the financial core of RQAlpha, tracking all financial aspects of a strategy including cash management, position tracking, profit and loss calculation, and transaction costs. It provides a hierarchical structure where a strategy's Portfolio contains multiple Accounts (e.g., stock account, futures account), each of which contains Positions in various instruments.

```mermaid
graph TD
    subgraph "Account & Portfolio System"
        Portfolio["Portfolio"]
        StockAccount["StockAccount"]
        FutureAccount["FutureAccount"]
        StockPositions["Stock Positions"]
        FuturePositions["Future Positions"]
        
        Portfolio -->|contains| StockAccount
        Portfolio -->|contains| FutureAccount
        StockAccount -->|holds| StockPositions
        FutureAccount -->|holds| FuturePositions
    end
    
    Strategy -->|uses| Portfolio
    
    subgraph "Order Execution System"
        Broker
        Orders
    end
    
    Portfolio <-->|interacts with| Broker
    Orders -->|affect| StockPositions
    Orders -->|affect| FuturePositions
```

Sources: [rqalpha/portfolio/__init__.py:43-158](). [rqalpha/portfolio/account.py:46-536]()

## Class Hierarchy and Relationships

The Account & Portfolio System consists of several main classes that work together to track financial state:

```mermaid
classDiagram
    class Portfolio {
        +Dict accounts
        +float total_value
        +float market_value
        +float cash
        +float unit_net_value
        +Dict positions
        +get_position()
        +get_account()
        +deposit_withdraw()
        +finance_repay()
    }
    
    class Account {
        +str type
        +Dict positions
        +float frozen_cash
        +float cash
        +float margin
        +float total_value
        +float daily_pnl
        +apply_trade()
        +settlement()
        +get_position()
    }
    
    class Position {
        +str order_book_id
        +POSITION_DIRECTION direction
        +int quantity
        +float avg_price
        +float market_value
        +float pnl
        +float transaction_cost
        +apply_trade()
        +settlement()
    }
    
    class StockPosition {
        +float dividend_receivable
        +int closable
        +handle_dividend()
        +handle_split()
    }
    
    class FuturePosition {
        +int today_quantity
        +int old_quantity
        +float margin_rate
        +float margin
        +post_settlement()
    }
    
    class PositionProxy {
        +get long position
        +get short position
    }
    
    Portfolio "1" *-- "many" Account
    Account "1" *-- "many" Position
    Position <|-- StockPosition
    Position <|-- FuturePosition
    Position <-- PositionProxy
```

Sources: [rqalpha/portfolio/__init__.py:43-158](). [rqalpha/portfolio/account.py:46-536](). [rqalpha/portfolio/position.py:56-147](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:40-185](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:217-262]()

## Portfolio

The Portfolio class represents the collection of all accounts in a strategy. It manages the overall financial state and provides access to individual accounts and positions.

### Key Properties

| Property | Description | Type |
|----------|-------------|------|
| accounts | Collection of accounts by account type | Dict[str, Account] |
| stock_account | Convenience property for accessing stock account | Account |
| future_account | Convenience property for accessing future account | Account |
| total_value | Total portfolio value (across all accounts) | float |
| cash | Total available cash (across all accounts) | float |
| market_value | Total market value of positions (across all accounts) | float |
| frozen_cash | Total frozen cash for pending orders (across all accounts) | float |
| positions | Collection of all positions (across all accounts) | MixedPositions |
| daily_pnl | Daily profit and loss | float |
| unit_net_value | Portfolio unit net value (for performance tracking) | float |
| daily_returns | Daily return percentage | float |
| total_returns | Total cumulative return percentage | float |
| annualized_returns | Annualized return percentage | float |

### Key Methods

| Method | Description |
|--------|-------------|
| get_position(order_book_id, direction) | Get a position by order book ID and direction |
| get_account(order_book_id) | Get the account for a specific instrument |
| deposit_withdraw(account_type, amount) | Deposit or withdraw cash from an account |
| finance_repay(amount, account_type) | Finance or repay cash (with liability impact) |

Sources: [rqalpha/portfolio/__init__.py:43-293]()

## Account

The Account class represents a specific type of trading account (e.g., stock, futures) and manages positions, cash, and financial calculations for that account type.

### Account Types

RQAlpha supports different account types, with the main ones being:

- Stock Account: For trading stocks, ETFs, and other equity instruments
- Future Account: For trading futures contracts

### Account Properties

| Property | Description | Type |
|----------|-------------|------|
| type | Account type (STOCK, FUTURE) | str |
| positions | Positions held by this account | PositionProxyDict |
| frozen_cash | Cash frozen for pending orders | float |
| cash | Available cash | float |
| market_value | Total market value of positions | float |
| margin | Total margin requirement (for futures) | float |
| total_value | Total account value (cash + position value - liabilities) | float |
| cash_liabilities | Current cash liabilities | float |
| daily_pnl | Daily profit and loss | float |
| position_pnl | Profit and loss from holding positions overnight | float |
| trading_pnl | Profit and loss from intraday trading | float |

### Key Methods

| Method | Description |
|--------|-------------|
| apply_trade(trade) | Apply a trade to the account, updating positions and cash |
| get_position(order_book_id, direction) | Get a position by order book ID and direction |
| settlement(trading_date) | Perform end-of-day settlement |
| before_trading(trading_date) | Prepare account for start of trading day |
| deposit_withdraw(amount, receiving_days) | Deposit or withdraw cash |
| finance_repay(amount) | Finance or repay cash (with liability impact) |

Sources: [rqalpha/portfolio/account.py:46-536]()

## Position Management

Positions are managed through a class hierarchy that handles different types of instruments. The base Position class provides common functionality, while specialized classes like StockPosition and FuturePosition handle instrument-specific behavior.

### Position Types

1. **StockPosition**: For stock and equity instruments
   - Handles dividends, splits, and other corporate actions
   - Tracks sellable quantities (T+1 trading restrictions)

2. **FuturePosition**: For futures contracts
   - Tracks today and yesterday positions separately
   - Handles margin calculations
   - Supports close_today operations

3. **PositionProxy**: Provides a unified interface to access long and short positions for an instrument

Sources: [rqalpha/portfolio/position.py:56-147](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:40-185](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:217-262]()

## Trade Processing Flow

The following diagram illustrates how trades are processed within the Account & Portfolio System:

```mermaid
sequenceDiagram
    participant Order as Order System
    participant Account as Account
    participant Position as Position
    participant Portfolio as Portfolio
    
    Order->>Account: apply_trade(trade)
    Account->>Position: apply_trade(trade)
    Position-->>Account: Return cash change
    Note over Position: Update quantity, avg_price, etc.
    Account-->>Portfolio: Update account values
    
    Note over Account,Position: At end of trading day
    
    Account->>Position: settlement(trading_date)
    Position-->>Account: Return settlement adjustments
    Note over Position: Handle corporate actions, settlement prices
    Account-->>Portfolio: Update portfolio performance metrics
```

Sources: [rqalpha/portfolio/account.py:386-406](). [rqalpha/portfolio/position.py:223-245]()

## Financial Operations

### Cash Management

The Account & Portfolio System supports various cash operations:

| Operation | Description | Method |
|-----------|-------------|--------|
| Deposit | Add cash to an account | deposit_withdraw(positive_amount) |
| Withdraw | Remove cash from an account | deposit_withdraw(negative_amount) |
| Finance | Borrow cash, increasing liabilities | finance_repay(positive_amount) |
| Repay | Repay borrowed cash, reducing liabilities | finance_repay(negative_amount) |

### Corporate Actions

Stock positions handle various corporate actions:

1. **Dividends**: Cash dividends are received after the ex-dividend date
   - Can optionally be reinvested automatically
   
2. **Stock Splits**: Position quantity and average price are adjusted accordingly

3. **Share Transformations**: When a stock is delisted and exchanged for another instrument

Sources: [rqalpha/portfolio/account.py:503-535](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:159-179](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:205-214]()

## Settlement Process

The settlement process occurs at the end of each trading day:

```mermaid
flowchart TD
    A["Settlement starts"] --> B["Update positions for corporate actions"]
    B --> C["Calculate position PnL"]
    C --> D["Update account values"]
    D --> E["Handle management fees"]
    E --> F["Check for forced liquidation"]
    F --> G["Post-settlement procedures"]
    G --> H["Settlement completed"]
    
    subgraph "Position Settlement"
        B
        C
    end
    
    subgraph "Account Settlement"
        D
        E
        F
    end
    
    subgraph "Post Settlement"
        G
    end
```

During settlement:

1. Positions are updated for corporate actions
2. PnL is calculated
3. Cash is updated
4. Account and portfolio values are recalculated
5. Management fees are applied
6. Forced liquidation occurs if total value <= 0

Sources: [rqalpha/portfolio/account.py:334-368](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:118-153]()

## Performance Tracking

The Portfolio class maintains several metrics for performance tracking:

| Metric | Description |
|--------|-------------|
| unit_net_value | Current portfolio value per unit |
| static_unit_net_value | Portfolio value per unit at previous day close |
| daily_returns | Daily return percentage |
| total_returns | Total cumulative return percentage |
| annualized_returns | Annualized return percentage |

These metrics are updated during the settlement process and provide a basis for strategy performance evaluation.

Sources: [rqalpha/portfolio/__init__.py:153-197]()

---


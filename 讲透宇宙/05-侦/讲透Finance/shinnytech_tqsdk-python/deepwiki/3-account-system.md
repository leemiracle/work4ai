<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 3 Account System · fetched 2026-11-12 -->

# Account System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/index.rst](doc/reference/index.rst)
- [doc/usage/mddatas.rst](doc/usage/mddatas.rst)
- [tqsdk/__init__.py](tqsdk/__init__.py)
- [tqsdk/auth.py](tqsdk/auth.py)
- [tqsdk/data_extension.py](tqsdk/data_extension.py)
- [tqsdk/diff.py](tqsdk/diff.py)
- [tqsdk/multiaccount.py](tqsdk/multiaccount.py)
- [tqsdk/objs.py](tqsdk/objs.py)
- [tqsdk/tradeable/__init__.py](tqsdk/tradeable/__init__.py)
- [tqsdk/tradeable/otg/__init__.py](tqsdk/tradeable/otg/__init__.py)
- [tqsdk/web/index.html](tqsdk/web/index.html)
- [tqsdk/web/service-worker.js](tqsdk/web/service-worker.js)

</details>



The Account System in TqSdk provides authentication, account management, and multi-account trading capabilities. This system handles user authentication via `TqAuth`, manages different types of trading accounts (simulation, real, and direct broker connections), and enables simultaneous operation of multiple accounts through `TqMultiAccount`.

For information about the Core API that uses these accounts, see [Core API](#2). For trading strategies that operate across accounts, see [Trading Strategies](#4).

## Authentication

The authentication system in TqSdk is built around the `TqAuth` class, which manages user credentials and JWT token authentication with the Shinny authentication server. It handles login, token refreshing, and queries for account expiration dates.

```mermaid
graph TB
    subgraph "UserSpace [Natural Language]"
        UserCredentials["User Credentials<br/>'username + password'"]
    end

    subgraph "CodeEntitySpace [tqsdk/auth.py]"
        TqAuth["class TqAuth"]
        Login["TqAuth.login()"]
        RequestToken["TqAuth._request_token()"]
        GetExpire["TqAuth.expire_datetime"]
    end

    subgraph "ExternalSpace"
        AuthServer["auth.shinnytech.com<br/>Authentication Server"]
        JWTToken["JWT Token<br/>Session Management"]
    end
    
    UserCredentials --> TqAuth
    TqAuth --> Login
    Login --> RequestToken
    RequestToken --> AuthServer
    AuthServer --> JWTToken
    JWTToken --> TqAuth
    TqAuth --> GetExpire
```

For details, see [Authentication](#3.1).

Sources: [tqsdk/auth.py:18-53](), [tqsdk/auth.py:105-130](), [tqsdk/__init__.py:8]()

## Account Type Hierarchy

TqSdk supports multiple account types organized into two main categories: simulation accounts and real trading accounts (OTG - Over The Gateway). Each account type inherits from either `BaseSim` or `BaseOtg` base classes.

```mermaid
graph TB
    subgraph "Account Types"
        BaseSim["class BaseSim<br/>Simulation Base Class"]
        BaseOtg["class BaseOtg<br/>Real Account Base Class"]
    end
    
    subgraph "Simulation Accounts"
        TqSim["class TqSim<br/>Internal Simulation"]
        TqSimStock["class TqSimStock<br/>Stock Simulation"]
    end
    
    subgraph "Kuaqi Accounts"
        TqKq["class TqKq<br/>Kuaqi Futures Simulation"]
        TqKqStock["class TqKqStock<br/>Kuaqi Stock Simulation"]
    end
    
    subgraph "Real Trading Accounts"
        TqAccount["class TqAccount<br/>Generic Real Account"]
        TqZq["class TqZq<br/>Zhengquan Account"]
    end
    
    subgraph "Direct Broker Connections"
        TqCtp["class TqCtp<br/>CTP Direct Connection"]
        TqRohon["class TqRohon<br/>Rohon Asset Management"]
        TqJees["class TqJees<br/>Jees Securities"]
        TqYida["class TqYida<br/>Yida Securities"]
    end
    
    subgraph "Multi-Strategy System"
        TqTradingUnit["class TqTradingUnit<br/>Trading Unit Manager"]
    end
    
    BaseSim --> TqSim
    BaseSim --> TqSimStock
    BaseOtg --> TqKq
    BaseOtg --> TqKqStock
    BaseOtg --> TqAccount
    BaseOtg --> TqZq
    BaseOtg --> TqCtp
    BaseOtg --> TqRohon
    BaseOtg --> TqJees
    BaseOtg --> TqYida
    BaseOtg --> TqTradingUnit
```

For details, see [Account Types](#3.2).

Sources: [tqsdk/tradeable/__init__.py:7-10](), [tqsdk/tradeable/otg/__init__.py:6-13](), [tqsdk/__init__.py:7]()

## Simulation Accounts

Simulation accounts provide risk-free trading environments. TqSdk offers internal simulation (matching against market data locally) and Kuaqi simulation (matching on Shinny servers).

| Account Type | Purpose | Market Support | Base Class |
|-------------|---------|----------------|------------|
| `TqSim` | Internal simulation | Futures | `BaseSim` |
| `TqSimStock` | Internal stock simulation | Stocks | `BaseSim` |
| `TqKq` | Kuaqi futures simulation | Futures | `BaseOtg` |
| `TqKqStock` | Kuaqi stock simulation | Stocks | `BaseOtg` |

Internal simulation accounts use `BaseSim`, while `TqKq` variants are treated as external gateways via `BaseOtg`.

Sources: [tqsdk/tradeable/sim/__init__.py:9-10](), [tqsdk/tradeable/otg/tqkq.py:8](), [tqsdk/multiaccount.py:81]()

## Real Trading Accounts

Real trading accounts connect to actual brokers. TqSdk supports generic accounts and direct protocol connections for lower latency or specific broker requirements.

### Generic and Direct Connections
- `TqAccount`: The standard interface for most futures broker connections.
- `TqCtp`, `TqRohon`, `TqJees`, `TqYida`: Direct connections to specific trading backends/brokers.

For details, see [Direct Broker Connections](#3.4).

Sources: [tqsdk/tradeable/otg/__init__.py:6-13](), [tqsdk/auth.py:150-167]()

## Multi-Account Management

The `TqMultiAccount` class enables simultaneous operation of multiple trading accounts within a single `TqApi` instance. It handles routing orders to specific accounts and aggregating position/account data.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Strategy["'Trading Strategy'"]
        MultiAcc["'Multi-Account Manager'"]
    end

    subgraph "Code Entity Space [tqsdk/multiaccount.py]"
        TqMultiAccount["class TqMultiAccount"]
        AccountList["_account_list"]
        CheckValid["_check_valid()"]
        SetupConn["_setup_connection()"]
        MapConnId["_map_conn_id"]
    end

    subgraph "Code Entity Space [tqsdk/api.py]"
        TqApi["class TqApi"]
        InsertOrder["TqApi.insert_order(..., account=acc)"]
    end
    
    Strategy --> TqApi
    TqApi --> InsertOrder
    InsertOrder --> TqMultiAccount
    TqMultiAccount --> CheckValid
    CheckValid --> AccountList
    TqMultiAccount --> SetupConn
    SetupConn --> MapConnId
```

### Key Features
1. **Account Routing**: Functions like `insert_order` and `get_position` use an `account` parameter to route requests [tqsdk/multiaccount.py:28-30]().
2. **Connection Chaining**: The `_setup_connection` method chains multiple account communication channels (`TqChan`) to the API [tqsdk/multiaccount.py:128-145]().
3. **Validation**: `_check_valid` ensures the provided account instance exists within the managed list [tqsdk/multiaccount.py:91-102]().

For details, see [Multi-Account Trading](#3.3).

Sources: [tqsdk/multiaccount.py:18-80](), [tqsdk/multiaccount.py:128-145]()

## Trading Unit System

The `TqTradingUnit` class provides a specialized account management system that allows running independent trading strategies (units) within a single physical account. It acts as a virtual account layer that handles internal position accounting and order attribution.

Sources: [tqsdk/tradeable/otg/tqtradingunit.py:13](), [tqsdk/__init__.py:7]()

## Data Extensions for Accounts

The `DataExtension` class enriches raw account data with calculated fields to simplify strategy logic. It processes the data diffs received from gateways and adds fields such as `is_dead`, `is_online`, and `trade_price` to order objects [tqsdk/data_extension.py:11-40]().

| Field | Description |
|-------|-------------|
| `is_dead` | True if the order status is `FINISHED` [tqsdk/data_extension.py:151]() |
| `is_online` | True if the order has an exchange ID and is `ALIVE` [tqsdk/data_extension.py:152]() |
| `trade_price` | The average filled price calculated from individual trades [tqsdk/data_extension.py:162-165]() |

Sources: [tqsdk/data_extension.py:11-40](), [tqsdk/data_extension.py:143-166]()

---


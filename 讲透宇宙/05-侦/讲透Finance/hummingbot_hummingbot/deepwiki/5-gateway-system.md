<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 5 Gateway System · fetched 2026-11-12 -->

# Gateway System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/__init__.py](hummingbot/client/command/__init__.py)
- [hummingbot/client/command/balance_command.py](hummingbot/client/command/balance_command.py)
- [hummingbot/client/command/command_utils.py](hummingbot/client/command/command_utils.py)
- [hummingbot/client/command/config_command.py](hummingbot/client/command/config_command.py)
- [hummingbot/client/command/connect_command.py](hummingbot/client/command/connect_command.py)
- [hummingbot/client/command/create_command.py](hummingbot/client/command/create_command.py)
- [hummingbot/client/command/exit_command.py](hummingbot/client/command/exit_command.py)
- [hummingbot/client/command/gateway_api_manager.py](hummingbot/client/command/gateway_api_manager.py)
- [hummingbot/client/command/gateway_approve_command.py](hummingbot/client/command/gateway_approve_command.py)
- [hummingbot/client/command/gateway_command.py](hummingbot/client/command/gateway_command.py)
- [hummingbot/client/command/gateway_lp_command.py](hummingbot/client/command/gateway_lp_command.py)
- [hummingbot/client/command/gateway_pool_command.py](hummingbot/client/command/gateway_pool_command.py)
- [hummingbot/client/command/gateway_swap_command.py](hummingbot/client/command/gateway_swap_command.py)
- [hummingbot/client/command/import_command.py](hummingbot/client/command/import_command.py)
- [hummingbot/client/command/lp_command_utils.py](hummingbot/client/command/lp_command_utils.py)
- [hummingbot/client/command/start_command.py](hummingbot/client/command/start_command.py)
- [hummingbot/client/command/status_command.py](hummingbot/client/command/status_command.py)
- [hummingbot/client/command/stop_command.py](hummingbot/client/command/stop_command.py)
- [hummingbot/client/config/config_helpers.py](hummingbot/client/config/config_helpers.py)
- [hummingbot/client/config/global_config_map.py](hummingbot/client/config/global_config_map.py)
- [hummingbot/client/config/security.py](hummingbot/client/config/security.py)
- [hummingbot/client/hummingbot_application.py](hummingbot/client/hummingbot_application.py)
- [hummingbot/client/settings.py](hummingbot/client/settings.py)
- [hummingbot/client/ui/completer.py](hummingbot/client/ui/completer.py)
- [hummingbot/client/ui/parser.py](hummingbot/client/ui/parser.py)
- [hummingbot/connector/gateway/gateway.py](hummingbot/connector/gateway/gateway.py)
- [hummingbot/connector/gateway/gateway_base.py](hummingbot/connector/gateway/gateway_base.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/rate_oracle/__init__.py](hummingbot/core/rate_oracle/__init__.py)
- [hummingbot/core/rate_oracle/utils.py](hummingbot/core/rate_oracle/utils.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/data_feed/amm_gateway_data_feed.py](hummingbot/data_feed/amm_gateway_data_feed.py)
- [hummingbot/data_feed/market_data_provider.py](hummingbot/data_feed/market_data_provider.py)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/command/test_gateway_lp_command.py](test/hummingbot/client/command/test_gateway_lp_command.py)
- [test/hummingbot/client/command/test_gateway_pool_command.py](test/hummingbot/client/command/test_gateway_pool_command.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/connector/gateway/test_command_utils_lp.py](test/hummingbot/connector/gateway/test_command_utils_lp.py)
- [test/hummingbot/data_feed/test_amm_gateway_data_feed.py](test/hummingbot/data_feed/test_amm_gateway_data_feed.py)
- [test/hummingbot/data_feed/test_market_data_provider.py](test/hummingbot/data_feed/test_market_data_provider.py)
- [test/hummingbot/data_feed/test_wallet_tracker_data_feed.py](test/hummingbot/data_feed/test_wallet_tracker_data_feed.py)

</details>



This page provides an overview of the Gateway middleware system: what it is, why it exists, how Hummingbot communicates with it, and how the internal components relate to each other. It covers the communication model, the connector class hierarchy, the status monitoring system, path management, and the error code taxonomy.

For the detailed `GatewayHttpClient` API reference, see [Gateway HTTP Client](#5.1).
For the `GatewayBase` and `Gateway` (unified swap/LP) connector classes, see [Gateway Connectors](#5.2).
For the CLI commands exposed to the user (`gateway connect`, `gateway swap`, `gateway lp`, etc.), see [Gateway Commands](#5.3).

---

## What Gateway Is

Gateway is a **separate process** (a Node.js/TypeScript service in a different repository) that acts as a middleware layer between Hummingbot and DeFi protocols. Hummingbot cannot directly speak the on-chain protocols needed to interact with DEXes like Uniswap or Raydium. Gateway abstracts that complexity by exposing a simple REST API that Hummingbot calls over HTTPS with mutual TLS (mTLS).

The separation of concerns is:

| Concern | Where it lives |
|---|---|
| Strategy logic, order tracking, event system | Hummingbot (this repo) |
| REST API client, connector abstraction | `hummingbot/core/gateway/` and `hummingbot/connector/gateway/` |
| Blockchain interactions, wallet signing, DEX SDKs | External Gateway service (separate repo) |

---

## Overall Communication Model

The communication flow starts from a Strategy calling standard connector methods, which are translated into REST API calls by a specialized HTTP client.

**Gateway communication stack:**

```mermaid
flowchart TD
    subgraph "Hummingbot Process"
    S["Strategy\n(e.g. AmmArbStrategy)"]
    C["Gateway\n(hummingbot.connector.gateway.gateway.Gateway)"]
    H["GatewayHttpClient\n(hummingbot.core.gateway.gateway_http_client.GatewayHttpClient)"]
    end

    subgraph "External Gateway Process"
    G["Gateway Service\n(Node.js REST API)"]
    end

    subgraph "Blockchain"
    N["Blockchain Node\n(RPC endpoint)"]
    D["DEX Protocol\n(Uniswap, Raydium, etc.)"]
    end

    S -->|"buy() / sell() / add_liquidity()"| C
    C -->|"get_price() / execute_swap() / clmm_open_position()"| H
    H -->|"HTTPS + mTLS\n(aiohttp.ClientSession)"| G
    G -->|"JSON-RPC"| N
    N -->|"on-chain tx"| D
```

Sources: [hummingbot/connector/gateway/gateway.py:94-113](), [hummingbot/core/gateway/gateway_http_client.py:409-483](), [hummingbot/core/gateway/gateway_http_client.py:105-141]()

---

## Connector Type System

Gateway connectors are identified by a string in the format `{protocol}/{type}`, such as `uniswap/amm`, `raydium/clmm`, or `jupiter/router`. The type suffix determines how `GatewayHttpClient` constructs its API paths and which operations the connector supports.

| Suffix | Connector Category | Liquidity model |
|---|---|---|
| `/clmm` | Concentrated Liquidity | Range-bound liquidity (e.g. Uniswap V3) |
| `/amm` | Automated Market Maker | Constant-product pools (e.g. Uniswap V2) |
| `/router` | Aggregator/Router | Swap-only pathfinding (e.g. Jupiter) |

Sources: [hummingbot/client/settings.py:158-166](), [hummingbot/core/gateway/gateway_http_client.py:14-22]()

---

## Component Map

**Key classes in the Gateway subsystem:**

```mermaid
classDiagram
    class GatewayHttpClient {
        <<Singleton>>
        +_gateway_status GatewayStatus
        +_gateway_ready_event asyncio.Event
        +_monitor_task asyncio.Task
        +get_instance() GatewayHttpClient
        +ping_gateway() bool
        +start_monitor()
        +get_price(chain, network, connector, base, quote, amount, side)
        +execute_swap(chain, network, connector, address, base, quote, amount, side, price)
        +get_balances(chain, network, address, tokens)
    }

    class GatewayBase {
        <<Abstract>>
        +_connector_name str
        +_chain str
        +_network str
        +_wallet_address str
        +start_network()
        +update_balances()
        +_get_gateway_instance() GatewayHttpClient
    }

    class Gateway {
        +buy(pair, amount, order_type, price)
        +sell(pair, amount, order_type, price)
        +add_liquidity(pair, amount, lower_price, upper_price)
        +remove_liquidity(pair, token_id)
    }

    class GatewayPaths {
        +local_conf_path Path
        +local_certs_path Path
        +local_logs_path Path
        +mount_conf_path Path
    }

    GatewayBase --> GatewayHttpClient : "calls REST API via"
    Gateway --|> GatewayBase : "implements Swap/LP"
    GatewayPaths --* GatewayHttpClient : "provides cert/config paths"
```

Sources: [hummingbot/core/gateway/gateway_http_client.py:63-97](), [hummingbot/connector/gateway/gateway_base.py:64-119](), [hummingbot/connector/gateway/gateway.py:94-113](), [hummingbot/core/gateway/__init__.py:20-41]()

---

## `GatewayHttpClient` — Singleton HTTP Client

`GatewayHttpClient` (in [hummingbot/core/gateway/gateway_http_client.py]()) is the single point of contact for all communication with the external Gateway service.

### mTLS Connection
To ensure security, Gateway requires mutual TLS. The client session is configured in `_http_client()` using certificates located in the `certs/` directory. It uses the password from `Security.secrets_manager` to decrypt the client key.

Sources: [hummingbot/core/gateway/gateway_http_client.py:105-141]()

### Status Monitor Loop
The `start_monitor()` method initiates a background loop that polls the Gateway `/` (ping) and `/status` endpoints. It transitions the `_gateway_status` between `ONLINE` and `OFFLINE`, and populates `_gateway_config_keys` with available configuration options from the middleware.

Sources: [hummingbot/core/gateway/gateway_http_client.py:178-202](), [hummingbot/core/gateway/gateway_http_client.py:203-240]()

---

## Gateway Connector Hierarchy

Hummingbot uses a unified connector architecture for Gateway to handle the variety of DeFi protocols.

### `GatewayBase`
The base class [hummingbot/connector/gateway/gateway_base.py:64-143]() manages common boilerplate:
- **Wallet/Network Detection**: Automatically fetches the default wallet and network for a given chain if not specified.
- **Balance Polling**: Periodically calls the Gateway `/chain/balance` endpoint to update the bot's inventory.
- **Order Tracking**: Uses `ClientOrderTracker` to manage the lifecycle of on-chain transactions.

### `Gateway` (Unified Connector)
The `Gateway` class [hummingbot/connector/gateway/gateway.py:94-113]() implements both the `GatewaySwap` and `GatewayLp` interfaces. This allows a single connector instance to perform standard swaps (AMM/Router) and manage liquidity positions (AMM/CLMM).

---

## Path Management

`GatewayPaths` handles the directory structure for Hummingbot and Gateway coordination, ensuring that Docker volume mounts or local source paths are correctly mapped for certificates and configurations.

| Path Type | Purpose | Default Location |
|---|---|---|
| `conf` | YAML configuration files for chains/connectors | `gateway/conf` |
| `certs` | mTLS CA, Client Cert, and Client Key | `certs/` |
| `logs` | Logs generated by the Gateway Node.js process | `gateway/logs` |

Sources: [hummingbot/core/gateway/__init__.py:50-82](), [hummingbot/client/settings.py:45-52]()

---

## Error Handling

Gateway uses a specific set of error codes defined in `GatewayError` to communicate on-chain failures back to Hummingbot.

| Error Code | Enum Name | Description |
|---|---|---|
| 1003 | `OutOfGas` | The transaction failed because the gas limit was hit. |
| 1007 | `TradeFailed` | General execution failure on the DEX. |
| 1012 | `InvalidNonceError` | The account nonce is out of sync with the blockchain. |
| 1024 | `SimulationError` | The pre-flight transaction simulation failed. |

Sources: [hummingbot/core/gateway/gateway_http_client.py:38-61]()

---

## Gateway Commands

The Hummingbot CLI provides a suite of `gateway` commands to manage the middleware without leaving the terminal. These are implemented in `GatewayCommand` and delegated to specific managers like `GatewayChainApiManager`.

- `gateway connect`: Manages wallets and chain connections.
- `gateway balance`: Displays on-chain balances.
- `gateway config`: Interactively updates Gateway's internal configuration (e.g., RPC nodes, gas limits).
- `gateway generate-certs`: Creates the mTLS certificates required for the HTTPS connection.

For details, see [Gateway Commands](#5.3).

Sources: [hummingbot/client/command/gateway_command.py:46-67](), [hummingbot/client/command/gateway_api_manager.py:20-50]()

---


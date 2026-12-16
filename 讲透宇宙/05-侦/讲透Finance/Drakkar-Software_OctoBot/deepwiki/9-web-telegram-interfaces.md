<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 9 Web & Telegram Interfaces · fetched 2026-11-12 -->

# Web & Telegram Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/InsecureContextNotice.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/InsecureContextNotice.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/secure-context.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/secure-context.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/setup-guard.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/setup-guard.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/community_authentication.py](packages/tentacles/Services/Interfaces/web_interface/controllers/community_authentication.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/configuration.py](packages/tentacles/Services/Interfaces/web_interface/controllers/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py](packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/prediction_market/configuration.py](packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/prediction_market/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/octobot_authentication.py](packages/tentacles/Services/Interfaces/web_interface/controllers/octobot_authentication.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/reboot.py](packages/tentacles/Services/Interfaces/web_interface/controllers/reboot.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/terms.py](packages/tentacles/Services/Interfaces/web_interface/controllers/terms.py)
- [packages/tentacles/Services/Interfaces/web_interface/security.py](packages/tentacles/Services/Interfaces/web_interface/security.py)
- [packages/tentacles/Services/Interfaces/web_interface/tests/test_security.py](packages/tentacles/Services/Interfaces/web_interface/tests/test_security.py)

</details>



OctoBot provides multiple user-facing interfaces to manage trading strategies, monitor portfolios, and receive real-time notifications. These interfaces are implemented as **Tentacles** within the `Services/Interfaces` category, allowing them to be enabled, disabled, or updated independently of the core trading engine.

The system currently supports three primary interaction methods:
1.  **Flask Web Interface**: The classic local dashboard for configuration and backtesting.
2.  **Telegram Bot**: A messaging-based interface for remote command execution and alerts.
3.  **Node Web Interface & API**: A modern React/FastAPI-based interface designed for distributed and node-based deployments.

## Interface Architecture Overview

Interfaces in OctoBot act as **Consumers** of internal data channels (like `OHLCV`, `MATRIX`, and `PORTFOLIO`) and **Producers** of commands that modify the bot's state or configuration. They inherit from the `AbstractInterface` base class [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:67]().

### Interface-to-Code Mapping

The following diagram bridges the high-level interface concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "User Interface Space"
        UI_REACT["Node Web UI (React)"]
        UI_TELEGRAM["Telegram App"]
        UI_FLASK["Flask Web UI (Jinja2)"]
    end

    subgraph "Code Entity Space"
        NODE_API_IFACE["NodeApiInterface"]
        TELEGRAM_IFACE["TelegramInterface"]
        WEB_IFACE["WebInterface"]
        
        FASTAPI_UVICORN["FastAPI / Uvicorn"]
        FLASK_SOCKETIO["Flask App / Flask-SocketIO"]
        PYTHON_TELEGRAM_BOT["python-telegram-bot"]
    end

    UI_REACT --> NODE_API_IFACE
    NODE_API_IFACE --> FASTAPI_UVICORN
    UI_TELEGRAM --> TELEGRAM_IFACE
    TELEGRAM_IFACE --> PYTHON_TELEGRAM_BOT
    UI_FLASK --> WEB_IFACE
    WEB_IFACE --> FLASK_SOCKETIO

    FASTAPI_UVICORN -.-> "OctoBot Core / Node Scheduler"
    FLASK_SOCKETIO -.-> "OctoBot Core / Node Scheduler"
    PYTHON_TELEGRAM_BOT -.-> "OctoBot Core / Node Scheduler"
```
**Sources:** [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:67-120](), `packages/tentacles/Services/Interfaces/`

---

## Flask Web Interface

The **Flask Web Interface** is the standard UI provided with OctoBot. It serves as a local web server that allows users to configure their bot, view real-time trading charts, and run backtests through a browser.

-   **Architecture**: Built using the Flask framework with Jinja2 templates and `flask-socketio` for real-time data streaming.
-   **Security**: Implements strict security headers including `X-Frame-Options: SAMEORIGIN` and `X-Content-Type-Options: nosniff` [packages/tentacles/Services/Interfaces/web_interface/security.py:53-64](). It validates all redirects via `is_safe_redirect_url` to prevent open-redirect vulnerabilities [packages/tentacles/Services/Interfaces/web_interface/security.py:84-106]().
-   **Configuration Management**: Routes like `/configuration` handle distribution-specific logic (e.g., `MARKET_MAKING` or `PREDICTION_MARKET`) by loading the appropriate schemas and documentation [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py:32-69]().
-   **Data Persistence**: The `interface_config` endpoint processes global configuration updates and can trigger a bot restart via `models.schedule_delayed_command(models.restart_bot)` [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py:97-133]().

For details, see [Flask Web Interface](#9.1).

**Sources:** [packages/tentacles/Services/Interfaces/web_interface/security.py:53-106](), [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py:32-151](), [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/prediction_market/configuration.py:33-112]()

---

## Node Web Interface & API

The **Node Web Interface** is the modern React-based UI designed for OctoBot Node deployments. It interacts with the backend via a FastAPI-driven REST API.

-   **Frontend Tech Stack**: A React SPA built with Vite and TanStack Router [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:1-13](). It uses `@tanstack/react-query` for data fetching and state synchronization [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:50-67]().
-   **Secure Context**: The UI requires a `Secure Context` (HTTPS or localhost) to access `window.crypto.subtle` for cryptographic operations [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts:1-7](). If accessed over an insecure LAN IP, it displays an `InsecureContextNotice` [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/InsecureContextNotice.tsx:3-44]().
-   **Setup & Wallet Flow**: Features a dedicated setup wizard for wallet generation and import [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx:71-142](). Access to these routes is protected by a `getSetupRedirect` guard to ensure users don't re-run setup once configured [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts:18-33]().
-   **Authentication**: Uses Basic Auth via `OpenAPI.USERNAME` (wallet address) and `OpenAPI.PASSWORD` (passphrase) [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:18-23](). A response interceptor handles `401 Unauthorized` by clearing local credentials and redirecting to `/login` [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:34-48]().

For details, see [Node Web Interface & API](#9.3).

**Sources:** [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:1-76](), [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx:71-142](), [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts:13-33](), [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts:1-21]()

---

## Telegram Interface

The **Telegram Interface** allows users to interact with OctoBot via the Telegram messaging app. This interface is often preferred for mobile monitoring and receiving instant alerts.

-   **Configuration**: Configured via `services` settings using keys like `token`, `chat-id`, and `usernames-whitelist` [packages/services/octobot_services/constants.py:31-39]().
-   **Command Execution**: Users can start/stop the bot, check portfolio status, and receive real-time notifications.
-   **Notification Channels**: Supports broadcasting to specific channels or groups via `telegram-channels` [packages/services/octobot_services/constants.py:33]().

For details, see [Telegram Interface](#9.2).

**Sources:** [packages/services/octobot_services/constants.py:31-51]()

---

## Interface Data Flow

The following diagram illustrates how the Node Interface specifically interacts with the **OctoBot Node Scheduler** and internal signal channels.

```mermaid
sequenceDiagram
    participant UI as "Node Web UI (React Frontend)"
    participant API as "NodeApiInterface (FastAPI Backend)"
    participant NODE_API_SERVICE as "NodeApiService"
    participant SCHEDULER as "octobot_node.scheduler"
    participant INTERNAL_TRADING_SIGNALS as "internal_trading_signals"

    UI->>API: "GET /api/v1/nodes/config"
    API->>NODE_API_SERVICE: "get_node_external_host()"
    NODE_API_SERVICE-->>API: "external_host_value"
    API-->>UI: "Node Configuration"

    UI->>API: "PATCH /api/v1/nodes/config"
    API->>NODE_API_SERVICE: "set_node_external_host(new_host)"
    NODE_API_SERVICE-->>API: "Success"
    API-->>UI: "Updated Node Configuration"

    API->>SCHEDULER: "is_initialized()"
    SCHEDULER-->>API: "False (if not yet)"
    API->>SCHEDULER: "initialize_scheduler()"
    SCHEDULER->>INTERNAL_TRADING_SIGNALS: "subscribe_internal_trading_signal_consumer()"
    INTERNAL_TRADING_SIGNALS-->>SCHEDULER: "Subscription Confirmed"
    SCHEDULER-->>API: "Scheduler Initialized"
```

**Sources:** [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:90-104](), [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:126-128](), [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/nodes.py:103-104]()

### Interface Constants & Configuration
| Category | Key / Constant | Code Reference |
| :--- | :--- | :--- |
| **Web** | `CONFIG_INTERFACES_WEB` | [packages/services/octobot_services/constants.py:24]() |
| **Node API** | `CONFIG_NODE_API_PORT` | [packages/services/octobot_services/constants.py:73]() |
| **Telegram** | `CONFIG_TELEGRAM_CHANNEL` | [packages/services/octobot_services/constants.py:33]() |
| **Sync** | `octobot_sync.server` | [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:36]() |

**Sources:** [packages/services/octobot_services/constants.py:24-73](), [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:36](), [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:62]()

---


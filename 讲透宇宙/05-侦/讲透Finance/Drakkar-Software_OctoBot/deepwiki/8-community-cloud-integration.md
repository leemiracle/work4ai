<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 8 Community & Cloud Integration · fetched 2026-11-12 -->

# Community & Cloud Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [additional_tests/supabase_backend_tests/.env.template](additional_tests/supabase_backend_tests/.env.template)
- [additional_tests/supabase_backend_tests/__init__.py](additional_tests/supabase_backend_tests/__init__.py)
- [additional_tests/supabase_backend_tests/test_bot_elements.py](additional_tests/supabase_backend_tests/test_bot_elements.py)
- [additional_tests/supabase_backend_tests/test_user_elements.py](additional_tests/supabase_backend_tests/test_user_elements.py)
- [octobot/community/__init__.py](octobot/community/__init__.py)
- [octobot/community/authentication.py](octobot/community/authentication.py)
- [octobot/community/errors.py](octobot/community/errors.py)
- [octobot/community/feeds/__init__.py](octobot/community/feeds/__init__.py)
- [octobot/community/feeds/abstract_feed.py](octobot/community/feeds/abstract_feed.py)
- [octobot/community/feeds/community_mqtt_feed.py](octobot/community/feeds/community_mqtt_feed.py)
- [octobot/community/feeds/community_supabase_feed.py](octobot/community/feeds/community_supabase_feed.py)
- [octobot/community/feeds/community_ws_feed.py](octobot/community/feeds/community_ws_feed.py)
- [octobot/community/feeds/feed_factory.py](octobot/community/feeds/feed_factory.py)
- [octobot/community/graphql_requests.py](octobot/community/graphql_requests.py)
- [octobot/community/identifiers_provider.py](octobot/community/identifiers_provider.py)
- [octobot/community/models/__init__.py](octobot/community/models/__init__.py)
- [octobot/community/models/bot_log.py](octobot/community/models/bot_log.py)
- [octobot/community/models/community_public_data.py](octobot/community/models/community_public_data.py)
- [octobot/community/models/community_user_account.py](octobot/community/models/community_user_account.py)
- [octobot/community/models/executed_product_details.py](octobot/community/models/executed_product_details.py)
- [octobot/community/models/formatters.py](octobot/community/models/formatters.py)
- [octobot/community/models/startup_info.py](octobot/community/models/startup_info.py)
- [octobot/community/models/strategy_data.py](octobot/community/models/strategy_data.py)
- [octobot/community/supabase_backend/__init__.py](octobot/community/supabase_backend/__init__.py)
- [octobot/community/supabase_backend/community_supabase_client.py](octobot/community/supabase_backend/community_supabase_client.py)
- [octobot/community/supabase_backend/configuration_storage.py](octobot/community/supabase_backend/configuration_storage.py)
- [octobot/community/supabase_backend/enums.py](octobot/community/supabase_backend/enums.py)
- [octobot/community/supabase_backend/supabase_client.py](octobot/community/supabase_backend/supabase_client.py)
- [octobot/enums.py](octobot/enums.py)
- [tests/unit_tests/community/test_authentication.py](tests/unit_tests/community/test_authentication.py)
- [tests/unit_tests/community/test_community_mqtt_feed.py](tests/unit_tests/community/test_community_mqtt_feed.py)
- [tests/unit_tests/community/test_community_supabase_client.py](tests/unit_tests/community/test_community_supabase_client.py)
- [tests/unit_tests/community/test_community_supabase_feed.py](tests/unit_tests/community/test_community_supabase_feed.py)
- [tests/unit_tests/community/test_community_ws_feed.py](tests/unit_tests/community/test_community_ws_feed.py)

</details>



OctoBot's Community and Cloud integration enables seamless synchronization between the local bot instance and [OctoBot Cloud](https://www.octobot.cloud). This ecosystem provides centralized management for bot deployments, real-time strategy signal feeds, and community-driven performance metrics.

The integration is primarily managed by the `CommunityAuthentication` [octobot/community/authentication.py:100-123]() class, which handles the lifecycle of cloud-connected features, user sessions, and bot identification.

### System Architecture

The following diagram illustrates the relationship between the local OctoBot instance and the Cloud backend services, mapping high-level concepts to their implementing classes and communication protocols.

**OctoBot Cloud Integration Overview**
```mermaid
graph TD
    subgraph "Local OctoBot Instance"
        CA["CommunityAuthentication"] -- "Instantiates" --> CSC["CommunitySupabaseClient"]
        CA -- "Manages" --> CB["CommunityBot"]
        FF["community_feed_factory"] -- "Creates" --> AF["AbstractFeed"]
        ACS["ASyncConfigurationStorage"] -- "Persists Tokens" --> CA
        WB["WalletBackend"] -- "Syncs" --> SC["sync_client"]
    end

    subgraph "OctoBot Cloud Backend"
        SA["Supabase Auth (GoTrue)"]
        PGAPI["PostgREST API"]
        MQB["MQTT Broker (gmqtt)"]
        SRT["Supabase Realtime"]
    end

    CSC -- "sign_in / refresh_session" --> SA
    CSC -- "table().select().execute()" --> PGAPI
    AF -- "Topic: CONFIGURATION/SIGNAL" --> MQB
    AF -- "Topic: DB Changes" --> SRT
```
Sources: [octobot/community/authentication.py:113-139](), [octobot/community/supabase_backend/community_supabase_client.py:126-152](), [octobot/community/feeds/feed_factory.py:25-30](), [octobot/community/authentication.py:50-51]()

---

### Core Integration Components

The cloud integration is divided into four functional pillars:

#### 1. Authentication & Backend Services
OctoBot utilizes **Supabase** as its primary backend infrastructure. The `CommunityAuthentication` [octobot/community/authentication.py:100]() class manages user sessions, identity verification, and secure communication. It leverages `CommunitySupabaseClient` [octobot/community/supabase_backend/community_supabase_client.py:126]() to interact with Supabase Auth (GoTrue) and PostgREST. A key feature is the `expired_session_retrier` [octobot/community/authentication.py:54-75](), which automatically handles JWT expiration by attempting to refresh the session or re-authenticating using saved details. The `ASyncConfigurationStorage` [octobot/community/authentication.py:118]() is used to persist configuration details.

*   **Key Entity**: `CommunitySupabaseClient` [octobot/community/supabase_backend/community_supabase_client.py:126-129]()
*   **Role**: Manages JWT-based authentication and provides an interface for database operations.
*   **For details, see [Authentication & Supabase Backend](#8.1)**.

#### 2. Real-Time Community Feeds
The bot stays synchronized with cloud events (such as remote configuration changes or strategy signals) through real-time feeds. The system supports multiple protocols, including **MQTT** (via `gmqtt`) and **WebSockets**, instantiated through the `community_feed_factory` [octobot/community/feeds/feed_factory.py:25-30](). The `CommunityMQTTFeed` [octobot/community/feeds/community_mqtt_feed.py:59]() handles subscriptions to topics like `CONFIGURATION` [octobot/community/feeds/community_mqtt_feed.py:149]() to receive remote commands such as email confirmation codes [octobot/community/feeds/community_mqtt_feed.py:167-171]().

*   **Key Entity**: `CommunityMQTTFeed` [octobot/community/feeds/community_mqtt_feed.py:59]()
*   **Role**: Subscribes to specific topics to receive low-latency updates from the cloud.
*   **For details, see [Real-Time Feeds (MQTT & WebSocket)](#8.2)**.

#### 3. Bot Deployment & Data Sync
This component handles the representation of the bot on the cloud dashboard. It synchronizes portfolio state, trade history, and operational status using `CommunityBot` [octobot/community/community_bot.py:108](). Data is synchronized via GraphQL-like queries defined in `graphql_requests.py` [octobot/community/graphql_requests.py:1-176]() such as `upsert_bot_trades_query` [octobot/community/graphql_requests.py:143-150]() and `update_bot_portfolio_query` [octobot/community/graphql_requests.py:153-164](). It uses specific enums like `BotDeploymentStatus` [octobot/community/supabase_backend/enums.py:75]() to track deployment states. Data formatters in `octobot/community/models/formatters.py` [octobot/community/models/formatters.py:1-33]() convert local data structures into the format expected by the cloud backend.

*   **Key Entity**: `CommunityBot` [octobot/community/community_bot.py:108]()
*   **Role**: Formats local trading data into cloud-compatible schemas and uploads them periodically.
*   **For details, see [Bot Deployment & Data Synchronization](#8.3)**.

#### 4. Multi-Instance Sync (octobot_sync)
For users running multiple OctoBot instances, the `octobot_sync` package provides a Starfish-based synchronization layer. It allows sharing bot configurations, accounts, and signals across instances, using EVM wallet-based authentication for identity resolution. The `WalletBackend` [octobot/community/authentication.py:136-138]() manages these interactions by storing credentials in `ASyncConfigurationStorage` [octobot/community/authentication.py:118]().

*   **Key Entity**: `WalletBackend` [octobot/community/authentication.py:136]() and `sync_client` [octobot/community/authentication.py:50]()
*   **Role**: Ensures consistency across distributed OctoBot deployments.
*   **For details, see [Multi-Instance Sync (octobot_sync)](#8.4)**.

---

### Data Mapping: Local to Cloud

The integration relies on strict formatting of local entities into cloud-ready JSON structures using the `formatters.py` module [octobot/community/models/formatters.py:1-33]().

| OctoBot Entity | Cloud Table/Key | Formatter Function |
| :--- | :--- | :--- |
| `Trade` | `trades` | `format_trades` [octobot/community/models/formatters.py:35]() |
| `Order` | `orders` | `format_orders` [octobot/community/models/formatters.py:112]() |
| `Portfolio` | `portfolio` | `format_portfolio` [octobot/community/models/formatters.py:141]() |
| `Position` | `positions` | `format_positions` [octobot/community/models/formatters.py:71]() |

Sources: [octobot/community/models/formatters.py:35](), [octobot/community/models/formatters.py:112](), [octobot/community/models/formatters.py:141](), [octobot/community/models/formatters.py:71]()

### Operational Flow

The cloud interaction flow includes robust error handling for network issues and session expiration via the `retried_failed_supabase_request` decorator [octobot/community/supabase_backend/community_supabase_client.py:74-123]().

**Cloud Data Synchronization Flow**
```mermaid
sequenceDiagram
    participant CB as "CommunityBot"
    participant CA as "CommunityAuthentication"
    participant SB as "CommunitySupabaseClient"
    participant PG as "PostgREST API"

    CB->>CA: update_bot_trades(trades)
    Note over CA: Wrapped by @expired_session_retrier
    CA->>SB: table("trades").upsert(formatted_trades)
    Note over SB: Wrapped by @retried_failed_supabase_request
    SB->>SB: check_session_expiry()
    alt Session Expired
        SB->>SB: refresh_session()
    end
    SB->>PG: POST /rest/v1/trades (PostgREST)
    PG-->>SB: 201 Created
    SB-->>CA: Success
```
Sources: [octobot/community/authentication.py:54-75](), [octobot/community/supabase_backend/community_supabase_client.py:74-123](), [octobot/community/graphql_requests.py:143-150]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Database Schema and Models · fetched 2026-11-13 -->

# Database Schema and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/integrations/shadow_eval_logger.py](litellm/integrations/shadow_eval_logger.py)
- [litellm/llms/anthropic/messages/native/handler.py](litellm/llms/anthropic/messages/native/handler.py)
- [litellm/llms/anthropic/messages/native/utils.py](litellm/llms/anthropic/messages/native/utils.py)
- [litellm/llms/anthropic/prompt_cache_prediction.py](litellm/llms/anthropic/prompt_cache_prediction.py)
- [litellm/proxy/auth/auth_exception_handler.py](litellm/proxy/auth/auth_exception_handler.py)
- [litellm/proxy/auth/rds_iam_token.py](litellm/proxy/auth/rds_iam_token.py)
- [litellm/proxy/db/db_spend_update_writer.py](litellm/proxy/db/db_spend_update_writer.py)
- [litellm/proxy/db/db_transaction_queue/redis_update_buffer.py](litellm/proxy/db/db_transaction_queue/redis_update_buffer.py)
- [litellm/proxy/db/db_transaction_queue/tool_discovery_queue.py](litellm/proxy/db/db_transaction_queue/tool_discovery_queue.py)
- [litellm/proxy/db/db_url_settings.py](litellm/proxy/db/db_url_settings.py)
- [litellm/proxy/db/exception_handler.py](litellm/proxy/db/exception_handler.py)
- [litellm/proxy/db/prisma_client.py](litellm/proxy/db/prisma_client.py)
- [litellm/proxy/db/prisma_engine.py](litellm/proxy/db/prisma_engine.py)
- [litellm/proxy/db/token_auth.py](litellm/proxy/db/token_auth.py)
- [litellm/proxy/db/tool_registry_writer.py](litellm/proxy/db/tool_registry_writer.py)
- [litellm/proxy/hooks/autorouter_baseline_cache.py](litellm/proxy/hooks/autorouter_baseline_cache.py)
- [litellm/proxy/management_endpoints/auto_router_endpoints.py](litellm/proxy/management_endpoints/auto_router_endpoints.py)
- [litellm/proxy/spend_tracking/session_spend_total.py](litellm/proxy/spend_tracking/session_spend_total.py)
- [litellm/types/management_endpoints/auto_router_endpoints.py](litellm/types/management_endpoints/auto_router_endpoints.py)
- [tests/code_coverage_tests/check_migrations_no_data_rewrites.py](tests/code_coverage_tests/check_migrations_no_data_rewrites.py)
- [tests/e2e/ui/tests/usage/usageActivityTabs.spec.ts](tests/e2e/ui/tests/usage/usageActivityTabs.spec.ts)
- [tests/integration/database/migrations/test_request_log_indexes.py](tests/integration/database/migrations/test_request_log_indexes.py)
- [tests/integration/database/test_prisma_engine_port.py](tests/integration/database/test_prisma_engine_port.py)
- [tests/integration/database/test_request_log_indexes_at_boot.py](tests/integration/database/test_request_log_indexes_at_boot.py)
- [tests/integration/messages_endpoint/test_messages_additional_drop_params_wire.py](tests/integration/messages_endpoint/test_messages_additional_drop_params_wire.py)
- [tests/integration/spend/test_responses_stream_spend_row_id.py](tests/integration/spend/test_responses_stream_spend_row_id.py)
- [tests/unit/litellm_proxy_extras/test_migration_data_checks.py](tests/unit/litellm_proxy_extras/test_migration_data_checks.py)
- [tests/unit/litellm_proxy_extras/test_migration_dry_run.py](tests/unit/litellm_proxy_extras/test_migration_dry_run.py)
- [tests/unit/llms/anthropic/messages/native/test_anthropic_messages_handler.py](tests/unit/llms/anthropic/messages/native/test_anthropic_messages_handler.py)
- [tests/unit/llms/anthropic/messages/native/test_mcp_handler.py](tests/unit/llms/anthropic/messages/native/test_mcp_handler.py)
- [tests/unit/llms/anthropic/messages/native/test_request_optional_param_utils.py](tests/unit/llms/anthropic/messages/native/test_request_optional_param_utils.py)
- [tests/unit/llms/anthropic/test_anthropic_prompt_cache_prediction.py](tests/unit/llms/anthropic/test_anthropic_prompt_cache_prediction.py)
- [tests/unit/proxy/auth/test_rds_iam_token.py](tests/unit/proxy/auth/test_rds_iam_token.py)
- [tests/unit/proxy/db/db_transaction_queue/test_tool_discovery_queue.py](tests/unit/proxy/db/db_transaction_queue/test_tool_discovery_queue.py)
- [tests/unit/proxy/db/test_db_spend_update_writer.py](tests/unit/proxy/db/test_db_spend_update_writer.py)
- [tests/unit/proxy/db/test_db_url_settings.py](tests/unit/proxy/db/test_db_url_settings.py)
- [tests/unit/proxy/db/test_exception_handler.py](tests/unit/proxy/db/test_exception_handler.py)
- [tests/unit/proxy/db/test_prisma_client.py](tests/unit/proxy/db/test_prisma_client.py)
- [tests/unit/proxy/db/test_prisma_engine.py](tests/unit/proxy/db/test_prisma_engine.py)
- [tests/unit/proxy/db/test_routing_prisma_wrapper.py](tests/unit/proxy/db/test_routing_prisma_wrapper.py)
- [tests/unit/proxy/db/test_token_auth.py](tests/unit/proxy/db/test_token_auth.py)
- [tests/unit/proxy/db/test_tool_registry_writer.py](tests/unit/proxy/db/test_tool_registry_writer.py)
- [tests/unit/proxy/hooks/test_autorouter_baseline_cache.py](tests/unit/proxy/hooks/test_autorouter_baseline_cache.py)
- [tests/unit/proxy/management_endpoints/test_auto_router_endpoints.py](tests/unit/proxy/management_endpoints/test_auto_router_endpoints.py)
- [tests/unit/proxy/test_proxy_server.py](tests/unit/proxy/test_proxy_server.py)
- [tests/unit/proxy/utils/prisma_and_spend/test_spend_functions.py](tests/unit/proxy/utils/prisma_and_spend/test_spend_functions.py)

</details>



This document describes the PostgreSQL database schema used by the LiteLLM Proxy Server, including table definitions, entity relationships, the `DBSpendUpdateWriter` transaction queue system, and database maintenance scripts. The schema implements a multi-tier authorization and budget hierarchy: **Organizations → Teams → Projects → Keys**, with Users as members of Organizations and Teams.

For information about how authentication and authorization logic uses these tables, see [3.2 Authentication and Authorization](). For details on budget enforcement and spend tracking at runtime, see [3.3 Budget and Spend Tracking]().

---

## 1. Schema Overview and Prisma Integration

LiteLLM uses Prisma as its ORM layer with PostgreSQL as the backing database. The schema is defined in `litellm/proxy/schema.prisma` and managed via `prisma-client-py` [litellm/proxy/schema.prisma:1-10](). All core tables follow a naming convention with the `LiteLLM_` prefix.

### Primary Entity Categories

| Category | Purpose | Core Tables |
|----------|---------|-------------|
| **Identity & Access** | User authentication, API keys, team membership | `LiteLLM_UserTable`, `LiteLLM_VerificationToken`, `LiteLLM_TeamTable` [litellm/proxy/schema.prisma:120-253]() |
| **Hierarchy** | Multi-tenant organizational structure | `LiteLLM_OrganizationTable`, `LiteLLM_ProjectTable` [litellm/proxy/schema.prisma:86-170]() |
| **Budget & Limits** | Cost control, rate limiting | `LiteLLM_BudgetTable`, `LiteLLM_EndUserTable`, `LiteLLM_TagTable` [litellm/proxy/schema.prisma:13-36]() |
| **Configuration** | Models, credentials, tools | `LiteLLM_ProxyModelTable`, `LiteLLM_CredentialsTable` [litellm/proxy/schema.prisma:39-61]() |
| **Audit & Analytics** | Request logs, spend tracking | `LiteLLM_SpendLogs` [litellm/proxy/schema.prisma:445-505]() |

Sources: [litellm/proxy/schema.prisma:1-505]()

---

## 2. Entity Hierarchy

The hierarchy allows for granular control over model access and spending from a global organization level down to individual API keys.

### Hierarchy Mapping: Code to Data

```mermaid
graph TB
    subgraph "Tier 1: Organization Level"
        Org["LiteLLM_OrganizationTable<br/>organization_id (PK)<br/>organization_alias<br/>budget_id (FK)<br/>models[]<br/>spend"]
    end
    
    subgraph "Tier 2: Team Level"
        Team["LiteLLM_TeamTable<br/>team_id (PK)<br/>organization_id (FK)<br/>team_alias<br/>models[]<br/>max_budget<br/>spend<br/>members[]"]
    end
    
    subgraph "Tier 3: Project Level"
        Project["LiteLLM_ProjectTable<br/>project_id (PK)<br/>team_id (FK)<br/>budget_id (FK)<br/>models[]<br/>spend"]
    end
    
    subgraph "Tier 4: Key Level"
        Key["LiteLLM_VerificationToken<br/>token (PK, hashed)<br/>project_id (FK)<br/>user_id (FK)<br/>team_id (FK)<br/>models[]<br/>max_budget<br/>spend"]
    end
    
    subgraph "Cross-Cutting: Users"
        User["LiteLLM_UserTable<br/>user_id (PK)<br/>organization_id (FK)<br/>user_role<br/>teams[]<br/>models[]<br/>spend"]
    end
    
    subgraph "Shared: Budgets"
        Budget["LiteLLM_BudgetTable<br/>budget_id (PK)<br/>max_budget<br/>tpm_limit<br/>rpm_limit<br/>budget_duration"]
    end
    
    Org -->|"1:N"| Team
    Team -->|"1:N"| Project
    Project -->|"1:N"| Key
    
    Org -->|"1:N"| User
    User -->|"M:N"| Team
    
    Org -.->|"optional"| Budget
    Project -.->|"optional"| Budget
    Key -.->|"optional"| Budget
    
    Key -->|"N:1"| User
    Key -->|"N:1"| Team
```

**Hierarchy Semantics:**
- **Organization**: Top-level tenant boundary. Contains multiple teams and users [litellm/proxy/schema.prisma:86-105]().
- **Team**: Group of users with shared model access and budgets [litellm/proxy/schema.prisma:120-159]().
- **Project**: Optional organizational unit between teams and keys for use-case segmentation [litellm/proxy/schema.prisma:162-170]().
- **Key (VerificationToken)**: API key with specific permissions, budgets, and rate limits [litellm/proxy/schema.prisma:381-442]().

Sources: [litellm/proxy/schema.prisma:13-170]()

---

## 3. Core Tables and Relationships

### LiteLLM_TeamTable (Teams)

Teams group users and define shared model access, budgets, and rate limits [litellm/proxy/schema.prisma:120-159]().

```mermaid
erDiagram
    LiteLLM_TeamTable {
        string team_id PK "UUID"
        string team_alias "Human-readable name"
        string organization_id FK "Parent organization"
        string[] members "Member user IDs"
        json members_with_roles "User roles within team"
        float max_budget "Team budget limit"
        float spend "Accumulated spend"
        string[] models "Allowed models"
        bigint tpm_limit "Team TPM limit"
        bigint rpm_limit "Team RPM limit"
    }
```

Sources: [litellm/proxy/schema.prisma:120-159]()

### LiteLLM_UserTable (Users)

Tracks internal users with spend limits and role-based access [litellm/proxy/schema.prisma:218-253](). Roles are defined in `LitellmUserRoles` (`proxy_admin`, `org_admin`, `internal_user`, `customer`, etc.) [litellm/proxy/_types.py:133-170]().

Sources: [litellm/proxy/_types.py:133-170](), [litellm/proxy/schema.prisma:218-253]()

---

## 4. Spend Tracking and `DBSpendUpdateWriter`

LiteLLM uses the `DBSpendUpdateWriter` system to manage database spend increments efficiently under high load via transaction queues, buffering, and transactional safety guarantees.

### Spend Update Flow: Code Entities to Data Store

```mermaid
sequenceDiagram
    participant Proxy as "proxy_server.py"
    participant Writer as "DBSpendUpdateWriter"
    participant RedisBuffer as "RedisUpdateBuffer"
    participant Prisma as "PrismaClient"
    participant DB as "PostgreSQL DB"
    
    Proxy->>Writer: update_database(token, user_id, team_id, response_cost)
    
    alt Redis Enabled
        Writer->>RedisBuffer: _store_transactions_in_redis()
        Note over RedisBuffer: Buffers increments in Redis lists
        RedisBuffer-->>Writer: Acknowledge buffer state
    else Redis Disabled
        Note over Writer: Buffers spend increments in-memory
    end
    
    Note over Writer: Background Task: periodic_db_flush()
    
    Writer->>Prisma: batch_() or transaction session
    Prisma->>DB: update spend on LiteLLM_VerificationToken
    Prisma->>DB: update spend on LiteLLM_TeamTable
    Prisma->>DB: update spend on LiteLLM_UserTable
    Prisma->>DB: insert record into LiteLLM_SpendLogs
    DB-->>Prisma: Commit Success
```

**Implementation Details:**
- `DBSpendUpdateWriter` handles asynchronous batching of spend updates to prevent database lock contention during concurrent requests [litellm/proxy/db/db_spend_update_writer.py:1-100]().
- It utilizes an internal buffer or a Redis-backed buffer (`RedisUpdateBuffer`) for batching updates across pods [litellm/proxy/db/db_transaction_queue/redis_update_buffer.py:158-187]().
- Connection retries, error classifications, and recovery are governed by `PrismaDBExceptionHandler` and database connection retry handlers [litellm/proxy/db/exception_handler.py:135-170]().
- Prisma client connection management and token rotation (e.g., AWS RDS IAM or Microsoft Entra ID) are handled via `PrismaWrapper` in `prisma_client.py` [litellm/proxy/db/prisma_client.py:1-15]().

Sources: [litellm/proxy/db/prisma_client.py:1-15](), [litellm/proxy/db/db_spend_update_writer.py:1-100](), [litellm/proxy/db/db_transaction_queue/redis_update_buffer.py:158-187](), [litellm/proxy/db/exception_handler.py:135-170]()

---

## 5. Database Maintenance, Connections, and Migrations

Database connection tuning, connection pooling, and timeout controls are managed via `proxy_cli.py`, `db_url_settings.py`, and Prisma migration tools.

### Connection Configuration and Timeouts
- **Connection URL Assembly**: `DatabaseURLSettings.from_env()` builds or updates `DATABASE_URL` and `DATABASE_URL_READ_REPLICA` from discrete environment variables, supporting token auth (AWS RDS IAM or Azure Entra ID) and password auth [litellm/proxy/db/db_url_settings.py:1-35]().
- **Connection Pools**: Configured via connection string parameters, setting `connection_limit`, `pool_timeout`, `max_idle_connection_lifetime`, and `pgbouncer=true` when appropriate [litellm/proxy/db/db_url_settings.py:86-108]().

### Migrations and Safeguards
LiteLLM uses Prisma for database schema management. Migrations are applied during startup to ensure the database schema matches application expectations.

#### Migration Checks and Data-Rewrite Bans
To prevent severe production outages (such as table-locking deadlocks or unbounded heap rewrites during boot), LiteLLM enforces strict checks on migration files. As implemented in `tests/code_coverage_tests/check_migrations_no_data_rewrites.py`, row-rewriting DML (such as unbatched `UPDATE`, `DELETE`, or `ADD COLUMN ... DEFAULT` on high-traffic request log tables) is explicitly banned from Prisma migrations unless explicitly annotated with valid reasons [tests/code_coverage_tests/check_migrations_no_data_rewrites.py:1-57]().

#### Index Management
For high-throughput tables like `LiteLLM_SpendLogs`, indexes are managed outside standard blocking DDL migrations. Because concurrent index creation (`CREATE INDEX CONCURRENTLY`) is not supported directly inside partitioned parent tables via standard Prisma migrations, migration runner jobs build indexes concurrently and per-partition [tests/code_coverage_tests/check_migrations_no_data_rewrites.py:27-32]().

Sources: [litellm/proxy/db/db_url_settings.py:1-108](), [tests/code_coverage_tests/check_migrations_no_data_rewrites.py:1-57]()

---


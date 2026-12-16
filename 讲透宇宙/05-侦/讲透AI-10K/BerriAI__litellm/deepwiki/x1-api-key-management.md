<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page API Key Management · fetched 2026-11-19 -->

# API Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/integrations/email_templates/user_invitation_email.py](litellm/integrations/email_templates/user_invitation_email.py)
- [litellm/integrations/otel/model/spans.py](litellm/integrations/otel/model/spans.py)
- [litellm/litellm_core_utils/credential_accessor.py](litellm/litellm_core_utils/credential_accessor.py)
- [litellm/llms/github_copilot/github_host.py](litellm/llms/github_copilot/github_host.py)
- [litellm/llms/github_copilot/per_user_auth.py](litellm/llms/github_copilot/per_user_auth.py)
- [litellm/proxy/credential_endpoints/endpoints.py](litellm/proxy/credential_endpoints/endpoints.py)
- [litellm/proxy/hooks/key_management_event_hooks.py](litellm/proxy/hooks/key_management_event_hooks.py)
- [litellm/proxy/hooks/proxy_track_cost_callback.py](litellm/proxy/hooks/proxy_track_cost_callback.py)
- [litellm/proxy/hooks/user_management_event_hooks.py](litellm/proxy/hooks/user_management_event_hooks.py)
- [litellm/proxy/management_endpoints/internal_user_endpoints.py](litellm/proxy/management_endpoints/internal_user_endpoints.py)
- [litellm/proxy/management_endpoints/key_management_endpoints.py](litellm/proxy/management_endpoints/key_management_endpoints.py)
- [litellm/proxy/management_endpoints/team_endpoints.py](litellm/proxy/management_endpoints/team_endpoints.py)
- [litellm/proxy/management_helpers/audit_logs.py](litellm/proxy/management_helpers/audit_logs.py)
- [litellm/proxy/pass_through_endpoints/passthrough_endpoint_router.py](litellm/proxy/pass_through_endpoints/passthrough_endpoint_router.py)
- [litellm/proxy/spend_tracking/spend_log_api_key_scope.py](litellm/proxy/spend_tracking/spend_log_api_key_scope.py)
- [litellm/proxy/spend_tracking/spend_management_endpoints.py](litellm/proxy/spend_tracking/spend_management_endpoints.py)
- [litellm/proxy/spend_tracking/spend_tracking_utils.py](litellm/proxy/spend_tracking/spend_tracking_utils.py)
- [litellm/secret_managers/aws_secret_manager_v2.py](litellm/secret_managers/aws_secret_manager_v2.py)
- [litellm/secret_managers/base_secret_manager.py](litellm/secret_managers/base_secret_manager.py)
- [litellm/secret_managers/cyberark_secret_manager.py](litellm/secret_managers/cyberark_secret_manager.py)
- [litellm/secret_managers/get_azure_ad_token_provider.py](litellm/secret_managers/get_azure_ad_token_provider.py)
- [litellm/secret_managers/hashicorp_secret_manager.py](litellm/secret_managers/hashicorp_secret_manager.py)
- [litellm/secret_managers/main.py](litellm/secret_managers/main.py)
- [litellm/secret_managers/secret_manager_handler.py](litellm/secret_managers/secret_manager_handler.py)
- [litellm/types/secret_managers/get_azure_ad_token_provider.py](litellm/types/secret_managers/get_azure_ad_token_provider.py)
- [litellm/types/secret_managers/main.py](litellm/types/secret_managers/main.py)
- [tests/integration/management/test_credential_display_name.py](tests/integration/management/test_credential_display_name.py)
- [tests/integration/providers/test_vertex_passthrough_wire.py](tests/integration/providers/test_vertex_passthrough_wire.py)
- [tests/integration/providers/test_watsonx_passthrough_router_credentials_wire.py](tests/integration/providers/test_watsonx_passthrough_router_credentials_wire.py)
- [tests/integration/security/test_api_key_secret_reference.py](tests/integration/security/test_api_key_secret_reference.py)
- [tests/unit/llms/github_copilot/test_github_host.py](tests/unit/llms/github_copilot/test_github_host.py)
- [tests/unit/llms/github_copilot/test_per_user_auth.py](tests/unit/llms/github_copilot/test_per_user_auth.py)
- [tests/unit/proxy/credential_endpoints/test_endpoints.py](tests/unit/proxy/credential_endpoints/test_endpoints.py)
- [tests/unit/proxy/hooks/test_proxy_track_cost_callback.py](tests/unit/proxy/hooks/test_proxy_track_cost_callback.py)
- [tests/unit/proxy/management_endpoints/test_key_management_endpoints.py](tests/unit/proxy/management_endpoints/test_key_management_endpoints.py)
- [tests/unit/proxy/management_endpoints/test_team_endpoints.py](tests/unit/proxy/management_endpoints/test_team_endpoints.py)
- [tests/unit/proxy/pass_through_endpoints/test_llm_passthrough_endpoints.py](tests/unit/proxy/pass_through_endpoints/test_llm_passthrough_endpoints.py)
- [tests/unit/proxy/pass_through_endpoints/test_passthrough_endpoint_router.py](tests/unit/proxy/pass_through_endpoints/test_passthrough_endpoint_router.py)
- [tests/unit/proxy/pass_through_endpoints/test_vertex_passthrough_load_balancing.py](tests/unit/proxy/pass_through_endpoints/test_vertex_passthrough_load_balancing.py)
- [tests/unit/proxy/pass_through_endpoints/test_watsonx_proxy_route.py](tests/unit/proxy/pass_through_endpoints/test_watsonx_proxy_route.py)
- [tests/unit/proxy/proxy_server/test_proxy_config.py](tests/unit/proxy/proxy_server/test_proxy_config.py)
- [tests/unit/proxy/spend_tracking/test_spend_management_endpoints.py](tests/unit/proxy/spend_tracking/test_spend_management_endpoints.py)
- [tests/unit/proxy/spend_tracking/test_spend_query_optimization.py](tests/unit/proxy/spend_tracking/test_spend_query_optimization.py)
- [tests/unit/proxy/spend_tracking/test_spend_tracking_utils.py](tests/unit/proxy/spend_tracking/test_spend_tracking_utils.py)
- [tests/unit/proxy/test_proxy_server_endpoints_and_startup.py](tests/unit/proxy/test_proxy_server_endpoints_and_startup.py)
- [tests/unit/proxy/utils/proxy_logging/test_post_call_failure_hook.py](tests/unit/proxy/utils/proxy_logging/test_post_call_failure_hook.py)
- [tests/unit/proxy/vector_store_endpoints/test_vector_store_tenant_guard.py](tests/unit/proxy/vector_store_endpoints/test_vector_store_tenant_guard.py)
- [tests/unit/secret_managers/test_secret_managers_main.py](tests/unit/secret_managers/test_secret_managers_main.py)
- [tests/unit/test_internal_context.py](tests/unit/test_internal_context.py)

</details>



This page documents the virtual API key management system within the LiteLLM Proxy. Virtual keys (also referred to as verification tokens) control access to the proxy's LLM endpoints, enforce granular spend budgets and rate limits, and isolate client applications from underlying provider API credentials.

For team-level contexts, see [Team Management](#3.5.2). For user authorization rules, see [User and Organization Management](#3.5.3). For underlying database structures, see [Database Schema and Models](#3.5.4).

## Overview

The virtual key management subsystem handles the lifecycle of tokens used to authenticate and throttle requests against `litellm/proxy/proxy_server.py` [litellm/proxy/proxy_server.py:1-20819](). Core capabilities include:
- **Model and Route Access Control**: Restricting keys to specific models, model groups, or wildcard patterns [litellm/proxy/management_endpoints/key_management_endpoints.py:52-54]().
- **Multi-Level Budget Enforcement**: Setting hard limits (`max_budget`) and reset cycles (`budget_duration`) at the key level [litellm/proxy/management_endpoints/key_management_endpoints.py:116-117]().
- **Rate Limiting**: Throttling requests per minute (`rpm_limit`) and tokens per minute (`tpm_limit`) [litellm/proxy/management_endpoints/key_management_endpoints.py:32-35]().
- **Secure Hashing**: Storing SHA-256 hashes of tokens rather than plaintext credentials [litellm/proxy/_types.py:226-232]().
- **Key Rotation and Grace Periods**: Automated or manual rotation tracking via `_calculate_key_rotation_time` [litellm/proxy/management_endpoints/key_management_endpoints.py:163-175]().

Sources: [litellm/proxy/management_endpoints/key_management_endpoints.py:1-54](), [litellm/proxy/_types.py:226-232](), [litellm/proxy/proxy_server.py:1-20819]()

## Key Endpoints and Routing

Key operations are exposed as FastAPI routes implemented in `litellm/proxy/management_endpoints/key_management_endpoints.py`.

| Route Path | Method | Function Name | Purpose | Required Permission |
|------------|--------|---------------|---------|---------------------|
| `/key/generate` | POST | `generate_key_fn` | Generate a new virtual key | Proxy Admin / Team Admin |
| `/key/info` | GET | `get_key_info_fn` | Retrieve usage, spend, and configuration | Proxy Admin / Key Owner |
| `/key/update` | POST | `update_key_fn` | Modify limits, models, or metadata | Proxy Admin / Key Owner |
| `/key/delete` | POST | `delete_key_fn` | Archive a key and purge from cache | Proxy Admin / Key Owner |
| `/key/regenerate` | POST | `regenerate_key_fn` | Replace token secret while retaining metadata | Proxy Admin / Key Owner |
| `/key/list` | GET | `list_keys_fn` | List authorized keys | Proxy Admin / Filtered by User/Team |

Title: "Code Entity Map: Key Management API Gateway"
```mermaid
graph TD
    Client["ClientHTTPRequest"] --> Router["litellm/proxy/proxy_server.py"]
    Router --> GenRoute["litellm/proxy/management_endpoints/key_management_endpoints.py:generate_key_fn"]
    Router --> InfoRoute["litellm/proxy/management_endpoints/key_management_endpoints.py:get_key_info_fn"]
    Router --> DelRoute["litellm/proxy/management_endpoints/key_management_endpoints.py:delete_key_fn"]
    
    GenRoute --> Helper["generate_key_helper_fn"]
    Helper --> Repo["VerificationTokenRepository"]
    Repo --> DB["litellm/proxy/schema.prisma:LiteLLM_VerificationToken"]
```

Sources: [litellm/proxy/management_endpoints/key_management_endpoints.py:1-10](), [litellm/proxy/proxy_server.py:1-50]()

## Database Schema and Entities

Virtual keys correspond to the `LiteLLM_VerificationToken` model defined in `litellm/proxy/schema.prisma`. This model stores key-related metadata, including the hashed token, budget information, rate limits, and associations with users and teams.

Title: "Database Entity Space: Verification Token Relations"
```mermaid
erDiagram
    LiteLLM_VerificationToken {
        String token PK "SHA-256 Hashed Token"
        String key_name "Human-readable Name"
        Float spend "Accumulated Spend"
        Float max_budget "Spending Ceiling"
        String budget_duration "Reset Period"
        BigInt tpm_limit "Tokens Per Minute"
        BigInt rpm_limit "Requests Per Minute"
        String user_id FK "Owner User"
        String team_id FK "Associated Team"
        DateTime key_rotation_at "Next rotation timestamp"
        String key_alias "Alias for rotation"
        Boolean is_expired "Key expiration status"
        Boolean is_deleted "Key deletion status"
        DateTime expires_at "Absolute expiration timestamp"
    }
    
    LiteLLM_UserTable {
        String user_id PK
        String user_role
    }
    
    LiteLLM_TeamTable {
        String team_id PK
    }
    
    LiteLLM_VerificationToken }o--|| LiteLLM_UserTable : "user_id"
    LiteLLM_VerificationToken }o--|| LiteLLM_TeamTable : "team_id"
```

Sources: [litellm/proxy/schema.prisma:227-285](), [litellm/proxy/management_endpoints/key_management_endpoints.py:50-60]()

## Key Generation Flow and Event Hooks

The key generation process runs through several validation, hashing, and persistence layers, subsequently triggering asynchronous event hooks managed by `KeyManagementEventHooks`.

Title: "Sequence Flow: Key Generation Execution"
```mermaid
sequenceDiagram
    participant Client
    participant API as "key_management_endpoints.py:generate_key_fn"
    participant RBAC as "auth_checks.py:check_org_admin_can_generate_keys"
    participant Helper as "key_management_endpoints.py:generate_key_helper_fn"
    participant AuthUtils as "auth_utils.py:hash_token"
    participant Hooks as "key_management_event_hooks.py:KeyManagementEventHooks"
    participant Repo as "VerificationTokenRepository"

    Client->>API: POST /key/generate
    API->>RBAC: check_org_admin_can_generate_keys(user_api_key_auth)
    RBAC-->>API: Authorized
    API->>Helper: generate_key_helper_fn(data)
    Note over Helper: Generate plaintext token via secrets.token_urlsafe()
    Helper->>AuthUtils: hash_token(plaintext_token)
    AuthUtils-->>Helper: Returns SHA256 hash
    Helper->>Repo: create(hashed_token, metadata)
    Helper->>Hooks: async_key_generated_hook(data, response, user_api_key_dict)
    Note over Hooks: Sends invite email & stores virtual key in secret manager
    Helper-->>API: Return generated plaintext key and metadata
    API-->>Client: 200 OK (key, token_id, expires_at)
```

### Implementation Rules
1. **Plaintext Exclusion**: Plaintext keys are returned to the caller exactly once upon generation. `litellm/proxy/_types.py` ensures only the SHA-256 hash is persisted in `LiteLLM_VerificationToken` [litellm/proxy/_types.py:226-232]().
2. **Custom Keys**: If a custom token string is passed, `_check_custom_key_allowed` checks whether `disable_custom_api_keys` is configured [litellm/proxy/management_endpoints/key_management_endpoints.py:135-147]().
3. **Event Hooks**: `KeyManagementEventHooks.async_key_generated_hook` handles asynchronous post-generation tasks such as audit log creation (`create_audit_log_for_update`), invite email delivery, and secret manager synchronization (`_store_virtual_key_in_secret_manager`) [litellm/proxy/hooks/key_management_event_hooks.py:43-103]().

Sources: [litellm/proxy/management_endpoints/key_management_endpoints.py:135-510](), [litellm/proxy/_types.py:226-232](), [litellm/proxy/hooks/key_management_event_hooks.py:43-103]()

## Key Lifecycle, Rotation, and Grace Periods

LiteLLM supports automated key rotation schedules and grace periods to prevent service disruption during credential renewal.

- **Rotation Interval Parsing**: `_calculate_key_rotation_time` evaluates interval strings (e.g., `30d`, `12h`) to compute `key_rotation_at` timestamps [litellm/proxy/management_endpoints/key_management_endpoints.py:163-175]().
- **Alias Stability**: `_set_key_rotation_fields` requires a stable `key_alias` when rotation is active to maintain continuity across regenerated secrets [litellm/proxy/management_endpoints/key_management_endpoints.py:178-206]().
- **Regeneration**: `regenerate_key_fn` invalidates or moves old tokens into deprecated tracking tables depending on grace period parameters [litellm/proxy/management_endpoints/key_management_endpoints.py:1707-1750](). The `grace_period_seconds` parameter allows the old key to remain active for a specified duration after regeneration, preventing immediate service interruption for clients still using the old key.

Sources: [litellm/proxy/management_endpoints/key_management_endpoints.py:163-206](), [litellm/proxy/management_endpoints/key_management_endpoints.py:1707-1750]()

## Key Deletion and Archival

When a virtual key is deleted via `delete_key_fn`:
1. **Authorization Check**: Caller permissions are validated against the key owner or team admin role [litellm/proxy/management_endpoints/key_management_endpoints.py:1408-1420]().
2. **Archival**: The token record is marked as `is_deleted=True` in the `LiteLLM_VerificationToken` table [litellm/proxy/schema.prisma](). This allows for audit tracking and potential recovery, rather than a hard delete.
3. **Cache Eviction**: `_delete_cache_key_object` immediately invalidates the entry in `UserApiKeyCache`, ensuring revoked keys fail authentication checks instantly [litellm/proxy/auth/auth_checks.py:40-41]().

Sources: [litellm/proxy/management_endpoints/key_management_endpoints.py:121-1455](), [litellm/proxy/auth/auth_checks.py:40-41](), [litellm/proxy/schema.prisma]()

---


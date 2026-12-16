<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Key and Team Management UI · fetched 2026-11-19 -->

# Key and Team Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/integrations/otel/model/spans.py](litellm/integrations/otel/model/spans.py)
- [litellm/proxy/_experimental/out/404.html](litellm/proxy/_experimental/out/404.html)
- [litellm/proxy/_experimental/out/index.html](litellm/proxy/_experimental/out/index.html)
- [litellm/proxy/_experimental/out/index.txt](litellm/proxy/_experimental/out/index.txt)
- [litellm/proxy/hooks/proxy_track_cost_callback.py](litellm/proxy/hooks/proxy_track_cost_callback.py)
- [litellm/proxy/management_endpoints/internal_user_endpoints.py](litellm/proxy/management_endpoints/internal_user_endpoints.py)
- [litellm/proxy/management_endpoints/key_management_endpoints.py](litellm/proxy/management_endpoints/key_management_endpoints.py)
- [litellm/proxy/management_endpoints/team_endpoints.py](litellm/proxy/management_endpoints/team_endpoints.py)
- [litellm/proxy/spend_tracking/spend_log_api_key_scope.py](litellm/proxy/spend_tracking/spend_log_api_key_scope.py)
- [litellm/proxy/spend_tracking/spend_management_endpoints.py](litellm/proxy/spend_tracking/spend_management_endpoints.py)
- [litellm/proxy/spend_tracking/spend_tracking_utils.py](litellm/proxy/spend_tracking/spend_tracking_utils.py)
- [tests/integration/providers/test_vertex_passthrough_wire.py](tests/integration/providers/test_vertex_passthrough_wire.py)
- [tests/unit/proxy/hooks/test_proxy_track_cost_callback.py](tests/unit/proxy/hooks/test_proxy_track_cost_callback.py)
- [tests/unit/proxy/management_endpoints/test_key_management_endpoints.py](tests/unit/proxy/management_endpoints/test_key_management_endpoints.py)
- [tests/unit/proxy/management_endpoints/test_team_endpoints.py](tests/unit/proxy/management_endpoints/test_team_endpoints.py)
- [tests/unit/proxy/pass_through_endpoints/test_llm_passthrough_endpoints.py](tests/unit/proxy/pass_through_endpoints/test_llm_passthrough_endpoints.py)
- [tests/unit/proxy/pass_through_endpoints/test_vertex_passthrough_load_balancing.py](tests/unit/proxy/pass_through_endpoints/test_vertex_passthrough_load_balancing.py)
- [tests/unit/proxy/proxy_server/test_proxy_config.py](tests/unit/proxy/proxy_server/test_proxy_config.py)
- [tests/unit/proxy/spend_tracking/test_spend_management_endpoints.py](tests/unit/proxy/spend_tracking/test_spend_management_endpoints.py)
- [tests/unit/proxy/spend_tracking/test_spend_query_optimization.py](tests/unit/proxy/spend_tracking/test_spend_query_optimization.py)
- [tests/unit/proxy/spend_tracking/test_spend_tracking_utils.py](tests/unit/proxy/spend_tracking/test_spend_tracking_utils.py)
- [tests/unit/proxy/test_proxy_server_endpoints_and_startup.py](tests/unit/proxy/test_proxy_server_endpoints_and_startup.py)
- [tests/unit/proxy/utils/proxy_logging/test_post_call_failure_hook.py](tests/unit/proxy/utils/proxy_logging/test_post_call_failure_hook.py)
- [tests/unit/proxy/vector_store_endpoints/test_vector_store_tenant_guard.py](tests/unit/proxy/vector_store_endpoints/test_vector_store_tenant_guard.py)

</details>



## Purpose and Scope

This document details the architecture, data flow, and implementation of the Admin Dashboard's Key and Team Management UI in LiteLLM. The interface provides administrative controls for generating, viewing, updating, and revoking virtual API keys, organizing multi-tenant team access structures, enforcing model access constraints, managing wildcard model expansions, and tracking usage budgets.

---

## Architecture Overview & Component Structure

The key and team management interface is built using Next.js, React components, and Tailwind CSS. It communicates with backend FastAPI management endpoints exposed under `/key/...`, `/team/...`, and `/user/...`.

**Title:** Key and Team Management Architecture & Code Entity Mapping

```mermaid
graph TB
    subgraph "UI Component Space"
        VKTable["VirtualKeysTable<br/>VirtualKeysTable.tsx"]
        KeyInfo["KeyInfoView<br/>key_info_view.tsx"]
        TeamInfo["TeamInfoView<br/>TeamInfo.tsx"]
        CreateKey["CreateKeyModal<br/>create_key_button.tsx"]
    end

    subgraph "FastAPI Management Endpoints"
        GenKey["POST /key/generate<br/>litellm/proxy/management_endpoints/key_management_endpoints.py"]
        ListKey["GET /key/info<br/>list_key_helper"]
        NewTeam["POST /team/new<br/>new_team"]
        UpTeam["POST /team/update<br/>update_team"]
    end

    subgraph "Persistence Layer"
        TokenRepo["VerificationTokenRepository<br/>litellm/repositories/verification_token_repository.py"]
        TeamRepo["TeamRepository<br/>litellm/repositories/team_repository.py"]
        PrismaDB["PrismaClient<br/>LiteLLM_VerificationToken & LiteLLM_TeamTable"]
    end

    VKTable -->|"Requests List"| ListKey
    KeyInfo -->|"Updates Key"| GenKey
    CreateKey -->|"Generates Key"| GenKey
    TeamInfo -->|"Creates/Updates Team"| NewTeam
    TeamInfo -->|"Updates Team"| UpTeam

    ListKey --> TokenRepo
    GenKey --> TokenRepo
    NewTeam --> TeamRepo
    UpTeam --> TeamRepo

    TokenRepo --> PrismaDB
    TeamRepo --> PrismaDB
```

Sources: [litellm/proxy/management_endpoints/key_management_endpoints.py:1-156](), [litellm/proxy/management_endpoints/team_endpoints.py:1-185](), [tests/unit/proxy/management_endpoints/test_key_management_endpoints.py:124-154]()

---

## Virtual Keys Management

Virtual keys serve as the primary access control mechanism for the LiteLLM proxy. Each virtual key can enforce unique budgets, token-per-minute (TPM) limits, request-per-minute (RPM) limits, model access lists, and team associations.

### Key Data Structure & Backend Validation

Virtual keys are backed by verification tokens stored in `LiteLLM_VerificationToken`. When keys are generated or updated via the management plane, strict validations run on budgets, metadata, and project bindings.

**Title:** Virtual Key Management Data Flow

```mermaid
graph LR
    Req["API Request<br/>GenerateKeyRequest"] --> Val["_effective_key_for_generate<br/>key_management_endpoints.py"]
    Val --> Chk["_check_team_key_limits<br/>_enforce_custom_key_policy"]
    Chk --> Hash["hash_token<br/>_hash_token_if_needed"]
    Hash --> DB["VerificationTokenRepository<br/>prisma_client.db.litellm_verificationtoken"]
```

Sources: [litellm/proxy/management_endpoints/key_management_endpoints.py:61-110](), [tests/unit/proxy/management_endpoints/test_key_management_endpoints.py:61-110]()

- **Server-Side Operations**: Key listing operations use pagination parameters (`page`, `size`) and filtering criteria via `list_key_helper`, ensuring keys associated with unauthorized teams or dashboard views are correctly filtered out [tests/unit/proxy/management_endpoints/test_key_management_endpoints.py:124-154]().
- **Wildcard Model Expansion**: The UI and backend support model wildcard patterns (e.g., `openai/*`), allowing virtual keys to inherit access to newly added deployments dynamically without requiring key re-issuance.

Sources: [tests/unit/proxy/management_endpoints/test_key_management_endpoints.py:124-203]()

---

## Team Management & Multi-Tenancy

Teams group users and pool shared resource budgets. The team management interface provides capabilities for configuring team restrictions, assigning member roles, and managing team-scoped virtual keys.

### Team Endpoints and Database Transactions

Team operations are handled via `team_endpoints.py`, which coordinates multi-table transactions (such as team creation and member associations) using Prisma database clients.

**Title:** Team Creation and Membership Data Flow

```mermaid
graph TB
    ClientReq["POST /team/new<br/>NewTeamRequest"] --> TeamNew["new_team<br/>litellm/proxy/management_endpoints/team_endpoints.py"]
    TeamNew --> Tx["prisma_client.tx()<br/>_wire_team_create_tx"]
    Tx --> TeamRepo["TeamRepository.table.create<br/>LiteLLM_TeamTable"]
    Tx --> MemberAdd["_validate_and_populate_member_user_info<br/>LiteLLM_TeamMembership"]
    TeamRepo --> DB[(Prisma Database)]
    MemberAdd --> DB
```

Sources: [litellm/proxy/management_endpoints/team_endpoints.py:1-185](), [tests/unit/proxy/management_endpoints/test_team_endpoints.py:159-171]()

- **Team Settings**: Admins can configure team-level `tpm_limit`, `rpm_limit`, and `max_budget` [litellm/proxy/management_endpoints/team_endpoints.py:49-102]().
- **Permissions and Roles**: Members within a team are assigned roles like `admin` or `user`, checked via helper functions such as `is_team_admin` [litellm/proxy/management_endpoints/team_endpoints.py:156]().

Sources: [litellm/proxy/management_endpoints/team_endpoints.py:1-185](), [tests/unit/proxy/management_endpoints/test_team_endpoints.py:1-102]()

---

## Key Lifecycle, Rotation, and Budget Controls

The UI and underlying management plane support comprehensive key lifecycle operations:

- **Auto-Rotation**: Keys support rotation intervals (e.g., `30d`), managed through rotation metadata fields [litellm/proxy/management_endpoints/key_management_endpoints.py:1-156]().
- **Spend Reset**: Administrative users can reset key spend counters via `reset_key_spend_fn`, which interacts with Redis spend counters and database ledgers [litellm/proxy/management_endpoints/key_management_endpoints.py:96]().
- **Regeneration**: `_execute_virtual_key_regeneration` rotates the underlying secret token while preserving team bindings, budgets, and associated metadata [litellm/proxy/management_endpoints/key_management_endpoints.py:73]().

Sources: [litellm/proxy/management_endpoints/key_management_endpoints.py:61-110](), [tests/unit/proxy/management_endpoints/test_key_management_endpoints.py:61-110]()

---


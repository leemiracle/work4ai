<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Team Management · fetched 2026-11-19 -->

# Team Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/integrations/otel/model/spans.py](litellm/integrations/otel/model/spans.py)
- [litellm/proxy/hooks/proxy_track_cost_callback.py](litellm/proxy/hooks/proxy_track_cost_callback.py)
- [litellm/proxy/management_endpoints/common_utils.py](litellm/proxy/management_endpoints/common_utils.py)
- [litellm/proxy/management_endpoints/internal_user_endpoints.py](litellm/proxy/management_endpoints/internal_user_endpoints.py)
- [litellm/proxy/management_endpoints/key_management_endpoints.py](litellm/proxy/management_endpoints/key_management_endpoints.py)
- [litellm/proxy/management_endpoints/management_v1/teams.py](litellm/proxy/management_endpoints/management_v1/teams.py)
- [litellm/proxy/management_endpoints/team_endpoints.py](litellm/proxy/management_endpoints/team_endpoints.py)
- [litellm/proxy/management_helpers/bulk_team_member_budgets.py](litellm/proxy/management_helpers/bulk_team_member_budgets.py)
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

This page explains the team management subsystem in LiteLLM Proxy, covering team creation (`/team/new`), member management (`/team/member_add`, `/team/member_update`), team-level budgets, rate limits, model-level caps (`model_max_budget`), and team-based access control. Teams are organizational units that aggregate spend tracking, rate limits, and permissions across multiple API keys and users.

For individual API key operations, see [API Key Management](3.5.1). For user and organization-level management, see [User and Organization Management](3.5.3). For underlying database schema, see [Database Schema and Models](3.5.4).

Sources: [litellm/proxy/management_endpoints/common_utils.py:77-128](), [litellm/proxy/management_endpoints/team_endpoints.py:1-100]()

## Team System Overview

Teams in LiteLLM serve as containers for organizing users and API keys with shared budgets, model access, and spend tracking. The team subsystem supports:

- **Hierarchical multi-tenancy**: Teams can belong to organizations via `LiteLLM_OrganizationTable`.
- **Aggregated spend tracking**: All keys associated with a team contribute to team-level spend.
- **Budget enforcement**: Teams support max budgets, TPM/RPM limits, and `model_max_budget` configurations [litellm/proxy/management_endpoints/common_utils.py:77-128]().
- **Model access control**: Teams restrict which models their keys can access via the `models` list.
- **Member management**: Teams contain users with role-based permissions (`admin`, `member`) managed via `TeamMemberTab` and `MemberTable`.

### Team Structure Diagram

The following diagram bridges the natural language concepts of "Team Containers", "Team Budgets", and "Team Members" to internal LiteLLM Proxy code entities (`LiteLLM_TeamTable`, `LiteLLM_BudgetTable`, `LiteLLM_TeamMembership`, `LiteLLM_VerificationToken`).

**Title: Team Entity to Code Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space (Prisma Models)"
        Team["LiteLLM_TeamTable<br/>team_id, team_alias, organization_id"]
        TeamBudget["LiteLLM_BudgetTable<br/>max_budget, tpm_limit, rpm_limit"]
        TeamMembers["LiteLLM_TeamMembership<br/>user_id, team_id, role"]
        TeamKeys["LiteLLM_VerificationToken<br/>team_id (Foreign Key)"]
    end

    subgraph "Natural Language Space"
        ConceptTeam["Team Container"]
        ConceptLimits["Budgetary Limits"]
        ConceptUser["Team Member"]
        ConceptKey["API Key"]
    end

    ConceptTeam -.-> Team
    ConceptLimits -.-> TeamBudget
    ConceptUser -.-> TeamMembers
    ConceptKey -.-> TeamKeys

    Team -- "references" --> TeamBudget
    TeamMembers -- "belongs to" --> Team
    TeamKeys -- "belongs to" --> Team
```
Sources: [litellm/proxy/management_endpoints/common_utils.py:77-128](), [litellm/proxy/management_endpoints/team_endpoints.py:49-102]()

**Team Entity Components**

| Component | Code Entity / Class | Purpose |
|-----------|---------------------|---------|
| Team | `LiteLLM_TeamTable` | Core team entity managed via `TeamRepository` |
| Team Budget | `LiteLLM_BudgetTable` | Budget limits (`max_budget`, `tpm_limit`, `rpm_limit`) managed via `BudgetRepository` |
| Team Membership | `LiteLLM_TeamMembership` | Links users to teams with roles and custom member budgets |
| Team Keys | `LiteLLM_VerificationToken` | API keys associated with a specific `team_id` |

Sources: [litellm/proxy/management_endpoints/common_utils.py:77-128](), [litellm/proxy/management_endpoints/team_endpoints.py:49-102]()

## Team Creation and Configuration

Teams are created and configured via management endpoints (`new_team`, `update_team` in `litellm/proxy/management_endpoints/team_endpoints.py`). When a team is created or updated, administrative rules and budget constraints are validated.

### Validation and Constraints

The function `validate_team_model_max_budget` [litellm/proxy/management_endpoints/common_utils.py:81-128]() validates team-level model budgets. It ensures that setting `model_max_budget` is restricted to premium users and that budgets contain valid finite numbers and budget durations [litellm/proxy/management_endpoints/common_utils.py:81-128]().

**Title: Team Model Budget Validation Flow**
```mermaid
sequenceDiagram
    participant Client
    participant API as "Team Management Endpoint"
    participant Validator as "validate_team_model_max_budget()"
    participant DB as "Prisma Client / DB"

    Client->>API: "POST /team/new or /team/update"
    API->>Validator: "validate_team_model_max_budget(model_max_budget, premium_user)"
    
    alt "Not premium user"
        Validator-->>API: "Raise HTTP 403 (Enterprise Feature)"
        API-->>Client: "Error Response"
    else "Invalid budget or duration"
        Validator-->>API: "Raise HTTP 400 (Bad Request)"
        API-->>Client: "Error Response"
    else "Valid parameters"
        Validator-->>API: "Validation passed"
        API->>DB: "Persist Team / Budget Table"
        DB-->>API: "Success"
        API-->>Client: "Team Response Object"
    end
```
Sources: [litellm/proxy/management_endpoints/common_utils.py:81-128](), [litellm/proxy/management_endpoints/team_endpoints.py:1-100]()

## Team Membership Management

Teams contain members with specific roles (`admin`, `member`) and individual membership configurations handled through endpoints like `team_member_add`, `team_member_update`, and `team_member_delete` in `litellm/proxy/management_endpoints/team_endpoints.py`.

### Membership Control Flow

Each team member row associates a `user_id` with a `team_id` via `LiteLLM_TeamMembership`, tracking role hierarchies (`LitellmUserRoles`) and effective member budgets [litellm/proxy/management_endpoints/team_endpoints.py:49-121]().

**Title: Team Member Management Architecture**
```mermaid
graph TB
    subgraph "Code Entity Space (Management Endpoints & Models)"
        TeamEndpoint["team_endpoints.py<br/>team_member_add / update"]
        AuthChecks["auth_checks.py<br/>get_team_membership / resolve_effective_team_member_budget"]
        MembershipModel["LiteLLM_TeamMembership<br/>user_id, team_id, role"]
        BudgetTable["LiteLLM_BudgetTable<br/>max_budget"]
    end

    subgraph "Natural Language Space"
        RequestAdd["Add Member Request"]
        RoleCheck["Role & Permission Check"]
        Persistence["Database Persistence"]
    end

    RequestAdd --> TeamEndpoint
    TeamEndpoint --> AuthChecks
    AuthChecks --> MembershipModel
    MembershipModel --> BudgetTable
```
Sources: [litellm/proxy/management_endpoints/team_endpoints.py:49-121](), [litellm/proxy/auth/auth_checks.py:107-121]()

## Team Budgets, Limits, and Model Access

Teams enforce resource controls across all associated API keys and members:

1. **Max Budget (`max_budget`)**: Combined cumulative spend limit for the team over a given `budget_duration` (e.g. `"1d"`, `"30d"`), validated via `validate_budget_duration` [litellm/proxy/management_endpoints/common_utils.py:28-43]().
2. **Model-Specific Max Budgets (`model_max_budget`)**: Enterprise-tier feature allowing specific budget caps per model name (`Mapping[str, BudgetConfig]`), validated via `validate_team_model_max_budget` [litellm/proxy/management_endpoints/common_utils.py:81-128]().
3. **Rate Limits (`tpm_limit`, `rpm_limit`)**: Tokens-per-minute and requests-per-minute throttles enforced across all team keys [litellm/proxy/management_endpoints/common_utils.py:118-127](). Note that per-model rate limits (`tpm_limit`/`rpm_limit` inside `model_max_budget`) are rejected at the team level and must be set on individual keys [litellm/proxy/management_endpoints/common_utils.py:118-127]().
4. **Model Access Allowlist (`models`)**: Restricts keys in the team to a subset of proxy models or wildcards.

Sources: [litellm/proxy/management_endpoints/common_utils.py:28-127]()

## Team-Based Access Control and Editing

Team settings can be edited by Proxy Admins or, when authorized, Team Admins (`is_team_admin` check in `litellm/proxy/management/teams/authz.py`) [litellm/proxy/management/teams/authz.py:1-61]().

### Team Admin Permissions and Authorization

Authorization functions like `is_team_admin` and role definitions in `litellm/proxy/management/teams/authz.py` determine whether team admins can update specific team attributes or issue member keys.

Sources: [litellm/proxy/management/teams/authz.py:1-61](), [litellm/proxy/management_endpoints/team_endpoints.py:156-157]()

---


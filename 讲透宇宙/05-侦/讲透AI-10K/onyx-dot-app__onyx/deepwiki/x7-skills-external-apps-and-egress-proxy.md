<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · extra page Skills, External Apps and Egress Proxy · fetched 2026-11-19 -->

# Skills, External Apps and Egress Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/feature-map/components/craft-external-apps.md](.agents/feature-map/components/craft-external-apps.md)
- [backend/alembic/versions/4d8453213439_add_skill_installation_policies.py](backend/alembic/versions/4d8453213439_add_skill_installation_policies.py)
- [backend/alembic/versions/c5d9662b3c50_seed_craft_documentation_built_in_skill.py](backend/alembic/versions/c5d9662b3c50_seed_craft_documentation_built_in_skill.py)
- [backend/onyx/db/external_app.py](backend/onyx/db/external_app.py)
- [backend/onyx/db/skill.py](backend/onyx/db/skill.py)
- [backend/onyx/external_apps/providers/actions.py](backend/onyx/external_apps/providers/actions.py)
- [backend/onyx/external_apps/providers/base.py](backend/onyx/external_apps/providers/base.py)
- [backend/onyx/external_apps/providers/github.py](backend/onyx/external_apps/providers/github.py)
- [backend/onyx/external_apps/providers/gmail.py](backend/onyx/external_apps/providers/gmail.py)
- [backend/onyx/external_apps/providers/google_base.py](backend/onyx/external_apps/providers/google_base.py)
- [backend/onyx/external_apps/providers/google_calendar.py](backend/onyx/external_apps/providers/google_calendar.py)
- [backend/onyx/external_apps/providers/google_drive.py](backend/onyx/external_apps/providers/google_drive.py)
- [backend/onyx/external_apps/providers/hubspot.py](backend/onyx/external_apps/providers/hubspot.py)
- [backend/onyx/external_apps/providers/linear.py](backend/onyx/external_apps/providers/linear.py)
- [backend/onyx/external_apps/providers/notion.py](backend/onyx/external_apps/providers/notion.py)
- [backend/onyx/external_apps/providers/registry.py](backend/onyx/external_apps/providers/registry.py)
- [backend/onyx/external_apps/providers/slack.py](backend/onyx/external_apps/providers/slack.py)
- [backend/onyx/sandbox_proxy/addons/gate.py](backend/onyx/sandbox_proxy/addons/gate.py)
- [backend/onyx/sandbox_proxy/credential_injection.py](backend/onyx/sandbox_proxy/credential_injection.py)
- [backend/onyx/sandbox_proxy/destination_policy.py](backend/onyx/sandbox_proxy/destination_policy.py)
- [backend/onyx/sandbox_proxy/errors.py](backend/onyx/sandbox_proxy/errors.py)
- [backend/onyx/sandbox_proxy/logging_utils.py](backend/onyx/sandbox_proxy/logging_utils.py)
- [backend/onyx/sandbox_proxy/models.py](backend/onyx/sandbox_proxy/models.py)
- [backend/onyx/sandbox_proxy/resolvers/external_app.py](backend/onyx/sandbox_proxy/resolvers/external_app.py)
- [backend/onyx/sandbox_proxy/resolvers/onyx_pat.py](backend/onyx/sandbox_proxy/resolvers/onyx_pat.py)
- [backend/onyx/sandbox_proxy/server.py](backend/onyx/sandbox_proxy/server.py)
- [backend/onyx/server/features/build/external_apps/api.py](backend/onyx/server/features/build/external_apps/api.py)
- [backend/onyx/server/features/build/external_apps/models.py](backend/onyx/server/features/build/external_apps/models.py)
- [backend/onyx/server/features/build/external_apps/oauth.py](backend/onyx/server/features/build/external_apps/oauth.py)
- [backend/onyx/server/features/build/sandbox/user_library.py](backend/onyx/server/features/build/sandbox/user_library.py)
- [backend/onyx/server/features/skill/api.py](backend/onyx/server/features/skill/api.py)
- [backend/onyx/server/features/skill/models.py](backend/onyx/server/features/skill/models.py)
- [backend/onyx/server/features/skill/response_helpers.py](backend/onyx/server/features/skill/response_helpers.py)
- [backend/onyx/skills/built_in.py](backend/onyx/skills/built_in.py)
- [backend/onyx/skills/builtin/craft-documentation/SKILL.md](backend/onyx/skills/builtin/craft-documentation/SKILL.md)
- [backend/onyx/skills/builtin/hubspot/SKILL.md.template](backend/onyx/skills/builtin/hubspot/SKILL.md.template)
- [backend/onyx/skills/builtin/hubspot/hubspot_api.py](backend/onyx/skills/builtin/hubspot/hubspot_api.py)
- [backend/onyx/skills/builtin/slack/SKILL.md.template](backend/onyx/skills/builtin/slack/SKILL.md.template)
- [backend/onyx/skills/builtin/slack/slack_api.py](backend/onyx/skills/builtin/slack/slack_api.py)
- [backend/onyx/skills/push.py](backend/onyx/skills/push.py)
- [backend/scripts/env_inventory_baseline.txt](backend/scripts/env_inventory_baseline.txt)
- [backend/tests/common/craft/skill_table_isolation.py](backend/tests/common/craft/skill_table_isolation.py)
- [backend/tests/external_dependency_unit/craft/db_helpers.py](backend/tests/external_dependency_unit/craft/db_helpers.py)
- [backend/tests/external_dependency_unit/craft/test_built_in_skill_seeding.py](backend/tests/external_dependency_unit/craft/test_built_in_skill_seeding.py)
- [backend/tests/external_dependency_unit/craft/test_custom_external_app_create.py](backend/tests/external_dependency_unit/craft/test_custom_external_app_create.py)
- [backend/tests/external_dependency_unit/craft/test_external_app_admin_update.py](backend/tests/external_dependency_unit/craft/test_external_app_admin_update.py)
- [backend/tests/external_dependency_unit/craft/test_external_app_sandbox_push.py](backend/tests/external_dependency_unit/craft/test_external_app_sandbox_push.py)
- [backend/tests/external_dependency_unit/craft/test_external_app_skill_associations.py](backend/tests/external_dependency_unit/craft/test_external_app_skill_associations.py)
- [backend/tests/external_dependency_unit/craft/test_external_app_skill_visibility.py](backend/tests/external_dependency_unit/craft/test_external_app_skill_visibility.py)
- [backend/tests/external_dependency_unit/craft/test_granted_scopes_persistence.py](backend/tests/external_dependency_unit/craft/test_granted_scopes_persistence.py)
- [backend/tests/external_dependency_unit/craft/test_skill_affected_users.py](backend/tests/external_dependency_unit/craft/test_skill_affected_users.py)
- [backend/tests/external_dependency_unit/craft/test_skill_api_access.py](backend/tests/external_dependency_unit/craft/test_skill_api_access.py)
- [backend/tests/external_dependency_unit/craft/test_skill_db_mutations.py](backend/tests/external_dependency_unit/craft/test_skill_db_mutations.py)
- [backend/tests/external_dependency_unit/craft/test_skill_ownership_transfer.py](backend/tests/external_dependency_unit/craft/test_skill_ownership_transfer.py)
- [backend/tests/external_dependency_unit/craft/test_skill_push_fault.py](backend/tests/external_dependency_unit/craft/test_skill_push_fault.py)
- [backend/tests/external_dependency_unit/craft/test_skill_visibility.py](backend/tests/external_dependency_unit/craft/test_skill_visibility.py)
- [backend/tests/external_dependency_unit/craft/test_user_library_fileset.py](backend/tests/external_dependency_unit/craft/test_user_library_fileset.py)
- [backend/tests/external_dependency_unit/sandbox_proxy/test_gate_claim_arbiter.py](backend/tests/external_dependency_unit/sandbox_proxy/test_gate_claim_arbiter.py)
- [backend/tests/external_dependency_unit/sandbox_proxy/test_onyx_pat_resolver.py](backend/tests/external_dependency_unit/sandbox_proxy/test_onyx_pat_resolver.py)
- [backend/tests/integration/common_utils/managers/external_app.py](backend/tests/integration/common_utils/managers/external_app.py)
- [backend/tests/integration/common_utils/managers/skill.py](backend/tests/integration/common_utils/managers/skill.py)
- [backend/tests/integration/tests/craft/k8s/test_approval_gate.py](backend/tests/integration/tests/craft/k8s/test_approval_gate.py)
- [backend/tests/integration/tests/craft/k8s/test_skill_push.py](backend/tests/integration/tests/craft/k8s/test_skill_push.py)
- [backend/tests/integration/tests/external_apps/test_external_app_action_policies.py](backend/tests/integration/tests/external_apps/test_external_app_action_policies.py)
- [backend/tests/integration/tests/external_apps/test_external_apps.py](backend/tests/integration/tests/external_apps/test_external_apps.py)
- [backend/tests/integration/tests/skills/test_skills_admin.py](backend/tests/integration/tests/skills/test_skills_admin.py)
- [backend/tests/integration/tests/skills/test_skills_management.py](backend/tests/integration/tests/skills/test_skills_management.py)
- [backend/tests/integration/tests/skills/test_skills_personal.py](backend/tests/integration/tests/skills/test_skills_personal.py)
- [backend/tests/integration/tests/skills/test_skills_user.py](backend/tests/integration/tests/skills/test_skills_user.py)
- [backend/tests/unit/external_apps/test_action_policy_defaults.py](backend/tests/unit/external_apps/test_action_policy_defaults.py)
- [backend/tests/unit/external_apps/test_gmail_catalog.py](backend/tests/unit/external_apps/test_gmail_catalog.py)
- [backend/tests/unit/external_apps/test_google_cloud_scopes.py](backend/tests/unit/external_apps/test_google_cloud_scopes.py)
- [backend/tests/unit/external_apps/test_google_drive_provider.py](backend/tests/unit/external_apps/test_google_drive_provider.py)
- [backend/tests/unit/external_apps/test_hubspot_catalog.py](backend/tests/unit/external_apps/test_hubspot_catalog.py)
- [backend/tests/unit/external_apps/test_hubspot_provider.py](backend/tests/unit/external_apps/test_hubspot_provider.py)
- [backend/tests/unit/external_apps/test_oauth_flow.py](backend/tests/unit/external_apps/test_oauth_flow.py)
- [backend/tests/unit/external_apps/test_provider_granted_scopes.py](backend/tests/unit/external_apps/test_provider_granted_scopes.py)
- [backend/tests/unit/external_apps/test_slack_catalog.py](backend/tests/unit/external_apps/test_slack_catalog.py)
- [backend/tests/unit/onyx/skills/test_skill_patch_unset_sentinel.py](backend/tests/unit/onyx/skills/test_skill_patch_unset_sentinel.py)
- [backend/tests/unit/sandbox_proxy/conftest.py](backend/tests/unit/sandbox_proxy/conftest.py)
- [backend/tests/unit/sandbox_proxy/test_credential_injection.py](backend/tests/unit/sandbox_proxy/test_credential_injection.py)
- [backend/tests/unit/sandbox_proxy/test_destination_connections.py](backend/tests/unit/sandbox_proxy/test_destination_connections.py)
- [backend/tests/unit/sandbox_proxy/test_destination_policy.py](backend/tests/unit/sandbox_proxy/test_destination_policy.py)
- [backend/tests/unit/sandbox_proxy/test_destination_tls.py](backend/tests/unit/sandbox_proxy/test_destination_tls.py)
- [backend/tests/unit/sandbox_proxy/test_external_app_resolver.py](backend/tests/unit/sandbox_proxy/test_external_app_resolver.py)
- [backend/tests/unit/sandbox_proxy/test_gate.py](backend/tests/unit/sandbox_proxy/test_gate.py)
- [backend/tests/unit/sandbox_proxy/test_healthz.py](backend/tests/unit/sandbox_proxy/test_healthz.py)
- [backend/tests/unit/sandbox_proxy/test_identity.py](backend/tests/unit/sandbox_proxy/test_identity.py)
- [backend/tests/unit/sandbox_proxy/test_onyx_pat_resolver.py](backend/tests/unit/sandbox_proxy/test_onyx_pat_resolver.py)
- [backend/tests/unit/sandbox_proxy/test_response_streaming.py](backend/tests/unit/sandbox_proxy/test_response_streaming.py)
- [web/src/app/craft/services/externalAppsService.ts](web/src/app/craft/services/externalAppsService.ts)
- [web/src/app/craft/v1/apps/admin/CreateCustomAppModal.tsx](web/src/app/craft/v1/apps/admin/CreateCustomAppModal.tsx)
- [web/src/app/craft/v1/apps/admin/ExternalAppSkillsStepModal.tsx](web/src/app/craft/v1/apps/admin/ExternalAppSkillsStepModal.tsx)
- [web/src/app/craft/v1/apps/registry.ts](web/src/app/craft/v1/apps/registry.ts)

</details>



## Purpose and Scope

This document covers the technical architecture of Onyx's agent execution subsystems focusing on:

- Skill bundling, validation, and sandbox synchronization.
- External applications catalog, credential templates, and action policies (`ALWAYS`, `ASK`, `DENY`).
- The mitmproxy-based sandbox egress proxy (`GateAddon`) that enforces network lockdown, action policies, and injects credentials into outgoing sandbox requests.

The goal is to explain the implementation details, data flow, and key classes/functions enabling secure, policy-driven interaction between sandbox agents and external applications.

---

## 1. Skills Bundling, Storage, and Sandbox Pushing

Skills are AI agent instruction sets packaged as bundles containing instructions (`SKILL.md`), scripts, and resource files. These bundles run inside isolated sandboxes.

### 1.1 Bundle Storage and Lifecycle

- **Custom skills** are uploaded by users as ZIP archives. They undergo inspection, validation, and are stored as binary blobs in the default file store via `ingest_skill_bundle()` [backend/onyx/server/features/skill/api.py:91-97]().
- Metadata on skills includes ownership, sharing permissions, validation status, and bundle hashes tracked in the `Skill` SQLAlchemy model [backend/onyx/db/skill.py:58-67]().
- **Built-in skills** are codified within the codebase's repository directories under `BUILTIN_SKILLS_PATH`, rendered dynamically per-user or per-app context [backend/onyx/skills/built_in.py:38-73]().

### 1.2 Runtime Hashing and Synchronization

- When a skill or related external app configuration changes, the system calculates a runtime hash using `compute_skill_runtime_hash()` [backend/onyx/skills/push.py:58-76]().
- The system aggregates currently enabled skills into a flattened file set via `_assemble_fileset()`, which collects both built-in and custom skill files ready for sandbox use [backend/onyx/skills/push.py:154-192]().
- The function `push_skills_for_users()` or `push_skill_to_affected_sandboxes()` propagates these bundles to running sandboxes when mutations occur [backend/onyx/server/features/skill/api.py:101]().

### Diagram: Skill Bundling and Push Dataflow (Natural Language to Code Space)

```mermaid
graph TD
    UserIntent["User Upload or Skill Mutation"] -->|calls| push_skills_for_users["push_skills_for_users()"]
    push_skills_for_users -->|calls| _assemble_fileset["_assemble_fileset()"]
    _assemble_fileset -->|calls| compute_skill_runtime_hash["compute_skill_runtime_hash()"]
    compute_skill_runtime_hash -->|calls| set_sandbox_skills_hashes__no_commit["set_sandbox_skills_hashes__no_commit()"]
    set_sandbox_skills_hashes__no_commit -->|updates| SandboxContainerMount["SandboxContainerMount"]

    subgraph Code_Entities
        push_skills_for_users
        _assemble_fileset
        compute_skill_runtime_hash
        set_sandbox_skills_hashes__no_commit
    end
```

*Sources: [backend/onyx/skills/push.py:58-192](), [backend/onyx/server/features/skill/api.py:101-172]()*

---

## 2. External App Catalog and Action Policies

External Apps represent third-party services integrated into Onyx agents, controlling their outbound interactions and credential usage.

### 2.1 External App Model and Credential Templates

- External apps specify `upstream_url_patterns` to identify network requests directed at the service, and an `auth_template` defining credential headers with placeholders (e.g., `{api_key}`) [backend/onyx/db/external_app.py:52-69]().
- Credentials can be organization-wide (pre-filled by admins via `organization_credentials`) or per-user via `ExternalAppUserCredential`. The system computes required keys via `required_user_credential_keys()` [backend/onyx/db/external_app.py:60-70]().
- `validate_auth_template()` enforces that header names and values within templates are non-empty strings [backend/onyx/db/external_app.py:72-101]().
- `resolve_masked_credentials()` restores real secret values when the caller submits masked placeholders from the admin UI [backend/onyx/db/external_app.py:102-123]().

### 2.2 Action Policies: ALWAYS, ASK, DENY

- External app actions define a set of API capabilities or features, each governed by an **endpoint policy** (`ActionPolicy`):
  - `ALWAYS`: The proxy allows all matching requests for this action [web/src/app/craft/v1/apps/registry.ts:60-70]().
  - `ASK`: Requests require explicit user approval before forwarding. The proxy parks the connection awaiting grant [.agents/feature-map/components/craft-external-apps.md:20-25]().
  - `DENY`: Requests are immediately rejected with HTTP 403 responses [.agents/feature-map/components/craft-external-apps.md:25-27]().
- Policies are stored in the database and resolved using `resolve_action_policies()` [backend/onyx/db/action_policy.py:19-24]().

### 2.3 Frontend External Apps Catalog

- On the frontend (Craft UI), external app types map to application logos (`getAppTypeLogo`) and UI components [web/src/app/craft/v1/apps/registry.ts:44-48]().
- Built-in supported external apps expose typed interfaces (`ExternalAppAdminResponse`, `ExternalAppUserResponse`) aligned with backend models [web/src/app/craft/v1/apps/registry.ts:89-122]().

*Sources: [backend/onyx/db/external_app.py:39-123](), [web/src/app/craft/v1/apps/registry.ts:44-122](), [.agents/feature-map/components/craft-external-apps.md:13-43]() *

---

## 3. Sandbox Egress Proxy and Gate Architecture

The sandbox egress proxy is implemented as a **mitmproxy** addon (`GateAddon`) that intercepts all outbound HTTP/HTTPS sandbox traffic [backend/onyx/sandbox_proxy/addons/gate.py:136-138]().

### 3.1 Network Lockdown and Destination Policy Enforcement

- The proxy enforces network lockdown via destination checking (`resolve_destination`, `pin_destination`) to block unauthorized outbound traffic [backend/onyx/sandbox_proxy/addons/gate.py:43-47]().
- Unresolvable or restricted internal IP addresses result in immediate `403` rejections.

### 3.2 Request Evaluation Pipeline

When a request emerges from a sandbox, `GateAddon.request()` executes a strict evaluation pipeline:

1. **Sandbox Identity Resolution**: Resolves source IP or signed headers to a `ResolvedSandbox` context [backend/onyx/sandbox_proxy/addons/gate.py:152-160]().
2. **Request Size Enforcement**: Bodies exceeding `PARSER_MAX_BODY_BYTES` (32 MiB) are rejected upfront [backend/onyx/sandbox_proxy/addons/gate.py:95-99]().
3. **Request Recognition**: `CompositeRequestEvaluator` evaluates requests across external apps and MCP servers [backend/onyx/sandbox_proxy/server.py:34-38]().
4. **Policy Decision Branching**: `resolve_action_policies()` determines if the action is `ALWAYS`, `ASK`, or `DENY` [backend/onyx/db/action_policy.py:19-24]().
5. **Credential Injection**: `CredentialInjectionDispatcher` injects resolved tokens or headers into the request [backend/onyx/sandbox_proxy/credential_injection.py]().
6. **Forwarding**: The authorized request is forwarded upstream.

### Diagram: Sandbox Egress Proxy Execution Flow (Natural Language to Code Space)

```mermaid
graph TD
    SandboxRequest["Sandbox HTTP Request"] -->|intercepts| GateAddon["GateAddon.request()"]
    GateAddon -->|evaluates| CompositeRequestEvaluator["CompositeRequestEvaluator"]
    CompositeRequestEvaluator -->|queries policies| resolve_action_policies["resolve_action_policies()"]
    resolve_action_policies -->|verdict| PolicyDecision{"Policy Decision"}
    PolicyDecision -->|DENY| Reject403["Reject 403 Forbidden"]
    PolicyDecision -->|ASK| ParkedApprovals["ParkedApprovals Queue"]
    PolicyDecision -->|ALWAYS| CredentialDispatcher["CredentialInjectionDispatcher"]
    CredentialDispatcher -->|injects credentials| UpstreamTarget["Forward to Upstream Target"]

    subgraph Code_Entities
        GateAddon
        CompositeRequestEvaluator
        resolve_action_policies
        CredentialDispatcher
    end
```

### 3.3 Key Classes and Code Entities

- **`GateAddon`** (`backend/onyx/sandbox_proxy/addons/gate.py:136`): Mitmproxy addon managing interception, approvals, and proxy lifecycle.
- **`CompositeRequestEvaluator`** (`backend/onyx/sandbox_proxy/request_evaluator.py:35`): Combines external app and MCP evaluators.
- **`CredentialInjectionDispatcher`** (`backend/onyx/sandbox_proxy/credential_injection.py`): Injects decrypted or resolved credentials into outbound requests.
- **`ParkedApprovals`** (`backend/onyx/sandbox_proxy/addons/gate.py:110`): Tenant-grouped registry of pending approval requests awaiting user interaction.

*Sources: [backend/onyx/sandbox_proxy/addons/gate.py:1-179](), [backend/onyx/sandbox_proxy/server.py:30-41](), [.agents/feature-map/components/craft-external-apps.md:77-136]() *

---

## 4. Operational Readiness and Lifecycle Management

### 4.1 Health Check Server

- A lightweight HTTP health server listens at `SANDBOX_PROXY_HEALTHZ_PORT` via `_start_healthz_server()` [backend/onyx/sandbox_proxy/server.py:144-164]().
- Reports readiness based on CA initialization status and IP lookup synchronization [backend/onyx/sandbox_proxy/server.py:109-127]().

### 4.2 Graceful Draining

- On termination signals (SIGTERM), the proxy drains inflight requests with a timeout ceiling (`_DRAIN_TIMEOUT_S`) before exiting [backend/onyx/sandbox_proxy/server.py:72-74]().

*Sources: [backend/onyx/sandbox_proxy/server.py:72-164]() *

---

# References and Sources

**Core files:**
- Skills bundling, validation, and push:  
  `backend/onyx/skills/push.py`  
  `backend/onyx/db/skill.py:84-88`  
  `backend/onyx/server/features/skill/api.py:101-172`
- External apps catalog and credentials:  
  `backend/onyx/db/external_app.py:39-123`  
  `backend/onyx/external_apps/providers/registry.py:1-171`  
  `web/src/app/craft/v1/apps/registry.ts:44-122`
- Sandbox egress proxy gate and policy enforcement:  
  `backend/onyx/sandbox_proxy/addons/gate.py:1-179`  
  `backend/onyx/sandbox_proxy/server.py:1-205`  
  `.agents/feature-map/components/craft-external-apps.md:1-136`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo cheaper-inference/OmniRoute · page 6 Security, Auth & Policy · fetched 2026-11-19 -->

# Security, Auth & Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/api-commands/combos.mjs](bin/cli/api-commands/combos.mjs)
- [bin/cli/tray/tray.ps1](bin/cli/tray/tray.ps1)
- [bin/cli/tray/tray.ts](bin/cli/tray/tray.ts)
- [bin/cli/utils/cliToken.mjs](bin/cli/utils/cliToken.mjs)
- [docs/security/CLI_TOKEN.md](docs/security/CLI_TOKEN.md)
- [docs/security/ROUTE_GUARD_TIERS.md](docs/security/ROUTE_GUARD_TIERS.md)
- [open-sse/utils/error.ts](open-sse/utils/error.ts)
- [scripts/check/check-route-guard-membership.ts](scripts/check/check-route-guard-membership.ts)
- [scripts/check/lib/spawnImportGraph.ts](scripts/check/lib/spawnImportGraph.ts)
- [scripts/cli/generate-api-commands.mjs](scripts/cli/generate-api-commands.mjs)
- [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx](src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx)
- [src/app/api/keys/[id]/route.ts](src/app/api/keys/[id]/route.ts)
- [src/app/api/keys/route.ts](src/app/api/keys/route.ts)
- [src/app/api/sync/cloud/route.ts](src/app/api/sync/cloud/route.ts)
- [src/lib/cloudSync.stub.ts](src/lib/cloudSync.stub.ts)
- [src/lib/cloudSync.ts](src/lib/cloudSync.ts)
- [src/lib/db/apiKeyColumnFallbacks.ts](src/lib/db/apiKeyColumnFallbacks.ts)
- [src/lib/db/apiKeys.ts](src/lib/db/apiKeys.ts)
- [src/lib/db/apiKeys/permissionsUpdate.ts](src/lib/db/apiKeys/permissionsUpdate.ts)
- [src/lib/db/apiKeys/rowParsers.ts](src/lib/db/apiKeys/rowParsers.ts)
- [src/lib/logExport/googleServiceAccount.ts](src/lib/logExport/googleServiceAccount.ts)
- [src/lib/machineToken.ts](src/lib/machineToken.ts)
- [src/lib/middleware/cliTokenAuth.ts](src/lib/middleware/cliTokenAuth.ts)
- [src/server/authz/policies/management.ts](src/server/authz/policies/management.ts)
- [src/server/authz/routeGuard.ts](src/server/authz/routeGuard.ts)
- [src/shared/constants/spawnCapablePrefixes.ts](src/shared/constants/spawnCapablePrefixes.ts)
- [src/shared/validation/schemas/cloud.ts](src/shared/validation/schemas/cloud.ts)
- [src/shared/validation/schemas/keys.ts](src/shared/validation/schemas/keys.ts)
- [tests/e2e/memory-settings.spec.ts](tests/e2e/memory-settings.spec.ts)
- [tests/e2e/protocol-visibility.spec.ts](tests/e2e/protocol-visibility.spec.ts)
- [tests/integration/api-keys.test.ts](tests/integration/api-keys.test.ts)
- [tests/unit/api-keys-blocked-models-schema.test.ts](tests/unit/api-keys-blocked-models-schema.test.ts)
- [tests/unit/api-keys-create-no-hang-6570.test.ts](tests/unit/api-keys-create-no-hang-6570.test.ts)
- [tests/unit/apikeys-row-parsers-split.test.ts](tests/unit/apikeys-row-parsers-split.test.ts)
- [tests/unit/authz/local-only-bypass-spawn-denylist.test.ts](tests/unit/authz/local-only-bypass-spawn-denylist.test.ts)
- [tests/unit/authz/management-policy.test.ts](tests/unit/authz/management-policy.test.ts)
- [tests/unit/authz/route-guard-skills-collect.test.ts](tests/unit/authz/route-guard-skills-collect.test.ts)
- [tests/unit/authz/spawn-capable-prefixes-client-safe.test.ts](tests/unit/authz/spawn-capable-prefixes-client-safe.test.ts)
- [tests/unit/check-route-guard-membership.test.ts](tests/unit/check-route-guard-membership.test.ts)
- [tests/unit/check-route-guard-transitive-spawns-15159.test.ts](tests/unit/check-route-guard-transitive-spawns-15159.test.ts)
- [tests/unit/cli-api-generator-ref-params.test.ts](tests/unit/cli-api-generator-ref-params.test.ts)
- [tests/unit/cli-environment.test.ts](tests/unit/cli-environment.test.ts)
- [tests/unit/cli-machine-token.test.ts](tests/unit/cli-machine-token.test.ts)
- [tests/unit/cursor-models-route-spawn-gate-15159.test.ts](tests/unit/cursor-models-route-spawn-gate-15159.test.ts)
- [tests/unit/lib/machineToken.test.ts](tests/unit/lib/machineToken.test.ts)
- [tests/unit/lib/managementCliToken.test.ts](tests/unit/lib/managementCliToken.test.ts)
- [tests/unit/machine-token-random-salt-13679.test.ts](tests/unit/machine-token-random-salt-13679.test.ts)
- [tests/unit/mcp-connect-scope.test.ts](tests/unit/mcp-connect-scope.test.ts)
- [tests/unit/route-guard-cli-tools-settings-local-only.test.ts](tests/unit/route-guard-cli-tools-settings-local-only.test.ts)
- [tests/unit/route-guard-forge-jcode-settings-local-only.test.ts](tests/unit/route-guard-forge-jcode-settings-local-only.test.ts)
- [tests/unit/route-guard-private-lan.test.ts](tests/unit/route-guard-private-lan.test.ts)
- [tests/unit/security-token-endpoint-salt-14487.test.ts](tests/unit/security-token-endpoint-salt-14487.test.ts)
- [tests/unit/security/cloudsync-signature-fail-open-13679.test.ts](tests/unit/security/cloudsync-signature-fail-open-13679.test.ts)
- [tests/unit/settings/authz-bypass.test.ts](tests/unit/settings/authz-bypass.test.ts)

</details>



This page provides a high-level overview of OmniRoute's security architecture, focusing on authentication mechanisms, route authorization tiers, API key policy, and error sanitization. OmniRoute implements a multi-layered security approach to protect both the management interface and the API endpoints, ensuring secure operation in various deployment environments.

For detailed information on specific topics, please refer to the linked child pages.

## Management Auth & Route Guards

OmniRoute employs a robust authentication system for its management interface and API routes. Access to sensitive operations is controlled through a tiered route guarding system (`src/server/authz/routeGuard.ts`) [src/server/authz/routeGuard.ts:1-22](). This system classifies routes based on their potential impact and the required level of access control. Routes that can spawn child processes or perform system-level modifications are strictly restricted to local access by default, preventing remote code execution vulnerabilities ([GHSA-fhh6-4qxv-rpqj](https://github.com/advisories/GHSA-fhh6-4qxv-rpqj)). Authentication for the dashboard typically involves a password-based login or OpenID Connect (OIDC) integration handled by `src/app/api/auth/login/route.ts`.

For details, see [Management Auth & Route Guards](#6.1).

### Route Guard Tiers

OmniRoute's route guarding system categorizes API routes into three static protection tiers, evaluated before any auth branch runs (`docs/security/ROUTE_GUARD_TIERS.md`) [docs/security/ROUTE_GUARD_TIERS.md:9-12]():

1.  **`LOCAL_ONLY`**: Evaluated by `isLocalOnlyPath(path)` in `src/server/authz/routeGuard.ts` [docs/security/ROUTE_GUARD_TIERS.md:17](). Accessible only from loopback hosts (`localhost`, `127.0.0.1`, `::1`) [src/server/authz/routeGuard.ts:32-35](). Enforced unconditionally to guard spawn-capable prefixes (`SPAWN_CAPABLE_PREFIXES` in `src/shared/constants/spawnCapablePrefixes.ts`) [src/shared/constants/spawnCapablePrefixes.ts:26-28](). A narrow carve-out exists for specific paths via `isLocalOnlyBypassableByManageScope()` when requests carry an API key with the `manage` scope or an authenticated dashboard session [src/server/authz/routeGuard.ts:8-15]().
2.  **`ALWAYS_PROTECTED`**: Requires authentication unconditionally, even when `requireLogin=false`. Covers destructive or irreversible administrative operations.
3.  **`MANAGEMENT`**: Default management tier requiring authentication, but bypassed when `requireLogin=false` [src/server/authz/routeGuard.ts:17-22](). Managed by `managementPolicy` in `src/server/authz/policies/management.ts` [src/server/authz/policies/management.ts:70-71]().

#### Diagram: Route Guard Tier Evaluation Flow

```mermaid
graph TD
    IncomingReq["Request (src/server/authz/routeGuard.ts)"] --> CheckLoopback{"isLocalOnlyPath & IsLoopback?"}
    CheckLoopback -- "No (Remote)" --> CheckBypass{"isLocalOnlyBypassableByManageScope?"}
    CheckBypass -- "Yes + Manage Key" --> AllowAccess["Allow Access"]
    CheckBypass -- "No" --> RejectLocalOnly["Reject 403 LOCAL_ONLY"]
    CheckLoopback -- "Yes (Local)" --> CheckTier{"Route Classification"}
    CheckTier -- "ALWAYS_PROTECTED" --> AuthAlways["Require Auth (src/server/authz/policies/management.ts)"]
    CheckTier -- "MANAGEMENT" --> AuthMgmt["Require Auth or requireLogin=false"]
    CheckTier -- "PUBLIC" --> AllowAccess
    AuthAlways -- "Valid" --> AllowAccess
    AuthAlways -- "Invalid" --> RejectAuth["Reject 401 Unauthorized"]
    AuthMgmt -- "Valid/Bypassed" --> AllowAccess
    AuthMgmt -- "Invalid" --> RejectAuth
```
Sources:
- [src/server/authz/routeGuard.ts:1-22]()
- [src/server/authz/policies/management.ts:70-105]()
- [src/shared/constants/spawnCapablePrefixes.ts:26-28]()
- [docs/security/ROUTE_GUARD_TIERS.md:9-25]()

### Login Flow

The login process is handled by `src/app/api/auth/login/route.ts` and rendered via `src/app/login/page.tsx`. Brute-force protection, lockout keys, and password verification ensure secure administration setup.

Sources:
- [src/app/api/auth/login/route.ts:57-186]()
- [src/app/login/page.tsx:20-73]()

## API Keys, Teams & Quota Pools

OmniRoute supports flexible API key generation, scoping, and policy enforcement managed via `src/lib/db/apiKeys.ts` and exposed through `src/app/api/keys/route.ts` and `src/app/api/keys/[id]/route.ts`. Keys can be restricted to specific models (`modelAccessMode`), allowed connections, rate limits, and scopes. The frontend client `src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx` provides comprehensive administrative visibility, templates, and quota pool configurations.

For details, see [API Keys, Teams & Quota Pools](#6.2).

#### Diagram: API Key Creation & Policy Enforcement Pipeline

```mermaid
graph TD
    ClientRequest["POST /api/keys (src/app/api/keys/route.ts)"] --> AuthCheck["requireManagementAuth()"]
    AuthCheck -- "Valid" --> ParseSchema["Validate via createKeySchema (src/shared/validation/schemas/keys.ts)"]
    ParseSchema --> CheckScopes["normalizeSelfServiceScopesForCreate()"]
    CheckScopes --> DbInsert["createApiKeyFromPolicy() / createApiKey() (src/lib/db/apiKeys.ts)"]
    DbInsert --> EncryptSecret["Encrypt Secret At Rest (src/lib/db/apiKeys/secretAtRest.ts)"]
    EncryptSecret --> MaskResponse["Mask Stored Key (maskStoredApiKey)"]
    MaskResponse --> ReturnClient["Return JSON Response (201 Created)"]
```
Sources:
- [src/app/api/keys/route.ts:76-141]()
- [src/lib/db/apiKeys.ts:1-35]()
- [src/shared/validation/schemas/keys.ts:62-93]()

## Error Sanitization, Stealth & MITM Inspector

To maintain security and prevent information leakage, OmniRoute implements strict error sanitization policies (`open-sse/utils/error.ts`). Error messages, upstream provider responses, and diagnostics are scrubbed via `sanitizeErrorMessage()` and `sanitizeUpstreamDetails()` before returning standard OpenAI-compatible error payloads. Additionally, stealth headers, certificate installation managers, and the Traffic Inspector handle diagnostics securely.

For details, see [Error Sanitization, Stealth & MITM Inspector](#6.3).

Sources:
- [open-sse/utils/error.ts:1-100]()

---


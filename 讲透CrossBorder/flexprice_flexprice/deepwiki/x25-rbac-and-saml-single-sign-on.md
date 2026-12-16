<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page RBAC and SAML Single Sign-On · fetched 2026-11-17 -->

# RBAC and SAML Single Sign-On

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/schema/settings.go](ent/schema/settings.go)
- [ent/schema/user.go](ent/schema/user.go)
- [internal/api/dto/user.go](internal/api/dto/user.go)
- [internal/api/v1/user.go](internal/api/v1/user.go)
- [internal/auth/saml_provider.go](internal/auth/saml_provider.go)
- [internal/auth/sso_token.go](internal/auth/sso_token.go)
- [internal/auth/sso_token_test.go](internal/auth/sso_token_test.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/config/rbac/roles.json](internal/config/rbac/roles.json)
- [internal/domain/user/model.go](internal/domain/user/model.go)
- [internal/domain/user/repository.go](internal/domain/user/repository.go)
- [internal/ee/auth/saml/acs.go](internal/ee/auth/saml/acs.go)
- [internal/ee/auth/saml/acs_test.go](internal/ee/auth/saml/acs_test.go)
- [internal/ee/auth/saml/config.go](internal/ee/auth/saml/config.go)
- [internal/ee/auth/saml/config_test.go](internal/ee/auth/saml/config_test.go)
- [internal/ee/auth/saml/provider.go](internal/ee/auth/saml/provider.go)
- [internal/ee/auth/saml/routes.go](internal/ee/auth/saml/routes.go)
- [internal/ee/auth/saml/routes_test.go](internal/ee/auth/saml/routes_test.go)
- [internal/ee/service/settings.go](internal/ee/service/settings.go)
- [internal/ee/service/settings_saml_permission_test.go](internal/ee/service/settings_saml_permission_test.go)
- [internal/ee/service/user.go](internal/ee/service/user.go)
- [internal/ee/service/user_test.go](internal/ee/service/user_test.go)
- [internal/repository/ent/user.go](internal/repository/ent/user.go)
- [internal/testutil/inmemory_user_store.go](internal/testutil/inmemory_user_store.go)
- [migrations/postgres/V5__settings_unique_published_only.up.sql](migrations/postgres/V5__settings_unique_published_only.up.sql)

</details>



## Purpose and Scope
This document details the Role-Based Access Control (RBAC) engine, permission enforcement middleware, user and service account lifecycle management, and the enterprise SAML 2.0 Single Sign-On (SSO) subsystem within the FlexPrice platform. It covers role definitions, dynamic permission evaluations, context propagation, api-key vs JWT validation, and secure SAML assertion consumption using Redis-backed request tracking.

Sources:
- `internal/rest/middleware/auth.go:1-44` ()
- `internal/rest/middleware/permission.go:1-24` ()
- `internal/ee/auth/saml/routes.go:1-53` ()

---

## 1. Role-Based Access Control (RBAC) Architecture

The FlexPrice RBAC engine evaluates principal roles against fine-grained entity-action pairs defined in a centralized configuration file. Roles and their associated permissions are initialized via `rbac.NewRBACService`, which loads definitions from `internal/config/rbac/roles.json`.

Core roles include `super_admin`, `all_reader`, `all_writer`, `event_ingestor`, and `event_reader`. User types (such as `user` versus `service_account`) restrict which roles can be assigned via `UserType.AllowedRoles()`.

```mermaid
graph TD
    subgraph "Configuration Space"
        A["roles.json"] --> B["RBACService"]
    end
    subgraph "Execution Space"
        C["AuthenticateMiddleware"] --> D["PermissionMiddleware.RequirePermission"]
        B --> D
        D --> E["HasPermission(roles, entity, action)"]
    end
```
Sources:
- `internal/types/rbac.go:1-45` ()
- `internal/config/rbac/roles.json:1-1` ()

---

## 2. Permission Enforcement Middleware

The HTTP API layer enforces authorization using `PermissionMiddleware` initialized via `NewPermissionMiddleware`. The primary enforcement mechanism is `RequirePermission`, which intercepts incoming requests after authentication.

The middleware executes checks in a strict order:
1. **Tenant Status Check**: Verifies whether the tenant is suspended. If `action == ActionWrite` and the tenant status is `TenantInternalStatusSuspended`, it immediately aborts with `HTTP 403`.
2. **Administrative Constraints (`super_admin` only)**: Validates options such as `SuperAdminOnly()`, ensuring that service accounts cannot perform user administration or role changes.
3. **RBAC Rule Evaluation**: Checks whether the caller's assigned roles carry permission for the requested `Entity` and `Action`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        FP["RequirePermission()"] --> TS["Tenant Status Check"]
        TS --> SA["super_admin Option Check"]
        SA --> RP["RBACService.HasPermission()"]
        RP -->|Allowed| NX["c.Next()"]
        RP -->|Denied| AB["AbortWithStatusJSON(403)"]
    end
```
Sources:
- `internal/rest/middleware/permission.go:13-121` ()
- `internal/rest/middleware/tenant_access.go:1-1` ()

---

## 3. Entity Actions and Granular Permissions

FlexPrice defines a comprehensive matrix of domain entities via `types.Entity` and actions via `types.Action`. Every resource exposed over the REST API maps directly to an entity string (e.g., `EntityCustomer`, `EntitySubscription`, `EntityInvoice`, `EntityMeter`, `EntityWebhook`).

Actions are binary categories: `ActionRead` ("read") and `ActionWrite` ("write"). Custom role definitions in `roles.json` map wildcards (`*`) or specific entity slices to role keys.

Sources:
- `internal/types/rbac.go:55-104` ()
- `internal/config/rbac/roles.json:1-1` ()

---

## 4. User and Role Management Services

User provisioning and identity administration are handled by `UserService` (implemented in `userService` [internal/ee/service/user.go:38-74]()). The platform distinguishes between standard human users (`types.UserTypeUser`) and automated machine principals (`types.UserTypeServiceAccount`).

- **Service Accounts**: Must be created with explicit roles. Their roles are fixed at creation time and cannot be modified via `/users/:id/roles`. The `CreateUser` method [internal/ee/service/user.go:105-181]() handles the creation logic, including role validation via `rbacService.ValidateRoles` [internal/ee/service/user.go:146-148]() and `rbacService.CanGrantRoles` [internal/ee/service/user.go:149-151]().
- **User Accounts**: Require an email address and are bound to broader tenant roles that can be updated via `UpdateUserRoles` [internal/ee/service/user.go:31-31](). Role updates check for active API keys to prevent permission drift on long-lived keys.

The `UserHandler` [internal/api/v1/user.go:19-22]() exposes API endpoints for user management, including `CreateUser` [internal/api/v1/user.go:56-74](), `UpdateUser` [internal/api/v1/user.go:88-106](), `UpdateServiceAccount` [internal/api/v1/user.go:164-183](), and `QueryUsers` [internal/api/v1/user.go:121-148]().

```mermaid
graph TD
    subgraph "User Management Space"
        REQ["dto.CreateUserRequest"] --> SVC["userService.CreateUser()"]
        SVC -->|Type == User| INV["InviteUser Flow"]
        SVC -->|Type == ServiceAccount| VAL["rbacService.ValidateRoles()"]
        VAL --> DB["user.Repository.Create()"]
    end
```
Sources:
- `internal/ee/service/user.go:26-181` ()
- `internal/api/dto/user.go:11-54` ()
- `internal/repository/ent/user.go:32-85` ()
- `internal/ee/service/user.go:146-148` ()
- `internal/ee/service/user.go:149-151` ()
- `internal/ee/service/user.go:31-31` ()
- `internal/api/v1/user.go:19-22` ()
- `internal/api/v1/user.go:56-74` ()
- `internal/api/v1/user.go:88-106` ()
- `internal/api/v1/user.go:164-183` ()
- `internal/api/v1/user.go:121-148` ()

---

## 5. Enterprise SAML Single Sign-On Provider

Enterprise authentication is supported via SAML 2.0 integration managed in `internal/ee/auth/saml/routes.go`. The SAML handler (`saml.Handler` [internal/ee/auth/saml/routes.go:121-134]()) exposes endpoints for metadata generation, login redirection, and Assertion Consumer Service (ACS) callbacks. The `samlProvider` [internal/ee/auth/saml/provider.go:28-34]() implements the `auth.Provider` interface, delegating non-SAML specific token operations to the built-in FlexPrice provider.

The `tenantConfig` method [internal/ee/auth/saml/routes.go:143-170]() is responsible for loading a tenant's SAML configuration, using `settingsSvc.GetSettingByKeyUnchecked` [internal/ee/service/settings.go:28-32]() because these endpoints run before a session exists.

### Request Tracking and Replay Prevention
To prevent SAML assertion replay attacks across horizontally scaled replicas, outstanding `AuthnRequest` IDs are tracked in Redis using `requestTracker` [internal/ee/auth/saml/routes.go:53-60]():
- **Issuance**: `requestTracker.remember` [internal/ee/auth/saml/routes.go:79-81]() records the outgoing request ID with an expiration TTL (`authnRequestTTL` [internal/ee/auth/saml/routes.go:25-26](), 10 minutes).
- **Consumption**: `requestTracker.claim` [internal/ee/auth/saml/routes.go:99-118]() uses a Redis `SETNX` distributed lock via `cache.Locker` to guarantee that a given assertion `InResponseTo` ID can be consumed exactly once. This is crucial for single-use assertion validation.

### Assertion Validation and User Resolution
The `validateAssertion` function [internal/ee/auth/saml/acs.go:42-79]() performs critical security checks on the SAML response, including signature verification, XML signature wrapping detection, audience restriction, and `InResponseTo` matching.

The `extractEmail` function [internal/ee/auth/saml/acs.go:87-130]() determines the user's email from the SAML assertion, prioritizing a configured `EmailAttribute` or falling back to the `NameID`. It normalizes emails to lowercase to prevent account duplication.

`resolveUser` [internal/ee/auth/saml/acs.go:147-167]() handles user lookup and just-in-time provisioning. It explicitly clears the tenant ID from the context during the initial user lookup (`params.UserRepo.GetByEmail(types.SetTenantID(ctx, ""), email)`) to ensure that users belonging to other tenants can be identified, preventing accidental provisioning or permission errors. If a user is found but belongs to a different tenant than the one in the assertion, a `PermissionDenied` error is returned [internal/ee/auth/saml/acs.go:156-159]().

```mermaid
graph TD
    subgraph "SAML Auth Space"
        LU["Login Request"] --> IDP["Identity Provider Redirect"]
        IDP --> ACS["ACS Callback Route"]
        ACS --> TK["requestTracker.claim()"]
        TK -->|Valid / Single-Use| VA["validateAssertion()"]
        VA --> EE["extractEmail()"]
        EE --> RU["resolveUser()"]
        RU -->|User Found & Tenant Match| JWT["Issue Session Token"]
        RU -->|User Found & Tenant Mismatch| ERR_PERM["ErrPermissionDenied"]
        RU -->|User Not Found| PU["provisionUser()"]
        PU --> JWT
        TK -->|Replay / Invalid| ERR_REPLAY["Refuse Login (Replay)"]
        VA -->|Invalid Assertion| ERR_VALIDATION["Refuse Login (Validation)"]
    end
```
Sources:
- `internal/ee/auth/saml/routes.go:40-118` ()
- `internal/ee/auth/saml/routes.go:120-170` ()
- `internal/ee/auth/saml/routes.go:53-60` ()
- `internal/ee/auth/saml/routes.go:79-81` ()
- `internal/ee/auth/saml/routes.go:25-26` ()
- `internal/ee/auth/saml/routes.go:99-118` ()
- `internal/ee/auth/saml/acs.go:42-79` ()
- `internal/ee/auth/saml/acs.go:87-130` ()
- `internal/ee/auth/saml/acs.go:147-167` ()
- `internal/ee/auth/saml/acs.go:156-159` ()
- `internal/ee/auth/saml/provider.go:28-34` ()
- `internal/ee/service/settings.go:28-32` ()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 9 Authentication and Multi-Tenancy · fetched 2026-11-19 -->

# Authentication and Multi-Tenancy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alembic/versions/e7c00417d1e5_add_jwt_auth_columns_to_security_.py](backend/alembic/versions/e7c00417d1e5_add_jwt_auth_columns_to_security_.py)
- [backend/ee/onyx/server/tenants/provisioning.py](backend/ee/onyx/server/tenants/provisioning.py)
- [backend/onyx/auth/jwt.py](backend/onyx/auth/jwt.py)
- [backend/onyx/auth/schemas.py](backend/onyx/auth/schemas.py)
- [backend/onyx/auth/users.py](backend/onyx/auth/users.py)
- [backend/onyx/onyxbot/discord/utils.py](backend/onyx/onyxbot/discord/utils.py)
- [backend/onyx/server/manage/discord_bot/api.py](backend/onyx/server/manage/discord_bot/api.py)
- [backend/tests/external_dependency_unit/auth/test_jwt_passthrough.py](backend/tests/external_dependency_unit/auth/test_jwt_passthrough.py)
- [backend/tests/external_dependency_unit/auth/test_oauth_callback_oidc_expiry_session.py](backend/tests/external_dependency_unit/auth/test_oauth_callback_oidc_expiry_session.py)
- [backend/tests/external_dependency_unit/db/test_tenant_provisioning_rollback.py](backend/tests/external_dependency_unit/db/test_tenant_provisioning_rollback.py)
- [backend/tests/external_dependency_unit/discord_bot/test_discord_bot_cloud_mode.py](backend/tests/external_dependency_unit/discord_bot/test_discord_bot_cloud_mode.py)
- [backend/tests/integration/multitenant_tests/discord_bot/test_discord_bot_multitenant.py](backend/tests/integration/multitenant_tests/discord_bot/test_discord_bot_multitenant.py)
- [backend/tests/unit/onyx/auth/test_jwt_audience_issuer.py](backend/tests/unit/onyx/auth/test_jwt_audience_issuer.py)
- [backend/tests/unit/onyx/auth/test_jwt_provisioning.py](backend/tests/unit/onyx/auth/test_jwt_provisioning.py)
- [backend/tests/unit/onyx/auth/test_user_registration.py](backend/tests/unit/onyx/auth/test_user_registration.py)
- [backend/tests/unit/onyx/auth/test_user_update_schema.py](backend/tests/unit/onyx/auth/test_user_update_schema.py)
- [backend/tests/unit/onyx/auth/test_verify_email_domain.py](backend/tests/unit/onyx/auth/test_verify_email_domain.py)
- [backend/tests/unit/onyx/auth/test_verify_email_invite.py](backend/tests/unit/onyx/auth/test_verify_email_invite.py)
- [backend/tests/unit/onyx/onyxbot/discord/test_discord_utils.py](backend/tests/unit/onyx/onyxbot/discord/test_discord_utils.py)
- [web/src/app/admin/users/page.tsx](web/src/app/admin/users/page.tsx)

</details>



This page documents Onyx's authentication system, authorization boundaries, and multi-tenant isolation architecture. It provides a high-level overview of supported authentication flows, database schema isolation, user roles, permissions, and session management strategies.

As a parent page, this document introduces core concepts and points to detailed child pages for specific implementations:
- [Authentication Methods](#9.1) — Detailed configuration for OAuth, OIDC, SAML, mobile bearer tokens with PKCE, and SMTP email verification.
- [Multi-Tenant Architecture](#9.2) — Technical deep-dive into schema-based tenant isolation, provisioning, and migrations using `CURRENT_TENANT_ID_CONTEXTVAR`.
- [User Roles and Permissions](#9.3) — Reference for the `Permission` enum, `AccountType`, user groups, admin group semantics, and audit logging.
- [Session Management](#9.4) — Comparison of Redis, Postgres, and JWT session backends, `AccessToken` models, and lifecycle expiry.

---

## Overview

Onyx's security and session management layer is built on top of `fastapi-users` with custom extensions for schema-based multi-tenancy, scoped permissions, and mobile API gateways [backend/onyx/auth/users.py:30-45]().

**Key Code Entities:**
- `UserManager`: Core user management and registration logic [backend/onyx/auth/users.py:31-35]().
- `AuthenticationBackend`: Combines a transport (Cookie or Bearer) with a chosen storage/token strategy [backend/onyx/auth/users.py:38-45]().
- `CURRENT_TENANT_ID_CONTEXTVAR`: Context variable tracking the active tenant schema in multi-tenant mode [shared_configs/contextvars.py:187-188]().
- `User`: Core SQLAlchemy user model defining account attributes, status, and effective permissions [backend/onyx/db/models.py:140-141]().

Sources: [backend/onyx/auth/users.py:30-45](), [backend/onyx/db/models.py:140-141](), [shared_configs/contextvars.py:187-188]()

---

## Authentication Methods Architecture

Onyx supports multiple authentication types determined by configuration variables such as `AUTH_TYPE` and dynamic database-backed SSO providers [backend/onyx/auth/users.py:38-50](). Both web sessions (using cookies) and mobile clients (using bearer tokens with PKCE) route through `AuthenticationBackend` structures [backend/onyx/auth/users.py:38-45]().

Title: Auth Strategy Resolution Flow
```mermaid
graph TB
    subgraph ClientSpace["Client Interface Space"]
        WebClient["WebBrowser<br/>FASTAPI_USERS_AUTH_COOKIE_NAME"]
        MobileClient["MobileApp<br/>Authorization: Bearer"]
    end

    subgraph AuthSpace["Authentication & Strategy Space"]
        TenantContext["CURRENT_TENANT_ID_CONTEXTVAR<br/>shared_configs.contextvars"]
        AuthBackend["AuthenticationBackend<br/>onyx.auth.users"]
        StrategyEngine{{"AUTH_BACKEND Strategy"}}
        RedisStrat["RedisStrategy<br/>REDIS_AUTH_KEY_PREFIX"]
        DBStrat["DatabaseStrategy<br/>AccessTokenDatabase"]
    end

    subgraph StorageSpace["Database & Cache Space"]
        RedisConn["RedisConnection<br/>get_async_redis_connection()"]
        AccessTokenTable["AccessToken<br/>backend/onyx/db/models.py"]
        UserTable["User<br/>backend/onyx/db/models.py"]
    end

    WebClient --> TenantContext
    MobileClient --> TenantContext
    TenantContext --> AuthBackend
    AuthBackend --> StrategyEngine
    StrategyEngine -->|"redis"| RedisStrat
    StrategyEngine -->|"postgres"| DBStrat
    RedisStrat --> RedisConn
    DBStrat --> AccessTokenTable
    RedisConn --> UserTable
    AccessTokenTable --> UserTable
```
Sources: [backend/onyx/auth/users.py:38-50](), [backend/onyx/db/models.py:140-141](), [shared_configs/contextvars.py:187-194]()

For comprehensive details on configuring OAuth, OIDC, SAML, SMTP email verification, and mobile PKCE gateways, see [Authentication Methods](#9.1).

---

## Multi-Tenant Isolation

In multi-tenant deployments (`MULTI_TENANT=True`), Onyx enforces strict data isolation at the PostgreSQL database schema level rather than relying solely on row-level security [backend/ee/onyx/server/tenants/provisioning.py:96-121](). Tenant schemas are dynamically provisioned and assigned to users based on email or IdP subject resolution [backend/ee/onyx/server/tenants/provisioning.py:118-163]().

Title: Tenant Provisioning and Schema Routing
```mermaid
graph TD
    subgraph RequestPipeline["Request Pipeline Space"]
        IncomingReq["IncomingHttpRequest"]
        ResolveTenant["resolve_tenant_id<br/>ee.onyx.server.tenants.provisioning"]
        SetContextVar["CURRENT_TENANT_ID_CONTEXTVAR.set()<br/>shared_configs.contextvars"]
        GetOrProvision["get_or_provision_tenant<br/>ee.onyx.server.tenants.provisioning"]
    end

    subgraph DatabaseSpace["Database Schema Space"]
        PublicSchema["PublicSchema<br/>Tenant registry & shared metadata"]
        TenantSchema["TenantSchema<br/>tenant_<uuid> isolated records"]
    end

    IncomingReq --> ResolveTenant --> GetOrProvision --> SetContextVar
    SetContextVar --> GetSession["get_session_with_current_tenant<br/>onyx.db.engine.sql_engine"]
    GetSession --> PublicSchema
    GetSession --> TenantSchema
```
Sources: [backend/ee/onyx/server/tenants/provisioning.py:96-163](), [backend/onyx/db/engine/sql_engine.py:135-139](), [shared_configs/contextvars.py:187-194]()

Tenant provisioning handles both pool-based pre-provisioned tenants and on-demand creation with schema setup and Alembic migrations [backend/ee/onyx/server/tenants/provisioning.py:122-164](). Runtime use of `CURRENT_TENANT_ID_CONTEXTVAR` ensures API calls and DB queries execute within the correct tenant context [shared_configs/contextvars.py:187-194]().

For deep dives into schema provisioning, Alembic tenant migrations, and runtime context propagation, see [Multi-Tenant Architecture](#9.2).

---

## User Roles and Permissions

Authorization in Onyx is driven by fine-grained permissions assigned via user groups and permission grants, superseding legacy user role enums [backend/onyx/auth/schemas.py:11-23](). The `Permission` enum governs administrative rights, curator roles, and access controls [backend/onyx/db/enums.py:140-140]().

Users have an `account_type` attribute, which distinguishes types such as `STANDARD`, `EXT_PERM_USER`, and `ANONYMOUS` [backend/onyx/auth/schemas.py:25-30](). User role assignments are managed automatically upon registration via `UserManager`, incorporating whitelisting, invite-only gating, and first-user admin promotion [backend/onyx/auth/users.py:31-35]().

Sources: [backend/onyx/auth/schemas.py:11-30](), [backend/onyx/auth/users.py:31-35](), [backend/onyx/db/enums.py:140-140]()

For details on the `Permission` enum, admin group semantics, curator roles, SCIM provisioning, and audit logging, see [User Roles and Permissions](#9.3).

---

## Session Management

Session management supports multiple backends configured via the `AUTH_BACKEND` setting [backend/onyx/auth/schemas.py:68-71]():
- `redis`: Stores session tokens in Redis, enabling fast token revocation and expiration [backend/onyx/auth/users.py:38-45]().
- `postgres`: Uses the `AccessToken` SQLAlchemy model for persistent session storage [backend/onyx/db/models.py:140-141]().
- `jwt`: Stateless tokens using JSON Web Tokens for bearer authentication with no backend storage.

The `AccessToken` model captures user identity, token expiry, and session metadata [backend/onyx/db/models.py:140-141](). Redis sessions use `REDIS_AUTH_KEY_PREFIX` and async Redis connections for token validation [backend/onyx/auth/users.py:104-105](). Session expiry and grace periods are enforced with detailed lifecycle management functions [backend/onyx/auth/users.py:85-96]().

Sources: [backend/onyx/auth/schemas.py:68-71](), [backend/onyx/auth/users.py:85-105](), [backend/onyx/db/models.py:140-141]()

For comprehensive backend comparisons, access token management, and session lifecycle details, see [Session Management](#9.4).

---

## Summary Table of Key Code Entities

| Concept                  | Code Entity / Symbol               | Location / Reference                                   |
|--------------------------|----------------------------------|-------------------------------------------------------|
| User management          | `UserManager`                    | `backend/onyx/auth/users.py:31-35`                    |
| Session authentication   | `AuthenticationBackend`           | `backend/onyx/auth/users.py:38-45`                    |
| Tenant context           | `CURRENT_TENANT_ID_CONTEXTVAR`    | `shared_configs/contextvars.py:187-188`               |
| Tenant provisioning       | `get_or_provision_tenant()`       | `backend/ee/onyx/server/tenants/provisioning.py:96-102` |
| User model               | `User`                           | `backend/onyx/db/models.py:140-141`                   |
| User roles & permissions | `Permission` enum, `AccountType`  | `backend/onyx/db/enums.py:140-140` and `backend/onyx/auth/schemas.py:11-23` |
| Session storage          | `AccessToken` SQLAlchemy model    | `backend/onyx/db/models.py:140-141`                   |

Sources: Aggregated from all cited files above.

---


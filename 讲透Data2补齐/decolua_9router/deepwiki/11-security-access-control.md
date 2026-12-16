<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 11 Security & Access Control · fetched 2026-11-22 -->

# Security & Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/scripts/build-cli.js](cli/scripts/build-cli.js)
- [custom-server.js](custom-server.js)
- [scripts/copy-standalone-assets.mjs](scripts/copy-standalone-assets.mjs)
- [src/dashboardGuard.js](src/dashboardGuard.js)
- [src/lib/auth/loginLimiter.js](src/lib/auth/loginLimiter.js)
- [src/lib/auth/trustedPeer.js](src/lib/auth/trustedPeer.js)
- [tests/unit/cli-build-artifacts.test.js](tests/unit/cli-build-artifacts.test.js)
- [tests/unit/custom-server-h2c.test.cjs](tests/unit/custom-server-h2c.test.cjs)
- [tests/unit/custom-server-peer-headers.test.js](tests/unit/custom-server-peer-headers.test.js)
- [tests/unit/dashboard-guard.test.js](tests/unit/dashboard-guard.test.js)
- [tests/unit/local-request-peer-trust-3294.test.js](tests/unit/local-request-peer-trust-3294.test.js)
- [tests/unit/open-package-external.test.js](tests/unit/open-package-external.test.js)
- [tests/unit/standalone-assets.test.js](tests/unit/standalone-assets.test.js)

</details>



9Router protects its management dashboard, backend state mutations, and LLM API surface using a multi-layered security model. This encompasses password-based authentication, enterprise Single Sign-On (SSO), progressive brute-force rate limiting, and robust request guarding implemented across `src/dashboardGuard.js` [src/dashboardGuard.js:1-204]() and `custom-server.js` [custom-server.js:49-74]().

For detailed information on specific components, refer to the following child pages:
- [Dashboard Authentication & Sessions](#11.1) — Password login, bcrypt, session cookies, login rate limiter, API key gating.
- [Enterprise SSO (OIDC & SAML)](#11.2) — authMode options, OIDC discovery, SAML 2.0 setup, Profile page SSO admin UI.
- [Request Guarding & Trusted Peers](#11.3) — dashboardGuard.js, custom-server.js H2C/peer headers, trustedPeer, tunnel access restrictions.

---

## Dashboard Authentication & Sessions

The management dashboard relies on password authentication secured via `bcrypt` hashing, with session state maintained through secure cookies. To mitigate credential-stuffing and brute-force attacks, login validation coordinates with an in-memory progressive lockout mechanism (`src/lib/auth/loginLimiter.js` [src/lib/auth/loginLimiter.js:1-64]()) that tracks failed attempts per client IP and escalates lockout durations.

For details, see [Dashboard Authentication & Sessions](#11.1).

### Authentication and Login Limiter Flow

```mermaid
graph TD
    A["HTTP POST /api/auth/login"] --> B["checkLock() in src/lib/auth/loginLimiter.js"];
    B -- "Locked" --> C["Return 429 Too Many Attempts"];
    B -- "Not Locked" --> D["Verify password with bcrypt"];
    D -- "Failure" --> E["recordFail() in src/lib/auth/loginLimiter.js"];
    E --> F{"Threshold exceeded?"};
    F -- "Yes" --> G["Escalate lockout level"];
    F -- "No" --> H["Return 401 Invalid Password"];
    D -- "Success" --> I["recordSuccess() in src/lib/auth/loginLimiter.js"];
    I --> J["setDashboardAuthCookie() in src/lib/auth/dashboardSession.js"];
    J --> K["Grant Dashboard Access"];
```

Sources:
- [src/lib/auth/loginLimiter.js:1-64]()
- [src/dashboardGuard.js:174-193]()

---

## Enterprise SSO (OIDC & SAML)

Organizations requiring centralized identity management can configure 9Router to authenticate via OpenID Connect (OIDC) or SAML 2.0 protocols. The authentication mode is governed by the `authMode` property managed through settings routes and database repositories. Administrators can initiate OIDC or SAML authentication workflows through dedicated API endpoints (`src/dashboardGuard.js` [src/dashboardGuard.js:30-31]()).

For details, see [Enterprise SSO (OIDC & SAML)](#11.2).

### SSO Configuration Architecture

```mermaid
graph TD
    A["Dashboard Login UI"] --> B["GET /api/auth/oidc"];
    B --> C["buildOidcAuthorizationUrl()"];
    C --> D["Redirect to Identity Provider"];
    D --> E["GET /api/auth/oidc/callback"];
    E --> F["verifyOidcIdToken()"];
    F --> G["setDashboardAuthCookie() in src/lib/auth/dashboardSession.js"];
```

Sources:
- [src/dashboardGuard.js:30-31]()

---

## Request Guarding & Trusted Peers

Request routing and access control are centrally enforced by `src/dashboardGuard.js` [src/dashboardGuard.js:1-204](), which acts as the Next.js middleware interceptor. It evaluates public API paths, LLM routes (`/v1`, `/codex`), local-only administrative actions (`/api/mcp/`, `/api/headroom/`), and protected dashboard mutations. To prevent IP spoofing, `custom-server.js` [custom-server.js:49-74]() stamps unspoofable TCP peer addresses into `x-9r-real-ip` protected by a per-process cryptographic token (`src/lib/auth/trustedPeer.js` [src/lib/auth/trustedPeer.js:1-7]()).

For details, see [Request Guarding & Trusted Peers](#11.3).

### Request Guarding & Trust Validation Pipeline

```mermaid
graph TD
    A["Incoming HTTP Request"] --> B["isLocalRequest() in src/dashboardGuard.js"];
    B --> C{"Is Public LLM API? (/v1, /codex)"};
    C -- "Yes" --> D{"Is Local Peer or Valid API Key?"};
    D -- "Yes" --> E["Allow Request Processing"];
    D -- "No" --> F["Reject with 401 Unauthorized"];
    C -- "No" --> G{"Is Local-Only Path? (/api/mcp)"};
    G -- "Yes" --> H{"Is Valid CLI Token / Local Session?"};
    H -- "Yes" --> E;
    H -- "No" --> I["Reject with 403 Forbidden"];
    G -- "No" --> J{"Is Protected Dashboard API?"};
    J -- "Yes" --> K{"Is Authenticated Session?"};
    K -- "Yes" --> E;
    K -- "No" --> F;
    J -- "No" --> E;
```

Sources:
- [src/dashboardGuard.js:1-204]()
- [custom-server.js:49-74]()
- [src/lib/auth/trustedPeer.js:1-7]()

---


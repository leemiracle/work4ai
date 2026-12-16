<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 15 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api-server/src/app.ts](apps/api-server/src/app.ts)
- [apps/web/src/app/auth/login/_components/login-content.tsx](apps/web/src/app/auth/login/_components/login-content.tsx)
- [apps/web/src/app/auth/login/page.tsx](apps/web/src/app/auth/login/page.tsx)
- [apps/web/src/app/setup-error/page.tsx](apps/web/src/app/setup-error/page.tsx)
- [apps/web/src/lib/api-fetch.ts](apps/web/src/lib/api-fetch.ts)
- [apps/web/src/lib/auth/auth-provider.tsx](apps/web/src/lib/auth/auth-provider.tsx)
- [apps/web/src/lib/navigation.test.ts](apps/web/src/lib/navigation.test.ts)
- [apps/web/src/lib/navigation.ts](apps/web/src/lib/navigation.ts)
- [apps/web/src/proxy.ts](apps/web/src/proxy.ts)
- [docs/self-hosting.md](docs/self-hosting.md)
- [packages/api/src/lib/cors-contract.test.ts](packages/api/src/lib/cors-contract.test.ts)
- [packages/api/src/lib/public-origins.test.ts](packages/api/src/lib/public-origins.test.ts)
- [packages/api/src/lib/public-origins.ts](packages/api/src/lib/public-origins.ts)

</details>



This page provides a high-level overview of common failure modes encountered in OneCLI across setup validation, origin configuration, gateway-side requests, and channel connectivity. It serves as the parent node linking to detailed child pages addressing specific problem domains.

OneCLI’s distributed architecture involves tightly coordinated components:
- The Next.js web dashboard, which performs early setup validation and hosts UI flows,
- The API control plane (`api-server`), serving requests and enforcing CORS and session policies,
- The Rust-based gateway proxy that intercepts and injects credentials into outbound requests, and
- Hosted sandboxes orchestrated by the runner and channel adapter processes.

Failures in any layer typically manifest as:
- Setup validation errors detected by the dashboard before allowing login,
- Origin and URL misconfigurations causing CORS or OAuth redirect failures,
- Gateway credential injection misses or TLS trust issues with upstream services,
- Errors starting, parking, or communicating with sandboxes for hosted agents.

This page introduces these common issues and points to dedicated child pages with full diagnostic and remediation instructions.

---

## Setup & Origin Configuration Errors

OneCLI validates critical setup parameters at dashboard startup through a specialized middleware proxy (`apps/web/src/proxy.ts`). This logic ensures required environment secrets like `BETTER_AUTH_SECRET` (for session signing) and `SECRET_ENCRYPTION_KEY` (for secret encryption) are present before the user may interact with the dashboard UI.

If setup validation fails, users are redirected to a descriptive error page (`/setup-error`) which provides guidance tailored for each fault:

```mermaid
flowchart TD
    A["User HTTP Request"]
    B["Dashboard Middleware: proxy(request)"]
    C["Evaluate getSetupError()"]
    D{"IS_CLOUD?"}
    E{"Better Auth Secret Missing?"}
    F{"Encryption Key Missing?"}
    G["Redirect to /setup-error?code=<error_code>"]
    H["Allow Request Through"]

    A --> B --> C --> D
    D -- Yes --> H
    D -- No --> E
    E -- Yes --> G
    E -- No --> F
    F -- Yes --> G
    F -- No --> H
```

The two most common setup errors are:
- **Missing Authentication Secret (`missing-auth-secret`)**: Blocks session signing, preventing login. Requires generating a 32-byte base64 secret and setting `BETTER_AUTH_SECRET`.
- **Missing Encryption Key (`missing-encryption-key`)**: Prevents secret encryption at rest. Requires generating a 32-byte base64 key and setting `SECRET_ENCRYPTION_KEY`.

Both errors are surfaced early in the startup sequence to avoid confounding failures downstream [apps/web/src/proxy.ts:16-33](), [apps/web/src/app/setup-error/page.tsx:9-103]().

Origin misconfiguration issues — such as incorrect `ONECLI_EXTERNAL_URL`, mismatched OAuth redirect URIs, or improper CORS origin allowances — can cause cross-origin resource failures and blocked authentication redirects. OneCLI resolves and validates deployment URL settings during startup to prevent these errors. Misconfigured external, API, or gateway URLs may lead to failed OAuth handshakes or blocked API calls, especially in proxy vs ports networking mode [packages/api/src/lib/public-origins.ts:1-170]().

For full guidance on setup validation, environment variables, CORS policy, and origin URL diagnosis, see the child page **[Setup & Origin Errors](#15.1)**.

---

## Gateway & Sandbox Operational Issues

The gateway proxy (`apps/gateway/`) plays a central role by intercepting outbound requests from hosted agent sandboxes and injecting credentials as configured by attached grants and secrets. Failures here include:

- **Credential Injection Misses**: Where the gateway fails to attach required headers or tokens due to misconfiguration or missing policy grants.
- **TLS CA Trust Failures**: If client certificates or CA certificates are missing or invalid, upstream HTTPS connections fail.
- **Timeouts and Upstream Errors**: Unresponsive or slow upstream services cause gateway timeouts.
- **Licensing Enforcement Responses**: The gateway may return blocking responses for unlicensed features.
- **Sandbox Start/Park Failures**: Problems starting or gracefully stopping hosted sandboxes for agents.

Diagnosing these errors often involves inspecting gateway logs, verifying policy correctness, ensuring CA bundles are trusted, and checking sandbox lifecycle events recorded by the runner.

For detailed troubleshooting steps and diagnostic commands related to gateway request flow, sandbox lifecycle, and credential injection, see the child page **[Gateway & Sandbox Issues](#15.2)**.

---

## How Setup, Origins, Gateway, and Channels Interrelate

The system’s components depend on correct setup and origin resolution to function smoothly:

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["End User"]
        Agent["Hosted AI Agent"]
        Browser["Web Browser"]
        ChannelClient["Channel Client (Slack, etc.)"]
    end

    subgraph "Code Entity Space"
        Dashboard["apps/web (Next.js Dashboard)"]
        ProxyMW["proxy() Middleware"]
        ApiServer["apps/api-server (Hono API server)"]
        Gateway["apps/gateway (Rust Gateway)"]
        Runner["apps/runner (Agent Sandboxes)"]
        ChannelAdapter["apps/channel-adapter"]
    end

    User -->|Browser Request| Browser
    Browser -->|HTTP / WebSocket| Dashboard
    Dashboard -->|Setup Validation| ProxyMW
    ProxyMW -->|API Requests| ApiServer
    ApiServer -->|Credential & Policy Logic| Gateway
    Gateway -->|Credential Injection & Proxy| Runner
    Runner -->|Executes| Agent

    ChannelClient -->|Inbound Messages| ChannelAdapter
    ChannelAdapter -->|Event Streams| ApiServer
    ApiServer -->|Controls & Commands| Runner

    style Natural Language Space fill:none,stroke-dashed,stroke-width:1px
    style Code Entity Space fill:none,stroke,stroke-width:1px
```

- The **dashboard** enforces setup correctness early (via the proxy middleware) to allow safe access.
- The **API server** enforces policy and origin trust, responding only to allowed CORS origins.
- The **gateway** performs credential injection into upstream calls on behalf of agents.
- The **runner** manages sandbox lifecycle and user-agent turn execution.
- The **channel adapter** integrates messaging platforms to reach agents via channels.

Failures in setup or origin configuration often cascade, causing gateway injection or sandbox failures. Proper environment variable configuration and deployment topology awareness prevent many common issues.

---

## Child Pages for Detailed Troubleshooting

- **[Setup & Origin Errors](#15.1)** — Deep dive into setup validation failures: missing secrets, migration errors, misconfigured URLs, CORS errors, OAuth redirect mismatches, and best practices to fix them.
- **[Gateway & Sandbox Issues](#15.2)** — Step-by-step methods to debug gateway credential injection problems, TLS trust and certificate issues, upstream connectivity failures, unlicensed gateway enforcement, and sandbox lifecycle errors.

---

## Summary Table of Common Symptoms and Their High-Level Causes

| Symptom                            | Likely Cause                              | Diagnostic Starting Point                      | Child Page              |
|----------------------------------|------------------------------------------|-----------------------------------------------|------------------------|
| Redirect to `/setup-error`        | Missing `BETTER_AUTH_SECRET` or `SECRET_ENCRYPTION_KEY` | `apps/web/src/proxy.ts:getSetupError()`       | 15.1 Setup & Origin Errors |
| API calls fail with CORS errors   | Origin config mismatch or untrusted origin | `apps/api-server/src/app.ts` CORS config      | 15.1 Setup & Origin Errors |
| OAuth login fails or loops        | Incorrect OAuth redirect URI or URL config | OAuth client config in dashboard + API logs   | 15.1 Setup & Origin Errors |
| Gateway requests missing headers  | Missing or incorrect grant/policy rules | Gateway logs and policy cache inspection      | 15.2 Gateway & Sandbox Issues |
| Gateway TLS connection refused    | Missing CA or client certificate trust  | Gateway TLS config and sandbox trust setup    | 15.2 Gateway & Sandbox Issues |
| Sandboxes fail to start or stop   | Runner or sandbox supervisor errors      | Runner service logs and sandbox events        | 15.2 Gateway & Sandbox Issues |
| Channel messages not delivered    | Channel adapter or credential rotation faults | Channel adapter logs and connection resets    | 15.2 Gateway & Sandbox Issues |

For comprehensive diagnostics and fixes, explore the relevant child pages.

---

# References

- Setup validation middleware and error page: [apps/web/src/proxy.ts:1-138](), [apps/web/src/app/setup-error/page.tsx:1-109]()
- Origin and URL environment resolution: [packages/api/src/lib/public-origins.ts:1-170]()
- API server CORS configuration: [apps/api-server/src/app.ts:1-107]()
- Authentication mode dispatch: [apps/web/src/lib/auth/auth-provider.tsx:1-35](), [apps/web/src/app/auth/login/page.tsx:1-51]()
- Docker container setup and environment secrets: [docs/self-hosting.md:1-153]()

---

# End of Section 15: Troubleshooting

---


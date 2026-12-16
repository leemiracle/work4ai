<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · extra page Authentication System · fetched 2026-11-16 -->

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/app/auth/login/_components/login-content.tsx](apps/web/src/app/auth/login/_components/login-content.tsx)
- [apps/web/src/app/auth/login/page.tsx](apps/web/src/app/auth/login/page.tsx)
- [apps/web/src/app/setup-error/page.tsx](apps/web/src/app/setup-error/page.tsx)
- [apps/web/src/lib/api/attachments.ts](apps/web/src/lib/api/attachments.ts)
- [apps/web/src/lib/api/client.test.ts](apps/web/src/lib/api/client.test.ts)
- [apps/web/src/lib/api/client.ts](apps/web/src/lib/api/client.ts)
- [apps/web/src/lib/auth/auth-provider.tsx](apps/web/src/lib/auth/auth-provider.tsx)
- [apps/web/src/lib/auth/auth-server.ts](apps/web/src/lib/auth/auth-server.ts)
- [apps/web/src/lib/auth/use-post-auth-redirect.ts](apps/web/src/lib/auth/use-post-auth-redirect.ts)
- [apps/web/src/lib/cli-auth/api.test.ts](apps/web/src/lib/cli-auth/api.test.ts)
- [apps/web/src/lib/cli-auth/api.ts](apps/web/src/lib/cli-auth/api.ts)
- [apps/web/src/lib/navigation.test.ts](apps/web/src/lib/navigation.test.ts)
- [apps/web/src/lib/navigation.ts](apps/web/src/lib/navigation.ts)
- [apps/web/src/proxy.ts](apps/web/src/proxy.ts)
- [packages/api/src/middleware/auth/api-key.ts](packages/api/src/middleware/auth/api-key.ts)
- [packages/api/src/middleware/auth/resolve.ts](packages/api/src/middleware/auth/resolve.ts)
- [packages/api/src/routes/user.ts](packages/api/src/routes/user.ts)
- [packages/api/src/services/api-key-service.ts](packages/api/src/services/api-key-service.ts)
- [packages/api/src/services/audit-service.ts](packages/api/src/services/audit-service.ts)

</details>



The Authentication System manages user access to the OneCLI web dashboard, API control plane, and CLI sessions. It handles session lifecycle via `better-auth`, post-authentication synchronization, CLI device-auth flows, setup pre-flight verification, and tenant membership enforcement.

---

## Authentication Modes & Session Architecture

OneCLI operates under a dual-mode identity model determined at runtime by environment configuration. In self-hosted environments, session handling relies on `better-auth` backed by PostgreSQL tables (such as `sessions` and `users`), while cloud deployments integrate with AWS Cognito or enterprise identity providers.

- **Session Persistence**: Self-hosted sessions run on database-backed tokens managed via `better-auth`.
- **Shared Secrets**: The `BETTER_AUTH_SECRET` environment variable acts as the signing HMAC key for cookies, shared between the Next.js frontend, Hono API server, and the Rust credential-injection gateway.
- **API Key & CLI Credential Mapping**: Programmatic and CLI access leverage personal (`oc_`) and organization (`oc_org_`) tokens mapped through `apiKey` models.

**Sources:** [apps/web/src/lib/auth/auth-server.ts:13-21](), [packages/api/src/middleware/auth/api-key.ts:40-94](), [packages/api/src/services/api-key-service.ts:6-43]()

---

## Setup Validation and Error Interception

Before handling application requests, the Next.js middleware performs pre-flight verification to ensure required secrets and encryption keys are present. If a misconfiguration is detected, the request is intercepted and redirected to the setup-error view.

### Pre-flight Verification Logic
The `getSetupError` function inside the proxy middleware checks for foundational environment variables [apps/web/src/proxy.ts:16-33]():
1. **Auth Secret**: `BETTER_AUTH_SECRET` must be configured so sessions can be cryptographically signed [apps/web/src/proxy.ts:22-25]().
2. **Encryption Key**: `SECRET_ENCRYPTION_KEY` must be provided to secure stored secrets at rest [apps/web/src/proxy.ts:27-30]().

When an error condition is met, requests to non-API paths are redirected to `/setup-error` carrying a specific query code [apps/web/src/proxy.ts:77-82](). The setup-error page renders diagnostic instructions and shell commands (such as `openssl rand -base64 32`) to remediate the missing environment [apps/web/src/app/setup-error/page.tsx:10-58]().

Title: Setup Validation and Error Interception Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Inbound Dashboard Request"] --> B["Proxy Middleware Check"]
    B --> C{"Is Setup Valid?"}
    C -- "No: Missing Secret or Key" --> D["Redirect to /setup-error?code=..."]
    C -- "Yes" --> E["Process Request / Inject Headers"]
    end

    subgraph "Code Entity Space"
    A --> PXY["proxy(request) in apps/web/src/proxy.ts"]
    PXY --> VLD["getSetupError()"]
    VLD -- "missing-auth-secret / missing-encryption-key" --> SEP["SetupErrorPage in apps/web/src/app/setup-error/page.tsx"]
    VLD -- "null" --> NXT["NextResponse.next()"]
    end
```

**Sources:** [apps/web/src/proxy.ts:16-82](), [apps/web/src/app/setup-error/page.tsx:10-103]()

---

## Login, Signup, and Post-Auth Redirects

The login and signup flows transition users from authentication providers into the OneCLI workspace hierarchy. Because initial organization, workspace, and default agent provisioning happen lazily upon session establishment, freshly authenticated visitors must pass through a synchronization hook.

### Post-Auth Synchronization Hook
The `usePostAuthRedirect` hook manages user redirection post-login [apps/web/src/lib/auth/use-post-auth-redirect.ts:23-27](). 
- It pings the session endpoint (`GET /v1/auth/session`), which evaluates membership state and provisions personal workspaces if absent [apps/web/src/lib/auth/use-post-auth-redirect.ts:50-56]().
- It checks `localStorage` for pending callbacks such as `claimCallbackUrl` or `inviteCallbackUrl`, routing users directly to their destination or redeeming invitation tokens via `/v1/invitations/accept` [apps/web/src/lib/auth/use-post-auth-redirect.ts:42-104]().
- It handles rate limits (`429`) and authentication expiry (`401`), triggering sign-out or retry prompts when necessary [apps/web/src/lib/auth/use-post-auth-redirect.ts:113-124]().

Title: Post-Authentication Redirection and Provisioning Flow
```mermaid
sequenceDiagram
    participant U as "User Browser"
    participant H as "usePostAuthRedirect Hook"
    participant API as "API Server (/v1/auth/session)"
    participant DB as "PostgreSQL Database"

    U->>H: Authentication Successful
    H->>API: GET /v1/auth/session (with cookies)
    API->>DB: Resolve User & Active Memberships
    DB-->>API: User Record / Provision Default Workspace
    API-->>H: 200 OK with { workspaceId }
    alt Invitation / Claim Pending
        H->>API: POST /v1/invitations/accept
        API-->>H: Joined Organization ID
        H->>U: Redirect to /org/{id}/workspaces
    else Standard Login
        H->>U: Redirect to /w/{workspaceId}/overview or /org
    end
```

**Sources:** [apps/web/src/lib/auth/use-post-auth-redirect.ts:23-141](), [packages/api/src/middleware/auth/resolve.ts:11-34]()

---

## CLI Authentication Sessions

To authenticate external CLI clients against a workspace, OneCLI provides a device-auth handshake flow managed through web UI confirmation screens and API routes.

### CLI Session Workflow
1. The CLI initiates an auth request, generating a short-lived device code.
2. The user visits the CLI connect screen in the web dashboard, where `getCliConnectOptions` fetches the user's available organizations and workspaces [apps/web/src/lib/cli-auth/api.ts:19-21]().
3. The user confirms the session by posting the device code and target workspace ID (`X-Workspace-Id` header) to `/v1/auth/cli/confirm` via `confirmCliSession` [apps/web/src/lib/cli-auth/api.ts:32-45]().
4. The API associates the CLI session with the authenticated user and grants the CLI a scoped API token.

**Sources:** [apps/web/src/lib/cli-auth/api.ts:1-45](), [apps/web/src/lib/cli-auth/api.test.ts:23-52]()

---

## Tenant Session Enforcement and Workspace Resolution

When requests hit the API control plane, active session headers are validated and scoped to specific organizations and workspaces using membership resolution helpers.

### Membership Fences
The tenancy resolution layer enforces strict permission boundaries [packages/api/src/middleware/auth/resolve.ts:35-111]():
- `hasActiveMembership`: Validates whether a user holds an active membership status within a target organization [packages/api/src/middleware/auth/resolve.ts:35-44]().
- `resolveOrganizationId`: Inspects the `x-organization-id` header against user membership bindings [packages/api/src/middleware/auth/resolve.ts:46-59]().
- `resolveWorkspaceId`: Inspects `x-workspace-id`, verifying that the target workspace belongs to an organization where the user holds membership [packages/api/src/middleware/auth/resolve.ts:61-111](). In cloud deployments, fallback to default workspaces is disabled to prevent cross-tenant leakage [packages/api/src/middleware/auth/resolve.ts:67-70]().

**Sources:** [packages/api/src/middleware/auth/resolve.ts:1-111](), [packages/api/src/services/audit-service.ts:1-127]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo mickael-kerjean/filestash · page 5 Authentication and User Management · fetched 2026-11-19 -->

# Authentication and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/ctrl_boot_frontoffice.js](public/assets/boot/ctrl_boot_frontoffice.js)
- [public/assets/model/config.js](public/assets/model/config.js)
- [public/assets/model/session.js](public/assets/model/session.js)
- [public/assets/pages/connectpage/ctrl_form.js](public/assets/pages/connectpage/ctrl_form.js)
- [public/assets/pages/connectpage/ctrl_form_state.js](public/assets/pages/connectpage/ctrl_form_state.js)
- [public/assets/pages/ctrl_homepage.js](public/assets/pages/ctrl_homepage.js)
- [public/assets/pages/ctrl_logout.js](public/assets/pages/ctrl_logout.js)
- [public/assets/pages/filespage/cache.js](public/assets/pages/filespage/cache.js)
- [public/assets/pages/filespage/model_acl.js](public/assets/pages/filespage/model_acl.js)
- [server/pkg/core/tracer.go](server/pkg/core/tracer.go)
- [server/pkg/journal/index.go](server/pkg/journal/index.go)
- [server/pkg/journal/observation.go](server/pkg/journal/observation.go)
- [server/pkg/journal/publish.go](server/pkg/journal/publish.go)
- [server/pkg/journal/ring.go](server/pkg/journal/ring.go)
- [server/pkg/journal/subscribe.go](server/pkg/journal/subscribe.go)
- [server/pkg/session/handler.go](server/pkg/session/handler.go)
- [server/pkg/tracer/propagation.go](server/pkg/tracer/propagation.go)

</details>



This page documents the authentication systems, session lifecycle, cookie encryption models, and user management capabilities in Filestash. Filestash operates without a local user database, instead authenticating directly against target storage backends or through external identity providers and middleware systems.

For details about the login user interface, initial state bootstrapping, and frontend connection flow, see [Connection Page](#5.1).
For deep technical information regarding specific authentication middleware providers (such as OAuth/SSO, SAML, LDAP, htpasswd, local auth, and WordPress RBAC), brute-force protection, and token handling, see [Authentication Methods](#5.2).

---

## 1. Architectural Overview and Child Pages

Filestash decouples session verification from backend storage integration. When a client submits credentials, the server validates them against the target storage backend or an identity provider, encrypts the resulting session context, and injects it into a secure cookie or bearer token.

- **Connection UI & State**: Managed via frontend form components and state managers (`public/assets/pages/connectpage/ctrl_form.js`, `public/assets/pages/connectpage/ctrl_form_state.js`), detailed in [Connection Page](#5.1).
- **Authentication Middlewares**: Handled via server-side plugins and core routing handlers (`server/pkg/session/handler.go`), detailed in [Authentication Methods](#5.2).

Sources:
- [public/assets/pages/connectpage/ctrl_form.js:1-30]()
- [server/pkg/session/handler.go:35-124]()

---

## 2. Session Lifecycle and Handlers

The session lifecycle is governed by a set of core API handlers implemented in `server/pkg/session/handler.go`. These handlers manage retrieving session state, authenticating connections, terminating sessions, and handling OAuth handshakes.

### Session Lifecycle State Transitions

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GetSessionState"] --> B["AuthenticateCredentials"]
        B --> C["EstablishConnection"]
        C --> D["TerminateSessionLogout"]
    end

    subgraph "CodeEntitySpace [server/pkg/session/handler.go]"
        E["SessionGet"] --> F["SessionAuthenticate"]
        F --> G["files.NewBackend"]
        G --> H["SessionLogout"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources:
- [server/pkg/session/handler.go:35-60]()
- [server/pkg/session/handler.go:61-124]()
- [server/pkg/session/handler.go:126-159]()

### Core Session Handlers
- **`SessionGet`**: Inspects the incoming `ctx.Backend` and `ctx.Session` to determine whether an active session exists, returning user home paths and authorization tokens [server/pkg/session/handler.go:35-59]().
- **`SessionAuthenticate`**: Processes incoming connection payloads, instantiates backend clients via `files.NewBackend()`, evaluates OAuth tokens if applicable, encrypts session state, and injects the authorization token [server/pkg/session/handler.go:61-124]().
- **`SessionLogout`**: Asynchronously closes active backend connection handles, clears cookies (`COOKIE_NAME_ADMIN`, `COOKIE_NAME_PROOF`), and records audit logs [server/pkg/session/handler.go:126-159]().
- **`SessionOAuthBackend`**: Initiates third-party OAuth authentication flows by parsing service variables and building redirect URLs [server/pkg/session/handler.go:161-199]().

Sources:
- [server/pkg/session/handler.go:35-199]()

---

## 3. Cookie Encryption and Token Model

Upon successful authentication in `SessionAuthenticate`, the session map is serialized to JSON and obfuscated using encryption functions derived from server secret keys [server/pkg/session/handler.go:101-112](). 

### Session Obfuscation Pipeline

```mermaid
sequenceDiagram
    participant "Client" as cl
    participant "SessionAuthenticate()" as sa
    participant "json.Marshal()" as jm
    participant "EncryptString()" as es
    participant "token.Inject()" as ti

    cl->>sa: POST /api/session (Credentials)
    sa->>jm: Serialize session map
    jm->>es: Encrypt with SECRET_KEY_DERIVATE_FOR_USER
    es->>ti: Inject encrypted payload into cookie/bearer
    ti->>cl: Set-Cookie response header
```
Sources:
- [server/pkg/session/handler.go:101-116]()

The encrypted token securely packages backend connection attributes without exposing raw credentials to client-side storage, protecting against token theft and session tampering.

Sources:
- [server/pkg/session/handler.go:101-124]()

---

## 4. User Access Control and Authorization

Authorization in Filestash operates across multiple decoupled layers, combining storage-level backend checks, route middleware enforcement, and frontend reactive permission models.

| Layer | Implementation Details | Code Reference |
| :--- | :--- | :--- |
| **Backend ACLs** | Storage-native permissions (read, write, delete) evaluated during file operations. | [server/pkg/files/]() |
| **Route Middleware** | Restricts endpoints using session state checks and role verification. | [server/pkg/session/handler.go:200-204]() |
| **Frontend Permissions** | Reactive permission mappings regulating UI action visibility (e.g., `can_create_file`, `can_delete`). | [public/assets/pages/filespage/model_acl.js:1-30]() |

Sources:
- [server/pkg/session/handler.go:200-204]()
- [public/assets/pages/filespage/model_acl.js:1-30]()

---

## 5. Audit Logging and Security Observations

The session and authentication packages integrate with the journal infrastructure (`server/pkg/journal/`) to record security events, session mutations, and audit trails.

### Audit Event Publishing Flow

```mermaid
graph TD
    subgraph "AuditPipeline [server/pkg/journal]"
        A["PublishSession()"] --> B["Observation[SessionOp]"]
        B --> C["emit[SessionOp]()"]
        C --> D["journal.Set() Ring Buffer"]
    end
```
Sources:
- [server/pkg/journal/index.go:27-30]()
- [server/pkg/journal/publish.go:34-48]()
- [server/pkg/journal/publish.go:63-69]()

Operations such as `auth`, `get`, `logout`, and `middleware` publish structured observations (`SessionOp`) into a thread-safe ring buffer for monitoring and telemetry [server/pkg/journal/index.go:27-30](), [server/pkg/journal/publish.go:34-48]().

Sources:
- [server/pkg/journal/index.go:27-30]()
- [server/pkg/journal/publish.go:34-48]()
- [server/pkg/journal/publish.go:63-69]()

---


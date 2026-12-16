<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 7 Authentication and Authorization · fetched 2026-11-12 -->

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/auth/CHANGELOG.md
- packages/auth/package.json
- packages/auth/src/Hash.ts
- packages/auth/src/JWT.ts
- packages/auth/src/auth.ts
- packages/auth/src/index.ts
- packages/auth/src/oauth.ts
- packages/auth/test/Auth.test.ts
- packages/auth/test/Authentication.test.ts
- packages/auth/test/Middleware.test.ts

</details>



This page covers the `@colyseus/auth` package: its HTTP route structure, callback-based configuration interface, JWT utilities, password hashing, and OAuth integration. It explains how authentication integrates at both the Express HTTP layer and the Colyseus room layer.

For room-level `onAuth()` hook behavior and how auth data is attached to `client.auth`, see [Room-Level Authentication](#7.4). For JWT token lifecycle and the `Hash` utility in depth, see [JWT and Token Management](#7.2). For OAuth provider setup, see [OAuth Integration](#7.3).

---

## Package Overview

`@colyseus/auth` is an optional package (`packages/auth`) that provides:

- Email/password registration and login routes
- Anonymous sign-in
- Password reset flow (forgot/reset)
- Email address confirmation
- OAuth via the `grant` library
- JWT signing, verification, and Express/better-call middleware
- Configurable password hashing

It is a peer dependency consumer of `@colyseus/core` and `express`.

Sources: [packages/auth/package.json:1-70]()

---

## Architecture

**Auth integration diagram — `@colyseus/auth` in context**

```mermaid
flowchart TD
    Client["Client (Browser / SDK)"]
    ExpressApp["Express App"]
    AuthRouter["auth.routes() Router\n/auth/*"]
    OAuthRouter["oauth.routes() Router\n/auth/provider/*"]
    JWTMiddleware["auth.middleware()\n(JWT.middleware)"]
    RoomOnAuth["Room.onAuth()"]
    ClientAuth["client.auth"]
    MatchMaker["matchMaker\n(@colyseus/core)"]
    Presence["Presence (token blacklist)"]

    Client -->|"POST /auth/login\nPOST /auth/register\nPOST /auth/anonymous"| AuthRouter
    Client -->|"GET /auth/provider/:providerId"| OAuthRouter
    AuthRouter -->|"JWT token in response"| Client
    OAuthRouter -->|"JWT token via postMessage"| Client
    Client -->|"WebSocket upgrade + token"| RoomOnAuth
    RoomOnAuth -->|"populates"| ClientAuth
    AuthRouter -->|"invalidate reset tokens"| Presence
    JWTMiddleware -->|"protects HTTP routes"| ExpressApp
    AuthRouter -->|"onReady"| MatchMaker
```

Sources: [packages/auth/src/auth.ts:1-439](), [packages/auth/src/oauth.ts:1-245](), [packages/auth/src/JWT.ts:1-128]()

---

## The `auth` Object

The top-level export is the `auth` singleton defined in [packages/auth/src/auth.ts:65-430](). It holds:

| Property / Method | Type | Purpose |
|---|---|---|
| `auth.settings` | `AuthSettings` | Callbacks for user lookup, registration, hashing, token generation |
| `auth.prefix` | `string` | Route prefix (default: `"/auth"`) |
| `auth.backend_url` | `string` | Base URL, auto-detected from first request |
| `auth.oauth` | `oauth` object | OAuth provider management |
| `auth.middleware` | `JWT.middleware` | JWT verification middleware (Express + better-call) |
| `auth.routes(settings?)` | `Router` | Mounts all auth HTTP routes onto an Express `Router` |

### Mounting the Router

```
app.use(auth.prefix, auth.routes({ ...settings }));
```

The `settings` argument accepts a `Partial<AuthSettings>` and merges with the defaults. See [packages/auth/src/auth.ts:139-429]().

---

## `AuthSettings` Callbacks

All behavior is configured through callbacks on `auth.settings`. Required callbacks must be implemented; optional ones gate specific features.

| Callback | Required | Signature | Purpose |
|---|---|---|---|
| `onFindUserByEmail` | Yes | `(email) => Promise<{password, ...}>` | Look up user by email |
| `onRegisterWithEmailAndPassword` | Yes | `(email, password, options) => Promise<unknown>` | Persist new user |
| `onRegisterAnonymously` | Optional | `(options) => Promise<unknown>` | Persist anonymous user; falls back to in-memory object |
| `onForgotPassword` | Optional | `(email, html, link) => Promise<boolean>` | Send reset email; required alongside `onResetPassword` |
| `onResetPassword` | Optional | `(email, password) => Promise<unknown>` | Apply new password |
| `onSendEmailConfirmation` | Optional | `(email, html, link) => Promise<unknown>` | Send confirmation email after registration |
| `onEmailConfirmed` | Optional | `(email) => Promise<unknown>` | Invoked when confirmation link is visited |
| `onParseToken` | Optional | `(jwt) => Promise<unknown>` | Transform JWT payload for `/userdata` response |
| `onGenerateToken` | Optional | `(userdata) => Promise<string>` | Customize JWT encoding; defaults to `JWT.sign(userdata)` |
| `onHashPassword` | Optional | `(password) => Promise<string>` | Override password hashing; defaults to `Hash.make(password)` |

Sources: [packages/auth/src/auth.ts:28-43](), [packages/auth/src/auth.ts:76-126]()

---

## HTTP Routes

`auth.routes()` registers the following Express routes under `auth.prefix` (default `/auth`):

**Auth HTTP route table**

| Method | Path | Auth Required | Description |
|---|---|---|---|
| `POST` | `/auth/login` | No | Validates email+password, returns `{user, token}` |
| `POST` | `/auth/register` | Optional Bearer | Registers email+password user; upgrades anonymous token if Bearer present |
| `POST` | `/auth/anonymous` | No | Signs in anonymously; returns `{user, token}` |
| `POST` | `/auth/forgot-password` | No | Sends password-reset email |
| `GET` | `/auth/reset-password` | No | Renders HTML reset-password form |
| `POST` | `/auth/reset-password` | No | Validates token and updates password; blacklists token via Presence |
| `GET` | `/auth/confirm-email` | No | Validates confirmation token; calls `onEmailConfirmed` |
| `GET` | `/auth/userdata` | JWT (Bearer) | Returns `onParseToken(req.auth)` |
| `GET` | `/auth/provider/:providerId` | No | Initiates OAuth flow (if configured) |
| `GET` | `/auth/provider/:providerId/callback` | No | OAuth callback; returns token via `postMessage` |

Sources: [packages/auth/src/auth.ts:200-430](), [packages/auth/src/oauth.ts:97-224]()

---

## Authentication Flows

**Sequence diagram — email/password registration and login**

```mermaid
sequenceDiagram
    participant C as "Client"
    participant R as "POST /auth/register"
    participant L as "POST /auth/login"
    participant CB as "AuthSettings callbacks"
    participant JWT as "JWT.sign()"

    C->>R: "email, password, [Authorization Bearer]"
    R->>CB: "onFindUserByEmail(email)"
    CB-->>R: "null (new user)"
    R->>CB: "onHashPassword(password)"
    R->>CB: "onRegisterWithEmailAndPassword(email, hashedPw, options)"
    R->>CB: "onFindUserByEmail(email) — re-fetch"
    R->>CB: "onGenerateToken(user)"
    CB-->>R: "signed JWT"
    R-->>C: "{user, token}"

    C->>L: "email, password"
    L->>CB: "onFindUserByEmail(email)"
    CB-->>L: "{id, email, password: hashedPw}"
    L->>L: "Hash.make(req.body.password) === user.password"
    L->>CB: "onGenerateToken(user)"
    CB-->>L: "signed JWT"
    L-->>C: "{user, token}"
```

Sources: [packages/auth/src/auth.ts:213-297]()

**Sequence diagram — anonymous sign-in**

```mermaid
sequenceDiagram
    participant C as "Client"
    participant R as "POST /auth/anonymous"
    participant CB as "onRegisterAnonymously (optional)"
    participant JWT as "JWT.sign()"

    C->>R: "{options}"
    alt "onRegisterAnonymously defined"
        R->>CB: "onRegisterAnonymously(options)"
        CB-->>R: "user object"
    else "fallback"
        R->>R: "{anonymousId: generateId(21), anonymous: true}"
    end
    R->>JWT: "onGenerateToken(user)"
    JWT-->>R: "signed token"
    R-->>C: "{user, token}"
```

Sources: [packages/auth/src/auth.ts:325-342]()

---

## Password Reset Flow

The password reset flow requires both `onForgotPassword` and `onResetPassword` to be implemented. Used reset tokens are blacklisted in `Presence` for the duration of `RESET_PASSWORD_TOKEN_EXPIRATION_MINUTES` (30 minutes) to prevent replay.

```mermaid
sequenceDiagram
    participant C as "Client"
    participant F as "POST /auth/forgot-password"
    participant G as "GET /auth/reset-password"
    participant P as "POST /auth/reset-password"
    participant PR as "Presence"

    C->>F: "{email}"
    F->>F: "JWT.sign({email}, {expiresIn: '30m'})"
    F->>F: "onForgotPassword(email, html, resetLink)"
    F-->>C: "ok"

    C->>G: "?token=..."
    G-->>C: "HTML form"

    C->>P: "{token, password}"
    P->>P: "JWT.verify(token)"
    P->>PR: "get('reset-password:' + token)"
    PR-->>P: "null (not used)"
    P->>P: "onResetPassword(email, Hash.make(password))"
    P->>PR: "setex('reset-password:' + token, '1', 1800)"
    P-->>C: "redirect ?success=..."
```

Sources: [packages/auth/src/auth.ts:344-426]()

---

## JWT Utilities

The `JWT` object ([packages/auth/src/JWT.ts:17-118]()) wraps the `jsonwebtoken` library:

| Method / Property | Description |
|---|---|
| `JWT.sign(payload, options?)` | Signs a payload; uses `JWT.settings.verify.algorithms[0]` (default `HS256`) |
| `JWT.verify<T>(token, options?)` | Verifies and decodes; rejects on invalid/expired tokens |
| `JWT.decode` | Decodes without verification (re-exported from `jsonwebtoken`) |
| `JWT.middleware(options?)` | Returns a `JWTAuthMiddleware` that works with both Express and `better-call` |
| `JWT.settings.secret` | JWT secret; falls back to `process.env.JWT_SECRET` |
| `JWT.settings.verify.algorithms` | Allowed algorithms (default: `['HS256']`) |

### `JWTAuthMiddleware` Dual Mode

`JWT.middleware()` returns a single function that detects its call context:
- **Express**: called as `(req, res, next)` — delegates to `expressjwt`. Sets `req.auth`.
- **better-call**: called as `(ctx)` — manually extracts `Authorization: Bearer <token>`, calls `JWT.verify()`, returns `{ auth: decoded }`.

Sources: [packages/auth/src/JWT.ts:12-117]()

---

## Password Hashing — `Hash`

The `Hash` class ([packages/auth/src/Hash.ts:6-30]()) provides pluggable password hashing.

| Property | Default | Description |
|---|---|---|
| `Hash.algorithm` | `"scrypt"` | Active algorithm |
| `Hash.algorithms["sha1"]` | SHA-1 + salt | Legacy; fast but weaker |
| `Hash.algorithms["scrypt"]` | Node.js `crypto.scrypt` | Default; memory-hard |
| `Hash.make(password, salt?)` | — | Hashes using `Hash.algorithm`; salt defaults to `process.env.AUTH_SALT` or `"## SALT ##"` |

> **Important:** Set `AUTH_SALT` in your environment. The default literal `"## SALT ##"` is only a placeholder.

Sources: [packages/auth/src/Hash.ts:1-30]()

---

## OAuth Integration

OAuth is handled by the `oauth` object in [packages/auth/src/oauth.ts:57-244](), powered by the `grant` library. It integrates with Express sessions and optionally uses Redis (via `connect-redis`) when `matchMaker.presence` has a Redis connection.

**OAuth object members:**

| Member | Description |
|---|---|
| `oauth.defaults` | Base `grant` config (`transport: "session"`, `state: true`, etc.) |
| `oauth.prefix` | Route prefix for OAuth routes (default: `"/provider"`) |
| `oauth.providers` | Map of `OAuthProviderName → OAuthProviderConfig` |
| `oauth.addProvider(id, config)` | Register a provider (`key`, `secret`, `scope`, etc.) |
| `oauth.onCallback(fn)` | Set the callback called on successful OAuth; receives `GrantSession.response` |
| `oauth.routes(callback?)` | Returns an Express Router that mounts the OAuth flow |

**OAuth callback flow:**

```mermaid
sequenceDiagram
    participant U as "User Browser"
    participant G as "GET /auth/provider/:providerId"
    participant GR as "grant middleware"
    participant CB as "GET /auth/provider/:providerId/callback"
    participant OC as "oAuthProviderCallback"
    participant JWT as "auth.settings.onGenerateToken"
    participant W as "window.opener (postMessage)"

    U->>G: "browser redirect"
    G->>GR: "next() if provider configured"
    GR-->>U: "redirect to OAuth provider"
    U-->>CB: "provider redirects back"
    CB->>CB: "read session.grant.response"
    CB->>OC: "oAuthProviderCallback(data, provider)"
    OC-->>CB: "user object"
    CB->>JWT: "onGenerateToken(user)"
    JWT-->>CB: "token"
    CB-->>W: "postMessage({user, token})"
```

Sources: [packages/auth/src/oauth.ts:97-224]()

### Token Upgrade During OAuth

If the OAuth callback receives a `session.grant.dynamic.token`, it calls `JWT.verify()` on it and attaches the decoded payload as `data.upgradingToken`. This allows anonymous-to-authenticated upgrades in the same flow.

Sources: [packages/auth/src/oauth.ts:200-201]()

---

## Token Upgrade Pattern

Both the `/register` endpoint and OAuth support upgrading an anonymous token to a full account. When the client sends an `Authorization: Bearer <anonymous-token>` header during registration:

1. The `Authorization` header is extracted in `POST /auth/register`.
2. `JWT.verify(token)` decodes the anonymous token.
3. The decoded payload is passed as `options.upgradingToken` to `onRegisterWithEmailAndPassword`.
4. The application can then migrate anonymous user data to the new account.

Sources: [packages/auth/src/auth.ts:265-275]()

---

## Environment Variables

| Variable | Used By | Description |
|---|---|---|
| `JWT_SECRET` | `JWT.settings.secret` | Secret for signing/verifying JWTs |
| `AUTH_SALT` | `Hash.make()` | Salt appended before hashing passwords |
| `SESSION_SECRET` | OAuth session middleware | Secret for `express-session` |

Sources: [packages/auth/src/JWT.ts:120-127](), [packages/auth/src/Hash.ts:26](), [packages/auth/src/oauth.ts:111-116]()

---

## Integration With Room Authentication

After a client obtains a JWT token through any of the above flows, it passes the token during the WebSocket join handshake. The `onAuth()` lifecycle hook in a room receives the token and is responsible for verifying it:

```mermaid
flowchart LR
    SDKClient["SDK Client\n(token in header)"]
    MatchMaker["matchMaker\n(seat reservation)"]
    RoomOnAuth["Room.onAuth(client, options, request)"]
    JWTVerify["JWT.verify(token)"]
    ClientAuth["client.auth\n(populated)"]
    JoinReject["join rejected\n(error thrown)"]

    SDKClient -->|"joinOrCreate / join"| MatchMaker
    MatchMaker --> RoomOnAuth
    RoomOnAuth --> JWTVerify
    JWTVerify -->|"valid"| ClientAuth
    JWTVerify -->|"invalid"| JoinReject
```

The room-level `onAuth()` hook, `AuthContext`, and how `client.auth` is populated are covered in detail in [Room-Level Authentication](#7.4).

Sources: [packages/auth/src/JWT.ts:45-52]()

---


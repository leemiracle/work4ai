<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 10 Sync Server · fetched 2026-11-12 -->

# Sync Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/modals/manager/DeleteFileModal.tsx](packages/desktop-client/src/components/modals/manager/DeleteFileModal.tsx)
- [packages/desktop-electron/beforePackHook.ts](packages/desktop-electron/beforePackHook.ts)
- [packages/sync-server/migrations/1719409568000-multiuser.js](packages/sync-server/migrations/1719409568000-multiuser.js)
- [packages/sync-server/migrations/1763873600000-backfill-files-owner.js](packages/sync-server/migrations/1763873600000-backfill-files-owner.js)
- [packages/sync-server/src/account-db.js](packages/sync-server/src/account-db.js)
- [packages/sync-server/src/accounts/openid.ts](packages/sync-server/src/accounts/openid.ts)
- [packages/sync-server/src/accounts/password.js](packages/sync-server/src/accounts/password.js)
- [packages/sync-server/src/accounts/password.test.js](packages/sync-server/src/accounts/password.test.js)
- [packages/sync-server/src/app-account.js](packages/sync-server/src/app-account.js)
- [packages/sync-server/src/app-account.test.js](packages/sync-server/src/app-account.test.js)
- [packages/sync-server/src/app-admin.js](packages/sync-server/src/app-admin.js)
- [packages/sync-server/src/app-admin.test.js](packages/sync-server/src/app-admin.test.js)
- [packages/sync-server/src/app-openid.test.ts](packages/sync-server/src/app-openid.test.ts)
- [packages/sync-server/src/app-openid.ts](packages/sync-server/src/app-openid.ts)
- [packages/sync-server/src/app-sync.test.ts](packages/sync-server/src/app-sync.test.ts)
- [packages/sync-server/src/app-sync.ts](packages/sync-server/src/app-sync.ts)
- [packages/sync-server/src/app-sync/services/files-service.ts](packages/sync-server/src/app-sync/services/files-service.ts)
- [packages/sync-server/src/app.ts](packages/sync-server/src/app.ts)
- [packages/sync-server/src/db.js](packages/sync-server/src/db.js)
- [packages/sync-server/src/load-config.js](packages/sync-server/src/load-config.js)
- [packages/sync-server/src/load-config.test.js](packages/sync-server/src/load-config.test.js)
- [packages/sync-server/src/scripts/reset-password.js](packages/sync-server/src/scripts/reset-password.js)
- [packages/sync-server/src/services/user-service.ts](packages/sync-server/src/services/user-service.ts)
- [packages/sync-server/src/util/hash.ts](packages/sync-server/src/util/hash.ts)
- [packages/sync-server/src/util/middlewares.ts](packages/sync-server/src/util/middlewares.ts)
- [packages/sync-server/src/util/paths.ts](packages/sync-server/src/util/paths.ts)
- [packages/sync-server/src/util/payee-name.ts](packages/sync-server/src/util/payee-name.ts)
- [packages/sync-server/src/util/prompt.ts](packages/sync-server/src/util/prompt.ts)
- [packages/sync-server/src/util/types.ts](packages/sync-server/src/util/types.ts)

</details>



The Actual Sync Server is a Node.js application responsible for facilitating the synchronization of budget data between multiple clients, managing user authentication, and hosting bank aggregation services. It is designed to be self-hosted, typically via Docker, and provides the backend infrastructure that enables Actual's "local-first" synchronization model.

## System Overview

The server is built using the Express framework [packages/sync-server/src/app.ts:23-23]() and interacts with a central SQLite database (`account.sqlite`) to manage users, sessions, and file metadata. It does not store the full budget contents in a relational format; instead, it stores binary sync messages and encrypted file blobs.

### Code Entity Map

The following diagram maps the high-level server responsibilities to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "RequestEntry[app.ts]"
        ["/sync"]
        ["/account"]
        ["/admin"]
    end

    subgraph "CoreLogic"
        ["/sync"] --> [app-sync.ts]
        ["/account"] --> [app-account.js]
        ["/admin"] --> [app-admin.js]
    end

    subgraph "DataLayer"
        [app-sync.ts] --> [FilesService]
        [app-account.js] --> [account-db.js]
        [app-admin.js] --> [UserService]
        [account-db.js] --> [account.sqlite]
    end

    subgraph "ExternalIntegrations"
        [app.ts] --> [app-gocardless]
        [app.ts] --> [app-simplefin]
        [app.ts] --> [app-pluggyai]
    end

    style [account.sqlite] stroke-dasharray: 5 5
```

**Sources:** [packages/sync-server/src/app.ts:59-73](), [packages/sync-server/src/account-db.js:17-24](), [packages/sync-server/src/app-sync.ts:164-164]()

## Server Configuration

The sync server uses the `convict` library to manage configuration through environment variables and configuration files [packages/sync-server/src/load-config.js:6-6](). This allows for flexible deployment across various environments (Docker, Fly.io, local).

Key configuration categories include:
*   **Server Settings:** Port, hostname, and data directory paths [packages/sync-server/src/load-config.js:85-114]().
*   **Authentication:** Selection of login methods (`password`, `header`, or `openid`) [packages/sync-server/src/load-config.js:121-132]().
*   **Upload Limits:** File size constraints for sync messages and full budget uploads [packages/sync-server/src/load-config.js:170-193]().
*   **Security:** HTTPS certificate paths and trusted proxy configurations [packages/sync-server/src/load-config.js:133-168]().

The configuration schema is defined and loaded in `load-config.js` [packages/sync-server/src/load-config.js:62-263]().

For detailed configuration options and setup instructions, see [Server Configuration & Authentication](#10.1).

**Sources:** [packages/sync-server/src/load-config.js:62-263](), [packages/sync-server/src/app.ts:31-57]()

## Authentication & User Management

Actual supports several authentication strategies to accommodate different hosting scenarios. User data and session tokens are persisted in the `account.sqlite` database.

| Method | Description | Target Use Case |
| :--- | :--- | :--- |
| **Password** | Standard Argon2 or BCrypt hashed password stored in the local DB [packages/sync-server/src/accounts/password.js:25-41](). | Single-user self-hosting. |
| **OpenID Connect** | Integration with external providers (Google, Authelia, etc.) [packages/sync-server/src/load-config.js:195-256](). | Multi-user setups and SSO. |
| **Header** | Trusts authentication headers provided by a reverse proxy [packages/sync-server/src/app-account.js:79-95](). | Advanced homelab setups with Authelia/Authentik. |

The server implements a role-based access control system with `ADMIN` and `BASIC` roles [packages/sync-server/src/services/user-service.ts:34-37](). Admins have the authority to manage other users, change server preferences, and reset files [packages/sync-server/src/app-admin.js:47-55](), [packages/sync-server/src/app-account.js:135-142]().

For details on setting up these methods, see [Server Configuration & Authentication](#10.1).

**Sources:** [packages/sync-server/src/account-db.js:61-84](), [packages/sync-server/src/app-account.js:74-129](), [packages/sync-server/src/services/user-service.ts:34-37](), [packages/sync-server/src/accounts/password.js:9-15]()

## Synchronization Architecture

The server acts as a consistency point for the CRDT (Conflict-free Replicated Data Type) messages generated by clients.

1.  **Sync Endpoint:** Clients POST binary messages to `/sync` [packages/sync-server/src/app-sync.ts:138-138]().
2.  **Message Merging:** The server uses `simpleSync.sync` to merge incoming messages and return new messages the client hasn't seen yet [packages/sync-server/src/app-sync.ts:191-191]().
3.  **Merkle Trie:** The server maintains a Merkle trie to efficiently determine differences between client and server states [packages/sync-server/src/app-sync.ts:193-196]().
4.  **File Ownership:** Access is strictly enforced; users can only sync files they own or have been explicitly granted access to [packages/sync-server/src/app-sync.ts:119-136]().

```mermaid
sequenceDiagram
    participant Client
    participant SyncApp as app-sync.ts
    participant SimpleSync as sync-simple.ts
    participant DB as account-db.js

    Client->>SyncApp: POST /sync (Binary Protobuf)
    SyncApp->>SyncApp: validateSessionMiddleware
    SyncApp->>DB: getAccountDb()
    SyncApp->>SyncApp: requireFileAccess(currentFile, userId)
    SyncApp->>SimpleSync: sync(messages, since, groupId)
    SimpleSync-->>SyncApp: { trie, newMessages }
    SyncApp-->>Client: 200 OK (SyncResponse Protobuf)
```

**Sources:** [packages/sync-server/src/app-sync.ts:138-201](), [packages/sync-server/src/app-sync.ts:128-136](), [packages/sync-server/src/account-db.js:221-230]()

## Bank Aggregation Integrations

The sync server hosts the backend components required for bank aggregation services. These services often require server-side secrets (API keys) and callback URLs that the client-side application cannot handle securely on its own.

The server provides specialized endpoints for:
*   **GoCardless:** European bank syncing [packages/sync-server/src/app.ts:61-61]().
*   **SimpleFin:** North American bank syncing [packages/sync-server/src/app.ts:62-62]().
*   **Pluggy / Akahu / Enable Banking:** Regional providers for Brazil, New Zealand, and others [packages/sync-server/src/app.ts:63-65]().
*   **CORS Proxy:** A utility to bypass browser CORS restrictions for manual file imports, enabled via config [packages/sync-server/src/app.ts:68-70]().

For details on configuring these services and managing their secrets, see [Bank Aggregation Services](#10.2).

**Sources:** [packages/sync-server/src/app.ts:61-66](), [packages/sync-server/src/app.ts:68-70]()

---


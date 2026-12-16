<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 8 Server (happy-server) · fetched 2026-11-19 -->

# Server (happy-server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/portable-binary.md](docs/plans/portable-binary.md)
- [packages/happy-server/.gitignore](packages/happy-server/.gitignore)
- [packages/happy-server/CLAUDE.md](packages/happy-server/CLAUDE.md)
- [packages/happy-server/README.md](packages/happy-server/README.md)
- [packages/happy-server/package.json](packages/happy-server/package.json)
- [packages/happy-server/sources/app/api/api.ts](packages/happy-server/sources/app/api/api.ts)
- [packages/happy-server/sources/app/api/socket.ts](packages/happy-server/sources/app/api/socket.ts)
- [packages/happy-server/sources/app/api/socket/artifactUpdateHandler.ts](packages/happy-server/sources/app/api/socket/artifactUpdateHandler.ts)
- [packages/happy-server/sources/app/api/socket/machineUpdateHandler.ts](packages/happy-server/sources/app/api/socket/machineUpdateHandler.ts)
- [packages/happy-server/sources/app/api/socket/rpcHandler.ts](packages/happy-server/sources/app/api/socket/rpcHandler.ts)
- [packages/happy-server/sources/app/api/socket/sessionUpdateHandler.ts](packages/happy-server/sources/app/api/socket/sessionUpdateHandler.ts)
- [packages/happy-server/sources/app/api/utils/enableMonitoring.ts](packages/happy-server/sources/app/api/utils/enableMonitoring.ts)
- [packages/happy-server/sources/app/events/eventRouter.ts](packages/happy-server/sources/app/events/eventRouter.ts)
- [packages/happy-server/sources/app/monitoring/metrics2.ts](packages/happy-server/sources/app/monitoring/metrics2.ts)
- [packages/happy-server/sources/main.ts](packages/happy-server/sources/main.ts)
- [packages/happy-server/sources/standalone.ts](packages/happy-server/sources/standalone.ts)
- [packages/happy-server/sources/storage/db.ts](packages/happy-server/sources/storage/db.ts)
- [packages/happy-server/sources/storage/files.ts](packages/happy-server/sources/storage/files.ts)
- [packages/happy-server/sources/storage/pgliteLoader.ts](packages/happy-server/sources/storage/pgliteLoader.ts)

</details>



The `happy-server` package is the backend service providing encrypted session storage, real-time message synchronization, and infrastructure for Happy clients. It is built on **Fastify** [packages/happy-server/package.json:53]() and **Socket.IO** [packages/happy-server/package.json:68](), utilizing a zero-knowledge architecture where all sensitive data is encrypted client-side.

For implementation details on specific deployment scenarios, see:
- [Deployment Architecture](#8.1) — Overview of standalone vs distributed models.
- [Standalone Server](#8.2) — Embedded PGlite and local storage.
- [Distributed Deployment](#8.3) — External PostgreSQL and horizontal scaling.
- [Web Application Deployment](#8.4) — Expo web export and Nginx.

---

## Core Architecture

The server acts as a relay and persistent store for encrypted blobs. It does not possess the keys to decrypt session content, ensuring user privacy.

### System Connectivity
The following diagram maps high-level system components to their specific code entities within the `happy-server` package.

```mermaid
graph TB
    subgraph "API Layer"
        Fastify["Fastify Instance<br/>sources/app/api/api.ts"]
        SocketServer["Socket.IO Server<br/>sources/app/api/socket.ts"]
    end
    
    subgraph "Event Routing"
        EventRouter["EventRouter Class<br/>sources/app/events/eventRouter.ts"]
        RPC["rpcHandler<br/>sources/app/api/socket/rpcHandler.ts"]
    end
    
    subgraph "Storage Layer"
        Prisma["PrismaClient<br/>sources/storage/db.ts"]
        FileStore["File Storage<br/>sources/storage/files.ts"]
    end

    SocketServer --> EventRouter
    SocketServer --> RPC
    EventRouter --> Prisma
    Fastify --> Prisma
    Fastify --> FileStore
```
**Sources:** [packages/happy-server/sources/app/api/socket.ts:18-19](), [packages/happy-server/sources/app/events/eventRouter.ts:207-214](), [packages/happy-server/sources/storage/db.ts:39-57](), [packages/happy-server/sources/storage/files.ts:5-14]()

---

## Real-time Communication

The server uses Socket.IO for real-time updates. It supports three connection scopes: `user-scoped`, `session-scoped`, and `machine-scoped` [packages/happy-server/sources/app/events/eventRouter.ts:10-30]().

### Event Flow & RPC
The server facilitates Remote Procedure Calls (RPC) between clients (e.g., a mobile app calling a command on a remote CLI daemon).

```mermaid
sequenceDiagram
    participant Client as "User Client (App)"
    participant Server as "happy-server (Socket.IO)"
    participant Daemon as "Machine Daemon (CLI)"

    Daemon->>Server: emit('rpc-register', {method: 'bash'})
    Note over Server: Joins room 'rpc:userId:bash'
    
    Client->>Server: emit('rpc-call', {method: 'bash', params})
    Server->>Server: fetchSockets('rpc:userId:bash')
    Server->>Daemon: emit('rpc-call', request)
    Daemon-->>Server: callback(response)
    Server-->>Client: callback(response)
```
**Sources:** [packages/happy-server/sources/app/api/socket/rpcHandler.ts:130-138](), [packages/happy-server/sources/app/api/socket/rpcHandler.ts:160-200]()

---

## Storage & Database

Happy supports two database providers configured via the `DB_PROVIDER` environment variable [packages/happy-server/sources/storage/db.ts:40]().

### Database Providers
| Provider | Implementation | Use Case |
|----------|----------------|----------|
| `pglite` | [PGlite](https://pglite.dev/) (WASM) | Standalone/Portable deployments with zero external dependencies. |
| `postgres` | Standard PostgreSQL | Distributed/Production deployments requiring high availability. |

The `standalone.ts` entry point includes a custom migration engine that applies Prisma SQL migrations to the PGlite instance manually [packages/happy-server/sources/standalone.ts:27-108]().

### File Storage
Files (artifacts, photos) are stored either in a local directory (`DATA_DIR/files`) or an S3-compatible bucket [packages/happy-server/sources/storage/files.ts:5-7]().
- **Local:** Default when `S3_HOST` is not provided.
- **S3:** Enabled via `S3_HOST`, `S3_ACCESS_KEY`, and `S3_SECRET_KEY` [packages/happy-server/sources/storage/files.ts:15-30]().

**Sources:** [packages/happy-server/sources/storage/db.ts:39-54](), [packages/happy-server/sources/storage/files.ts:34-48]()

---

## Monitoring & Metrics

The server exports Prometheus metrics via `prom-client` [packages/happy-server/package.json:64]().

- **HTTP Metrics:** Tracks request counts and duration [packages/happy-server/sources/app/api/utils/enableMonitoring.ts:12-25]().
- **WebSocket Metrics:** Tracks active connections and event frequency [packages/happy-server/sources/app/monitoring/metrics2.ts:42-80]().
- **Database Metrics:** Periodically counts records in key tables (`accounts`, `sessions`, `messages`, `machines`) [packages/happy-server/sources/app/monitoring/metrics2.ts:106-120]().
- **Redis Metrics:** In distributed mode, tracks lag in the Socket.IO Redis streams adapter [packages/happy-server/sources/app/api/socket.ts:64-72]().

**Sources:** [packages/happy-server/sources/app/monitoring/metrics2.ts:1-139](), [packages/happy-server/sources/app/api/utils/enableMonitoring.ts:6-46]()

---

## Deployment & Scripts

The `package.json` defines several entry points for different environments:

- `npm run dev`: Starts the server with `tsx` and local environment files [packages/happy-server/package.json:15]().
- `npm run standalone`: Runs the server using the PGlite provider [packages/happy-server/package.json:13]().
- `npm run build:standalone`: Compiles a portable binary using Bun, bundling WASM assets and migrations [packages/happy-server/package.json:11]().

For detailed deployment guides, see [Standalone Server](#8.2) and [Distributed Deployment](#8.3).

---


<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Trader/opentrader · page 5 API and Server · fetched 2026-11-12 -->

# API and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-templates/src/server/custom-strategies.ts](packages/bot-templates/src/server/custom-strategies.ts)
- [packages/daemon/src/index.ts](packages/daemon/src/index.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/trpc.ts](packages/daemon/src/trpc.ts)
- [packages/trpc/src/index.ts](packages/trpc/src/index.ts)
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts](packages/trpc/src/routers/private/bot/create-bot/handler.ts)
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts](packages/trpc/src/routers/private/bot/start-bot/handler.ts)
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts](packages/trpc/src/routers/private/bot/stop-bot/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts)

</details>



This document outlines the API server architecture and components in the OpenTrader platform. It covers the server implementation, API endpoints, authentication mechanism, and how the API integrates with other components of the system. For information about the Trading Engine that the API interacts with, see [Trading Engine](#2).

## 1. Server Architecture Overview

The API and server components form the interface layer between users and the OpenTrader trading platform. The server architecture is based on Fastify with tRPC integration for type-safe API endpoints.

```mermaid
graph TD
    Client["Client Applications"] -->|"HTTP/WebSocket"| FastifyServer["Fastify Server"]
    CLI["Command Line Interface"] -->|"Commands"| Daemon["Daemon"]
    
    Daemon -->|"Manages"| FastifyServer
    Daemon -->|"Bootstraps"| Platform["Trading Platform"]
    
    FastifyServer -->|"Hosts"| TRPC["tRPC Router"]
    FastifyServer -->|"Serves"| Frontend["Frontend Static Files"]
    
    TRPC -->|"Routes Requests"| APIEndpoints["API Endpoints"]
    
    APIEndpoints -->|"Interacts with"| Platform
    APIEndpoints -->|"Emits Events via"| EventBus["Event Bus"]
    
    Platform -->|"Listens to Events via"| EventBus
    
    subgraph "Authentication"
        Context["Request Context"]
        AdminPassword["Admin Password"]
        Context -->|"Validates against"| AdminPassword
    end
    
    TRPC -->|"Verifies"| Context
```

The server architecture consists of two primary components:

1. **Daemon** - Orchestrates the server lifecycle and bootstraps the trading platform
2. **Fastify Server** - Handles HTTP/WebSocket requests and hosts the tRPC API

Sources: 
- [packages/daemon/src/index.ts:27-78]()
- [packages/daemon/src/server.ts:14-59]()

## 2. Daemon Implementation

The Daemon class is responsible for creating and managing the server instance and the trading platform.

```typescript
class Daemon {
  constructor(private platform: Platform, private server: ReturnType<typeof createServer>)
  
  static async create(params: DaemonParams): Promise<Daemon>
  async restart()
  async shutdown()
}
```

The Daemon provides methods for:
- **Creating** a new daemon instance with a bootstrapped platform and server
- **Restarting** the trading platform
- **Shutting down** both the server and platform gracefully

Sources:
- [packages/daemon/src/index.ts:27-78]()

## 3. Fastify Server Configuration

The server is implemented using Fastify with the following key features:

1. **tRPC integration** for type-safe API endpoints
2. **Static file serving** for the frontend UI
3. **CORS support** for cross-origin requests

```mermaid
classDiagram
    class CreateServerOptions {
        +string frontendDistPath
        +number port
        +string host
    }
    
    class ServerInstance {
        +Fastify app
        +Server server
        +Function listen()
        +Function close()
    }
    
    CreateServerOptions --> ServerInstance : creates
```

The `createServer` function configures the Fastify server with all necessary plugins:

```typescript
export const createServer = (params: CreateServerOptions) => {
  const fastify = Fastify({ ... });
  
  // Register CORS middleware
  fastify.register(fastifyCors, { origin: true });
  
  // Serve static frontend files
  fastify.register(fastifyStatic, { ... });
  
  // Register tRPC plugin
  fastify.register(fastifyTRPCPlugin, { ... });
  
  return { app, server, listen, close };
}
```

Sources:
- [packages/daemon/src/server.ts:14-59]()

## 4. Authentication Mechanism

The server uses a simple authentication mechanism based on an admin password provided in the request headers:

```typescript
export const createContext = ({ req }: CreateFastifyContextOptions): Context => {
  const password = req.headers.authorization;

  if (password === process.env.ADMIN_PASSWORD) {
    return ctx; // authenticated context with admin user
  }

  return { user: null }; // unauthenticated context
};
```

Every API request is authenticated using this mechanism, providing a context that contains user information when authenticated.

Sources:
- [packages/daemon/src/trpc.ts:1-29]()

## 5. API Structure with tRPC

The API is built using tRPC, which provides end-to-end type safety between the server and client.

```mermaid
graph TD
    AppRouter["appRouter (Root Router)"] -->|"Includes"| PrivateRouter["Private Router"]
    AppRouter -->|"Includes"| PublicRouter["Public Router"]
    
    PrivateRouter -->|"Contains"| BotRouter["Bot Router"]
    PrivateRouter -->|"Contains"| ExchangeRouter["Exchange Router"]
    PrivateRouter -->|"Contains"| GridBotRouter["Grid Bot Router"]
    
    BotRouter -->|"Implements"| BotEndpoints["Bot Endpoints"]
    ExchangeRouter -->|"Implements"| ExchangeEndpoints["Exchange Endpoints"]
    GridBotRouter -->|"Implements"| GridBotEndpoints["Grid Bot Endpoints"]
    
    subgraph "Bot Endpoints"
        CreateBot["createBot"]
        StartBot["startBot"]
        StopBot["stopBot"]
    end
    
    subgraph "Exchange Endpoints"
        CreateAccount["createAccount"]
        UpdateAccount["updateAccount"]
        DeleteAccount["deleteAccount"]
    end
```

The API structure follows a modular organization:
- **Private routers** - Require authentication
- **Public routers** - Available without authentication

Sources:
- [packages/trpc/src/index.ts:1-21]()
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts:1-74]()
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts:1-26]()
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts:1-26]()
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts:1-40]()
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts:1-39]()
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts:1-24]()

## 6. Core API Endpoints

The API provides several key endpoints for interacting with the trading platform:

### 6.1 Bot Management Endpoints

| Endpoint | Description | Key Operations |
|----------|-------------|----------------|
| `createBot` | Creates a new trading bot | - Validate exchange account<br>- Find and validate strategy<br>- Save bot configuration<br>- Emit `onBotCreated` event |
| `startBot` | Starts a trading bot | - Check bot is not already running<br>- Check bot is not processing<br>- Emit `startBot` event |
| `stopBot` | Stops a trading bot | - Check bot is not already stopped<br>- Check bot is not processing<br>- Emit `stopBot` event |

Sources:
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts:1-74]()
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts:1-26]()
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts:1-26]()

### 6.2 Exchange Account Endpoints

| Endpoint | Description | Key Operations |
|----------|-------------|----------------|
| `createExchangeAccount` | Creates a new exchange account | - Save account credentials<br>- Validate credentials<br>- Emit `onExchangeAccountCreated` event |
| `updateExchangeAccount` | Updates an existing exchange account | - Update account details<br>- Emit `onExchangeAccountUpdated` event<br>- Validate credentials<br>- Update expiration status |
| `deleteExchangeAccount` | Deletes an exchange account | - Delete account<br>- Emit `onExchangeAccountDeleted` event |

Sources:
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts:1-40]()
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts:1-39]()
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts:1-24]()

## 7. Event-Driven Architecture

The API layer integrates with the event bus to maintain loose coupling with the trading platform:

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Server as "API Server"
    participant Handler as "Endpoint Handler"
    participant EventBus as "Event Bus"
    participant Platform as "Trading Platform"
    
    Client->>Server: HTTP Request
    Server->>Handler: Process Request
    Handler->>EventBus: Emit Domain Event
    EventBus->>Platform: Notify of Event
    Platform->>EventBus: Emit Status Update
    Handler->>Server: Return Response
    Server->>Client: HTTP Response
```

Instead of direct method calls, the API emits events that the trading platform listens to:
- `onBotCreated` - When a new bot is created
- `startBot` - When a bot should be started
- `stopBot` - When a bot should be stopped
- `onExchangeAccountCreated` - When an exchange account is created
- `onExchangeAccountUpdated` - When an exchange account is updated
- `onExchangeAccountDeleted` - When an exchange account is deleted

This event-driven approach allows for better separation of concerns and loose coupling between the API layer and the trading engine.

Sources:
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts:71]()
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts:20]()
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts:20]()
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts:36]()
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts:25]()
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts:20]()

## 8. Custom Strategy Loading

The API server supports loading custom trading strategies from the filesystem, allowing users to extend the platform with their own strategies:

```typescript
export async function loadCustomStrategies(path: string) {
  // Read all strategy files from the specified directory
  // Load each strategy and register it in the customStrategies object
}
```

Custom strategies must:
- Be ES modules with `.mjs` extension
- Export a `BotTemplate` instance as the default export
- Include proper validation schema

Sources:
- [packages/bot-templates/src/server/custom-strategies.ts:18-56]()

## 9. Integration with Front-end

The server not only provides API endpoints but also serves the static files for the front-end application:

```typescript
fastify.register(fastifyStatic, {
  root: staticDir,
  prefix: "/",
});
```

This allows the entire application (both API and UI) to be served from a single server instance.

Sources:
- [packages/daemon/src/server.ts:36-39]()

---


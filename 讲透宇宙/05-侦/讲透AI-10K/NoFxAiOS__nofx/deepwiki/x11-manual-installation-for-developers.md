<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Manual Installation for Developers · fetched 2026-11-19 -->

# Manual Installation for Developers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [trader/hyperliquid/builder_fee_test.go](trader/hyperliquid/builder_fee_test.go)
- [trader/hyperliquid/client_init.go](trader/hyperliquid/client_init.go)
- [trader/hyperliquid/client_init_test.go](trader/hyperliquid/client_init_test.go)
- [trader/hyperliquid/trader.go](trader/hyperliquid/trader.go)
- [trader/hyperliquid/trader_sync.go](trader/hyperliquid/trader_sync.go)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/test/setup.ts](web/src/test/setup.ts)
- [web/vitest.config.ts](web/vitest.config.ts)

</details>



This guide covers installing NOFX from source code for development purposes. This method provides full control over the build process and is suitable for developers who need to modify the codebase or debug the system. For production deployments, see [One-Click Local Installation](2.1.1) or [Docker Compose Deployment](2.1.2). For post-installation configuration, see [Configuration Guide](2.2).

---

## Prerequisites

NOFX requires specific language runtimes and build tools to run from source:

| Component | Version | Purpose | Code Entity / Reference |
|-----------|----------------|---------|-------------------------|
| **Go** | 1.25.11+ | Backend API server and trading engine | `[go.mod:3]()` |
| **Node.js** | 20+ | Frontend build tooling and development server | `[.github/workflows/test.yml:46]()` |
| **npm** | Latest | Frontend package management and script execution | `[web/package.json:5-15]()` |

Sources: `[go.mod:1-3]()`, `[.github/workflows/test.yml:43-48]()`, `[web/package.json:1-15]()`

---

## Installation Steps

The following diagram maps the developer setup workflow to the underlying code and build actions:

**Developer Setup Workflow**
```mermaid
flowchart TD
    Start["Start Installation"] --> Clone["Clone Repository<br/>git clone github.com/NoFxAiOS/nofx"]
    Clone --> BackendDeps["Backend Dependencies<br/>make deps"]
    
    BackendDeps --> FrontendDeps["Frontend Dependencies<br/>make deps-frontend"]
    FrontendDeps --> EnvSetup["Environment Setup<br/>Create .env file"]
    EnvSetup --> BuildBackend["Build Backend<br/>make build"]
    BuildBackend --> StartBackend["Start Backend<br/>make run -> main.go"]
    StartBackend --> StartFrontend["Start Frontend<br/>make run-frontend -> vite"]
    StartFrontend --> Verify["Verify Installation<br/>http://localhost:5173"]
    Verify --> End["Installation Complete"]
```

Sources: `[Makefile:137-153]()`, `[main.go:23-45]`, `[web/package.json:6]()`

### Step 1: Clone Repository

```bash
git clone https://github.com/NoFxAiOS/nofx.git
cd nofx
```

### Step 2: Install Backend Dependencies

The project uses a `Makefile` to simplify dependency management and build tasks.

```bash
make deps
```

This executes `go mod download`. Key backend dependencies defined in `[go.mod:5-31]()` include:
- `github.com/gin-gonic/gin` - HTTP Web Framework `[go.mod:13]()`
- `gorm.io/gorm` - Database ORM for SQLite/Postgres `[go.mod:28]()`
- `github.com/adshao/go-binance/v2` - Binance API integration `[go.mod:6]()`
- `github.com/sonirico/go-hyperliquid` - Hyperliquid DEX integration `[go.mod:21]()`

Sources: `[Makefile:137-140]()`, `[go.mod:5-31]()`

### Step 3: Install Frontend Dependencies

```bash
make deps-frontend
```

This enters the `web/` directory and runs `npm install`. The frontend stack includes React 18.3.1, TypeScript 5.8.3, Vite 6.0.7, and Zustand 5.0.2 for state management.

Sources: `[web/package.json:16-63]()`, `[Makefile:150-153]()`

### Step 4: Configure Environment

NOFX requires a `.env` file in the root directory. At a minimum, a secure `JWT_SECRET` must be provided, or the system will refuse to start `[config/config.go:90-101]()`.

```bash
# Generate a secure JWT secret
openssl rand -base64 48
```

Create `.env`:
```env
JWT_SECRET=your_generated_secret_here
API_SERVER_PORT=8080
DB_TYPE=sqlite
DB_PATH=data/data.db
```

Sources: `[config/config.go:90-101]()`, `[main.go:33]()`

---

## System Initialization Sequence

The backend initialization logic executed when running `main.go` incorporates robust safety wrappers (such as converting Hyperliquid SDK initialization panics into standard errors via `initExchangeClient`) `[trader/hyperliquid/client_init.go:15-22]()`:

**Backend Initialization Sequence**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Main as "main.go"
    participant Cfg as "config.MustInit()"
    participant Crypto as "crypto.NewCryptoService()"
    participant Store as "store.NewWithConfig()"
    participant Mgr as "manager.NewTraderManager()"
    participant HL as "initExchangeClient()"
    participant API as "api.NewServer()"
    
    Dev->>Main: go run main.go
    Main->>Cfg: MustInit()
    Note over Cfg: Validate JWT_SECRET length >= 32
    Cfg-->>Main: Config Loaded
    
    Main->>Crypto: NewCryptoService()
    Note over Crypto: Initialize AES for DB fields
    
    Main->>Store: NewWithConfig()
    Note over Store: Open SQLite/Postgres & Migrate
    
    Main->>Mgr: NewTraderManager()
    Main->>Mgr: LoadTradersFromStore(st)
    Note over Mgr: Restore active AutoTrader instances
    
    Main->>HL: hyperliquid.NewExchange()
    Note over HL: initExchangeClient() catches SDK panics
    
    Main->>API: NewServer()
    API->>API: Start()
    Note over API: Listen on APIServerPort
```

Sources: `[main.go:44-145]()`, `[config/config.go:60-64]()`, `[trader/hyperliquid/client_init.go:15-22]()`, `[manager/manager.go:107-112]()`

### Critical Initialization Rules

1. **JWT Security**: The system enforces a minimum `JWT_SECRET` length of 32 bytes `[config/config.go:19]()`. It will panic if the secret matches the insecure default `default-jwt-secret-change-in-production` `[config/config.go:15-98]()`.
2. **Encryption First**: The `CryptoService` is initialized before the database to ensure that `EncryptedString` types can be decrypted immediately upon being read from the store `[main.go:48-54]()`.
3. **Trader Recovery**: Upon startup, the `TraderManager` automatically loads all traders from the database and resumes those marked with `IsRunning: true` `[main.go:109-112]()`.
4. **Exchange Client Safety**: Hyperliquid initialization wraps `hyperliquid.NewExchange` inside `initExchangeClient()` to recover from SDK meta-fetch panics and return clean HTTP/startup errors `[trader/hyperliquid/client_init.go:15-22]()`.

Sources: `[config/config.go:15-101]()`, `[main.go:48-112]`, `[trader/hyperliquid/client_init.go:15-22]()`

---

## Starting Services

### Backend Process
```bash
make run
```
This executes `go run main.go`. By default, the API server listens on port `8080`.

### Frontend Process
```bash
make run-frontend
```
This executes `npm run dev` in the `web/` directory `[Makefile:80]()`, triggering `vite` `[web/package.json:6]()`. The default Vite development port is `5173`.

---

## Testing & Quality Assurance

Developers are encouraged to use the provided testing infrastructure.

### Execution Table
| Command | Action | Implementation Code Entity |
|---------|--------|----------------------------|
| `make test` | Full Suite | Runs Go tests and Vitest `[Makefile:27-33]()` |
| `make test-backend` | Backend | `go test -v ./...` `[Makefile:38]()` |
| `make test-frontend` | Frontend | `cd web && npm run test` `[Makefile:43]()` |
| `make test-coverage` | Coverage | `go tool cover -html=coverage.out` `[Makefile:49]()` |

### Frontend Test Configuration
The frontend uses `vitest` with a `jsdom` environment `[web/vitest.config.ts:8]()`. A global setup file mocks `localStorage` to ensure a clean state between test runs `[web/src/test/setup.ts:5-32]()`.

Sources: `[Makefile:27-51]()`, `[web/vitest.config.ts:1-12]`, `[web/src/test/setup.ts:1-32]()`

---

## Code Entity Mapping

This diagram bridges build system commands and configuration parameters to specific Go and TypeScript code entities:

**Build System to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Makefile Commands"
        M_RUN["make run"]
        M_BUILD["make build"]
        M_TEST["make test"]
    end

    subgraph "Backend Entities (Go)"
        MAIN["main.go"]
        STORE["store.NewWithConfig()"]
        MGR["manager.TraderManager"]
        INIT["initExchangeClient()"]
        API["api.Server"]
    end

    subgraph "Frontend Entities (Vite/React)"
        VITE["vite.config.ts"]
        PKG["web/package.json"]
        VITEST["web/vitest.config.ts"]
        SETUP["web/src/test/setup.ts"]
    end

    M_RUN -- "executes" --> MAIN
    M_BUILD -- "compiles" --> MAIN
    M_TEST -- "invokes" --> VITEST
    MAIN -- "initializes" --> STORE
    MAIN -- "initializes" --> MGR
    MAIN -- "wraps client" --> INIT
    MAIN -- "starts" --> API
    PKG -- "defines scripts for" --> VITE
    VITEST -- "uses setup" --> SETUP
```

Sources: `[Makefile:57-80]()`, `[main.go:107-139]()`, `[trader/hyperliquid/client_init.go:15-22]()`, `[web/package.json:5-15]()`, `[web/vitest.config.ts:1-12]()`

---

## Troubleshooting

### JWT_SECRET Errors
If the backend panics with `JWT_SECRET is required`, ensure you have set the variable in your `.env` file and that it is at least 32 characters long `[config/config.go:94-101]()`.

### Database Path
On startup, if using SQLite, NOFX will attempt to create the directory for the database file if it doesn't exist (defaulting to `data/`) `[main.go:63-69]()`. Ensure the process has write permissions to the project root.

### Frontend API Connection
The frontend expects the backend to be available at the port defined in the environment. If you change `API_SERVER_PORT` in `.env` `[config/config.go:103]()`, ensure your frontend API calls are updated (typically via Vite proxy or environment variables).

Sources: `[config/config.go:90-107]()`, `[main.go:62-69]()`

---


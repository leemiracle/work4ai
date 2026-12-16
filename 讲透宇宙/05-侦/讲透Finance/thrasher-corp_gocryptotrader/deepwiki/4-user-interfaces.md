<!-- source: DeepWiki mcp.deepwiki.com · repo thrasher-corp/gocryptotrader · page 4 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/gctcli/commands.go](cmd/gctcli/commands.go)
- [cmd/gctcli/main.go](cmd/gctcli/main.go)
- [engine/rpcserver.go](engine/rpcserver.go)
- [engine/rpcserver_test.go](engine/rpcserver_test.go)
- [gctrpc/rpc.pb.go](gctrpc/rpc.pb.go)
- [gctrpc/rpc.pb.gw.go](gctrpc/rpc.pb.gw.go)
- [gctrpc/rpc.proto](gctrpc/rpc.proto)
- [gctrpc/rpc.swagger.json](gctrpc/rpc.swagger.json)
- [gctrpc/rpc_grpc.pb.go](gctrpc/rpc_grpc.pb.go)
- [web/README.md](web/README.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/app/app-routing.module.ts](web/src/app/app-routing.module.ts)
- [web/src/app/app.component.html](web/src/app/app.component.html)
- [web/src/app/app.component.scss](web/src/app/app.component.scss)
- [web/src/app/app.module.ts](web/src/app/app.module.ts)
- [web/src/app/pages/dashboard/dashboard.component.html](web/src/app/pages/dashboard/dashboard.component.html)
- [web/src/app/pages/dashboard/dashboard.component.scss](web/src/app/pages/dashboard/dashboard.component.scss)
- [web/src/app/pages/home/home.component.html](web/src/app/pages/home/home.component.html)
- [web/src/app/pages/settings/settings.component.html](web/src/app/pages/settings/settings.component.html)
- [web/src/app/pages/settings/settings.component.scss](web/src/app/pages/settings/settings.component.scss)
- [web/src/app/pages/wallet/wallet.component.html](web/src/app/pages/wallet/wallet.component.html)
- [web/src/app/shared/navbar/navbar.component.html](web/src/app/shared/navbar/navbar.component.html)
- [web/src/styles.scss](web/src/styles.scss)

</details>



This page provides a comprehensive overview of the user interfaces available in GoCryptoTrader. The platform offers multiple ways to interact with the trading engine, including a web-based graphical interface, a command-line tool, and programmatic access via gRPC and REST APIs. For information about the core engine these interfaces connect to, see [Core Components](#2).

## Overview of User Interface Options

GoCryptoTrader provides multiple interface options to accommodate different user preferences and use cases:

```mermaid
graph TD
    User[("User")]
    WebUI["Web UI (Angular/Electron)"]
    CLI["Command Line Interface (gctcli)"]
    gRPC["gRPC Server"]
    REST["REST API Proxy"]
    Core["Core Engine"]
    
    User --> WebUI
    User --> CLI
    User --> REST
    WebUI --> gRPC
    CLI --> gRPC
    REST --> gRPC
    gRPC --> Core
```

Sources: [engine/rpcserver.go:130-169](), [cmd/gctcli/main.go:74-104](), [web/package.json:1-106]()

## Web UI

The Web UI is a graphical interface built with Angular and packaged with Electron, providing a desktop application experience. 

**Note:** As of the current version, the Angular-based web UI is being replaced by a React implementation. Future development efforts should be directed to the React version.

### Features and Navigation

The Web UI provides a comprehensive dashboard and navigation to all major features:

```mermaid
graph TD
    Home["Home Screen"]
    Dashboard["Dashboard"]
    Wallet["Wallets"]
    Trading["Trading"]
    History["History"]
    Settings["Settings"]
    
    Home --> Dashboard
    Home --> Wallet
    Home --> Trading
    Home --> History
    Home --> Settings
    
    Dashboard --> TradeHistory["Trade History"]
    Dashboard --> PriceHistory["Price History"]
    Dashboard --> MyOrders["My Orders"]
    Dashboard --> OrderBook["Order Book"]
    
    Trading --> BuySell["Buy/Sell Interface"]
    Trading --> ExchangeGrid["Exchange Grid"]
    Trading --> CurrencyList["Currency List"]
    
    Wallet --> PortfolioView["Portfolio View"]
    Wallet --> CoinTotals["Coin Totals"]
    
    Settings --> ExchangeSettings["Exchange Settings"]
    Settings --> CurrencySettings["Currency Settings"]
    Settings --> NotificationSettings["Notification Settings"]
```

Sources: [web/src/app/app.component.html:1-72](), [web/src/app/app-routing.module.ts:1-62](), [web/src/app/pages/dashboard/dashboard.component.html:1-37]()

### Architecture

The Web UI is architected as an Angular application with the following key components:

- **Main Layout**: Sidebar and navbar for navigation
- **Dashboard**: Overview of market data and trading activities
- **Trading**: Interface for executing trades
- **Wallet**: Portfolio management and balance tracking
- **Settings**: Configuration of exchanges, currencies, and notifications

The UI connects to the backend through gRPC, with communication handled by service classes that wrap the API calls.

Sources: [web/src/app/app.module.ts:1-147](), [web/src/app/pages/settings/settings.component.html:1-114]()

### Installation and Setup

To set up the Web UI:

1. Install dependencies:
   ```bash
   npm install
   ```

2. For development:
   ```bash
   npm run start:web
   ```

3. For production build:
   ```bash
   npm run build:prod
   ```

4. To create desktop applications:
   ```bash
   npm run electron:windows  # For Windows
   npm run electron:linux    # For Linux
   npm run electron:mac      # For macOS
   ```

Sources: [web/README.md:25-72](), [web/package.json:29-48]()

## Command Line Interface (gctcli)

The Command Line Interface provides a text-based way to interact with GoCryptoTrader through the terminal.

### Command Structure

```mermaid
graph TD
    CLI["gctcli"]
    Info["getinfo - Gets system info"]
    Subsystems["getsubsystems - Gets subsystem status"]
    EnableSub["enablesubsystem - Enables a subsystem"]
    DisableSub["disablesubsystem - Disables a subsystem"]
    RPC["getrpcendpoints - Gets RPC endpoints"]
    Comms["getcommsrelayers - Gets communication relayers"]
    Exchanges["getexchanges - Lists exchanges"]
    EnableEx["enableexchange - Enables an exchange"]
    DisableEx["disableexchange - Disables an exchange"]
    ExOTP["getexchangeotp - Gets exchange OTP code"]
    ExOTPs["getexchangeotps - Gets all exchange OTP codes"]
    ExInfo["getexchangeinfo - Gets exchange info"]
    
    CLI --> Info
    CLI --> Subsystems
    CLI --> EnableSub
    CLI --> DisableSub
    CLI --> RPC
    CLI --> Comms
    CLI --> Exchanges
    CLI --> EnableEx
    CLI --> DisableEx
    CLI --> ExOTP
    CLI --> ExOTPs
    CLI --> ExInfo
```

Sources: [cmd/gctcli/commands.go:26-465](), [cmd/gctcli/main.go:76-104]()

### Authentication and Connection

The CLI authenticates to the gRPC server using credentials provided via command line flags:

```bash
gctcli --rpchost=localhost:9052 --rpcuser=admin --rpcpassword=Password <command>
```

The default connection timeout is 30 seconds but can be modified using the `--timeout` flag.

Sources: [cmd/gctcli/main.go:24-34](), [cmd/gctcli/main.go:46-72]()

### Example Usage

```bash
# Get system information
gctcli getinfo

# List enabled exchanges
gctcli getexchanges --enabled=true

# Enable a specific exchange
gctcli enableexchange --exchange=binance

# Get ticker information for a currency pair
gctcli getticker --exchange=binance --pair=BTC-USDT --asset=spot
```

Sources: [cmd/gctcli/commands.go:32-48](), [cmd/gctcli/commands.go:224-260]()

## gRPC Server

The gRPC server is the core communication layer for remote interaction with GoCryptoTrader. It exposes the trading engine's functionality through a well-defined API.

### Server Initialization

The gRPC server is started by the `StartRPCServer` function in the engine package. It creates a gRPC server with TLS authentication and registers the service implementation.

```mermaid
sequenceDiagram
    participant Engine as "Engine"
    participant RPCServer as "RPCServer"
    participant gRPC as "gRPC Framework"
    
    Engine->>RPCServer: StartRPCServer(engine)
    RPCServer->>RPCServer: CheckCerts(targetDir)
    RPCServer->>RPCServer: net.Listen(tcp, listenAddress)
    RPCServer->>RPCServer: credentials.NewServerTLSFromFile(...)
    RPCServer->>gRPC: grpc.NewServer(opts...)
    RPCServer->>gRPC: RegisterGoCryptoTraderServiceServer(server, &s)
    RPCServer->>gRPC: server.Serve(lis)
    Note over RPCServer: If EnableGRPCProxy is true
    RPCServer->>RPCServer: StartRPCRESTProxy()
```

Sources: [engine/rpcserver.go:130-169](), [engine/rpcserver.go:173-215]()

### Authentication

The gRPC server uses Basic Authentication to secure its endpoints:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Server as "RPCServer"
    participant Auth as "authenticateClient"
    participant Core as "Engine"
    
    Client->>Server: Request with Authorization header
    Server->>Auth: Extract metadata from context
    Auth->>Auth: Extract "authorization" from metadata
    Auth->>Auth: Base64 decode credentials
    Auth->>Auth: Check username/password against config
    
    alt Authentication Successful
        Auth->>Server: Return context with metadata
        Server->>Core: Process request
        Core->>Server: Return response
        Server->>Client: Send response
    else Authentication Failed
        Auth->>Server: Return error
        Server->>Client: Authorization error
    end
```

Sources: [engine/rpcserver.go:90-127]()

### Key API Endpoints

The gRPC server exposes a wide range of functionality, including:

- System information and management
- Exchange management
- Market data retrieval
- Order management
- Portfolio management
- Currency and wallet operations

The API is defined in the Protocol Buffer file and generated code provides the client and server interfaces.

Sources: [gctrpc/rpc.proto:10-888](), [gctrpc/rpc.pb.go:25-1500]()

## REST API Proxy

The REST API Proxy wraps the gRPC server with an HTTP interface, making it accessible via standard REST calls.

### Initialization

The REST proxy is started by the `StartRPCRESTProxy` method of the `RPCServer` class. It creates a gRPC-Gateway server that translates HTTP requests to gRPC calls.

```mermaid
graph TD
    StartProxy["StartRPCRESTProxy"]
    LoadCerts["Load TLS certificates"]
    NewMux["Create new HTTP Mux"]
    RegisterHandler["Register gRPC Gateway Handler"]
    CreateServer["Create HTTP Server"]
    StartServer["Start HTTPS Server"]
    
    StartProxy --> LoadCerts
    LoadCerts --> NewMux
    NewMux --> RegisterHandler
    RegisterHandler --> CreateServer
    CreateServer --> StartServer
```

Sources: [engine/rpcserver.go:173-215]()

### Authentication

The REST proxy uses the same Basic Authentication mechanism as the gRPC server. The `authClient` method wraps the HTTP handler and checks for valid credentials.

Sources: [engine/rpcserver.go:217-228]()

### API Documentation

The REST API is documented in the Swagger specification file, which describes all the available endpoints and their parameters.

The API follows RESTful conventions with endpoints grouped by functionality:

- `/v1/getinfo` - System information
- `/v1/getexchanges` - Exchange listing
- `/v1/getticker` - Market data retrieval
- `/v1/getaccountinfo` - Account information
- And many more

Sources: [gctrpc/rpc.swagger.json:18-500]()

## Integration Between Interfaces

All user interfaces ultimately interact with the same core engine through the gRPC server. This ensures consistency in behavior regardless of which interface is used.

```mermaid
graph TD
    subgraph "User Interfaces"
        WebUI["Web UI\n(Angular/Electron)"]
        CLI["Command Line\nInterface (gctcli)"]
        REST["REST API\nProxy"]
        External["External\nApplications"]
    end
    
    subgraph "Communication Layer"
        gRPC["gRPC Server\n(RPCServer)"]
    end
    
    subgraph "Core System"
        Engine["Engine"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
    end
    
    WebUI --> gRPC
    CLI --> gRPC
    REST --> gRPC
    External --> REST
    External --> gRPC
    
    gRPC --> Engine
    Engine --> ExchangeMgr
    Engine --> OrderMgr
    Engine --> PortfolioMgr
```

Sources: [engine/rpcserver.go:84-261](), [cmd/gctcli/main.go:46-72](), [web/src/app/services/websocket/websocket.service.ts]()

## Security Considerations

All interfaces use TLS encryption for communication and Basic Authentication for access control. When deploying GoCryptoTrader, consider the following security practices:

1. Use strong, unique passwords for the gRPC server
2. Restrict network access to the gRPC and REST endpoints
3. Use properly secured TLS certificates
4. Regularly rotate credentials
5. Consider additional authentication mechanisms for production deployments

Sources: [engine/rpcserver.go:90-127](), [cmd/gctcli/main.go:47-48]()

## Conclusion

GoCryptoTrader provides multiple user interface options to suit different needs:

- **Web UI**: A graphical interface for users who prefer visual interaction
- **CLI**: A command-line tool for scripting and direct control
- **gRPC Server**: A programmatic interface for custom applications
- **REST API Proxy**: A web-friendly interface for HTTP clients

All interfaces provide access to the same core functionality, allowing users to choose the most appropriate interface for their specific use case.

Sources: [engine/rpcserver.go:130-169](), [cmd/gctcli/main.go:74-104](), [web/package.json:1-106]()

---


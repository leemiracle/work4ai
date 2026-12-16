<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 8 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/routes/backtest.js](web/routes/backtest.js)
- [web/server.js](web/server.js)
- [web/vue/package.json](web/vue/package.json)

</details>



This document provides an overview of Gekko's web-based user interface system, explaining its architecture, components, and how it interfaces with the rest of the trading bot. For details about the programmatic API for working with Gekko, see [API](#8.2).

## Architecture Overview

Gekko's user interface follows a client-server architecture with a Vue.js front-end communicating with a Node.js-based back-end. The UI is designed to provide an intuitive way to configure trading strategies, run backtests, manage live trading instances, and visualize performance.

```mermaid
graph TD
    subgraph "Client Side"
        VueUI["Vue.js UI"]
        VueRouter["Vue Router"]
        VuexStore["Vuex Store"]
        SuperAgent["SuperAgent HTTP Client"]
        WSClient["WebSocket Client"]
    end
    
    subgraph "Server Side"
        KoaServer["Koa Web Server"]
        APIRoutes["API Routes"]
        WSServer["WebSocket Server"]
        Cache["Cache"]
        ListManager["ListManager"]
        GekkoManager["GekkoManager"]
        APIKeyManager["APIKeyManager"]
    end
    
    VueUI --> VueRouter
    VueUI --> VuexStore
    VuexStore --> SuperAgent
    VuexStore --> WSClient
    
    SuperAgent --> KoaServer
    WSClient --> WSServer
    
    KoaServer --> APIRoutes
    APIRoutes --> ListManager
    APIRoutes --> GekkoManager
    APIRoutes --> APIKeyManager
    
    WSServer --> Cache
    Cache --> ListManager
    Cache --> GekkoManager
    Cache --> APIKeyManager
```

Sources: [web/server.js:1-139](), [web/vue/package.json:1-36]()

## Server-Side Components

The server-side of the UI consists of several key components that handle different aspects of the application:

### Web Server

The web server is built using Koa.js and serves both the static Vue.js application and API endpoints. It creates an HTTP server and a WebSocket server for real-time communication.

```mermaid
classDiagram
    class KoaApp {
        +use(middleware)
        +callback()
    }
    
    class HttpServer {
        +listen(port, host)
        +on(event, callback)
    }
    
    class WebSocketServer {
        +on(event, callback)
        +clients
        +broadcast(data)
    }
    
    class Router {
        +routes()
        +allowedMethods()
        +get(path, handler)
        +post(path, handler)
    }
    
    class Cache {
        +set(key, value)
        +get(key)
    }
    
    KoaApp --> Router : uses
    HttpServer --> KoaApp : serves
    HttpServer --> WebSocketServer : hosts
    WebSocketServer --> Cache : updates via
    Router --> Cache : accesses
```

Sources: [web/server.js:3-18](), [web/server.js:109-139]()

### WebSocket Communication

The WebSocket server provides real-time updates to the UI. It:
1. Maintains connections with clients
2. Periodically checks for stale connections (ping/pong mechanism)
3. Provides a broadcast function to send messages to all connected clients

```javascript
// Broadcast function for sending data to all connected clients
const broadcast = data => {
  if(_.isEmpty(data)) {
    return;
  }
  const payload = JSON.stringify(data);
  wss.clients.forEach(ws => {
    ws.send(payload, err => {
      if(err) {
        console.log(new Date, '[WS] unable to send data to client:', err);
      }
    });
  });
}
```

Sources: [web/server.js:23-64]()

### State Management

The server maintains state through several managers that are cached for access across the application:

1. **ListManager**: Manages lists like imports
2. **GekkoManager**: Manages running Gekko instances
3. **APIKeyManager**: Manages API keys for exchanges

These managers are initialized and stored in a cache for access by API routes and the WebSocket server.

Sources: [web/server.js:67-73]()

### API Routes

The server exposes a comprehensive set of RESTful API endpoints that the UI uses to interact with Gekko:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/info` | GET | Get general information about Gekko |
| `/api/strategies` | GET | Get available trading strategies |
| `/api/configPart/:part` | GET | Get specific parts of the configuration |
| `/api/apiKeys` | GET | Get configured API keys |
| `/api/imports` | GET | Get list of data imports |
| `/api/gekkos` | GET | Get list of running Gekko instances |
| `/api/exchanges` | GET | Get available exchanges |
| `/api/backtest` | POST | Run a backtest with specified parameters |
| `/api/import` | POST | Import market data |
| `/api/startGekko` | POST | Start a new Gekko instance |
| `/api/stopGekko` | POST | Stop a running Gekko instance |
| `/api/deleteGekko` | POST | Delete a Gekko instance |
| `/api/getCandles` | POST | Get candle data |

Sources: [web/server.js:77-101]()

## Client-Side Components

The client-side of the UI is a Single-Page Application (SPA) built with Vue.js:

### Vue.js Application

The Vue.js application uses modern front-end architecture with:

1. **Vue Router**: For client-side navigation between different sections
2. **Vuex**: For centralized state management
3. **SuperAgent**: For making HTTP requests to the API
4. **WebSocket Client**: For receiving real-time updates

Sources: [web/vue/package.json:9-15]()

### Data Flow in the UI

```mermaid
sequenceDiagram
    participant User
    participant VueUI as "Vue.js UI"
    participant Vuex as "Vuex Store"
    participant API as "SuperAgent API Client"
    participant WS as "WebSocket Client"
    participant Server as "Koa Server"
    
    User->>VueUI: Interact with UI
    
    alt HTTP Request Flow
        VueUI->>Vuex: Dispatch action
        Vuex->>API: Make API request
        API->>Server: HTTP Request
        Server->>API: HTTP Response
        API->>Vuex: Update state
        Vuex->>VueUI: Reactive update
    end
    
    alt WebSocket Flow
        Server->>WS: Send update
        WS->>Vuex: Update state
        Vuex->>VueUI: Reactive update
    end
    
    VueUI->>User: Display updated UI
```

Sources: [web/vue/package.json:9-15]()

## Key Features of the UI

### Configuration Interface

The UI provides interfaces for configuring:
- Trading strategies
- Exchanges and markets
- Timeframes and data settings
- API keys for exchanges

### Backtesting Interface

The backtesting interface allows users to:
1. Select a strategy and configure its parameters
2. Choose a market and time range
3. Run the backtest
4. View performance metrics and charts

When a backtest is submitted, it's sent to the server as a POST request to `/api/backtest` with a configuration object:

```javascript
{
  gekkoConfig: {
    watch: {exchange: "poloniex", currency: "USDT", asset: "BTC"},
    // other config options...
  },
  data: {
    candleProps: ["close", "start"],
    indicatorResults: true,
    report: true,
    roundtrips: true
  }
}
```

The server then runs the backtest and returns the results, which are displayed in the UI.

Sources: [web/routes/backtest.js:1-31]()

### Live Trading & Paper Trading Interface

The UI provides interfaces for:
1. Starting new Gekko instances for paper trading or live trading
2. Monitoring running instances
3. Stopping or deleting instances

### Data Import Interface

The UI allows users to import historical market data for backtesting, with options for:
1. Selecting an exchange and market
2. Specifying a date range
3. Monitoring import progress

## Starting and Accessing the UI

The UI is automatically started when Gekko is run without the `--headless` flag. The server listens on the port and host specified in the configuration (default: http://localhost:3000).

```javascript
server.listen(config.api.port, config.api.host, '::', () => {
  const host = `${config.ui.host}:${config.ui.port}${config.ui.path}`;

  if(config.ui.ssl) {
    var location = `https://${host}`;
  } else {
    var location = `http://${host}`;
  }

  console.log('Serving Gekko UI on ' + location + '\n');

  // only open a browser when running `node gekko`
  if(!isDevServer && !config.headless) {
    opn(location)
      .catch(err => {
        console.log('Something went wrong when trying to open your web browser. UI is running on ' + location + '.');
    });
  }
});
```

Sources: [web/server.js:119-139]()

## Integration with Gekko Core

The UI communicates with the core Gekko functionality through:

1. **API Routes**: Routes like `/api/backtest` that call core Gekko functions like `pipelineRunner`
2. **WebSocket Updates**: Real-time updates from running Gekko instances
3. **GekkoManager**: Manages the lifecycle of Gekko instances

```mermaid
graph TD
    subgraph "UI System"
        WebUI["Web UI (Vue.js)"]
        KoaServer["Koa Server"]
        APIRoutes["API Routes"]
        WSServer["WebSocket Server"]
        GekkoManager["GekkoManager"]
    end
    
    subgraph "Core System"
        Pipeline["Pipeline"]
        Market["Market"]
        GekkoStream["GekkoStream"]
        TradingAdvisor["Trading Advisor"]
        Strategies["Strategies"]
    end
    
    WebUI --> KoaServer
    KoaServer --> APIRoutes
    KoaServer --> WSServer
    
    APIRoutes --> Pipeline
    APIRoutes --> GekkoManager
    
    GekkoManager --> Pipeline
    WSServer --> GekkoManager
    
    Pipeline --> Market
    Pipeline --> GekkoStream
    GekkoStream --> TradingAdvisor
    TradingAdvisor --> Strategies
```

Sources: [web/routes/backtest.js:5](), [web/server.js:67-73]()

## UI Development

For developers looking to modify the UI:

1. The Vue.js application is located in the `web/vue` directory
2. The server-side code is in the `web` directory
3. API routes are defined in `web/routes`

The UI can be built using the Vue CLI:
```
cd web/vue
npm run build
```

For development, you can run the UI in development mode:
```
cd web/vue
npm run serve
```

Sources: [web/vue/package.json:5-8]()

---


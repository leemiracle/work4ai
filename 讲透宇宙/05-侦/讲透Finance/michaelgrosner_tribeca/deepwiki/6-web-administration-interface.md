<!-- source: DeepWiki mcp.deepwiki.com · repo michaelgrosner/tribeca · page 6 Web Administration Interface · fetched 2026-11-12 -->

# Web Administration Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/admin/client.ts](src/admin/client.ts)
- [src/admin/pair.ts](src/admin/pair.ts)
- [src/static/index.html](src/static/index.html)

</details>



## Purpose and Scope

This document details the web-based user interface provided by Tribeca for monitoring and controlling the cryptocurrency market making system. The administration interface allows traders to view market data, manage orders, adjust quoting parameters, and monitor trading performance in real-time. For information about the underlying trading components that this interface controls, see [Core Trading Service](#2.1) and [Quoting Engine](#4).

## Architecture Overview

The Web Administration Interface is built using Angular and communicates with the backend trading service via Socket.IO. It provides a real-time dashboard for monitoring and controlling all aspects of the trading system.

```mermaid
graph TD
    subgraph "Web Administration Interface"
        UI["Angular UI Components"]
        Client["Client Controller (uiCtrl)"]
        Socket["Socket.IO Client"]
    end
    
    subgraph "Backend Services"
        SocketServer["Socket.IO Server"]
        Messaging["Messaging System"]
        Trading["Trading Service"]
    end
    
    UI <--> Client
    Client <--> Socket
    Socket <--> SocketServer
    SocketServer <--> Messaging
    Messaging <--> Trading
```

Sources: [src/admin/client.ts:1-146](), [src/static/index.html:1-304]()

## Main Components

The web interface consists of several key component areas:

```mermaid
flowchart TD
    Main["Main Interface (uiCtrl)"]
    Main --> Nav["Navigation Bar"]
    Main --> Pair["Trading Pair Display"]
    
    Nav --> OrderSubmit["Order Submission"]
    Nav --> CancelAll["Cancel All Orders"]
    Nav --> TBP["Target Base Position"]
    Nav --> Safety["Trade Safety"]
    
    Pair --> Status["Connection Status"]
    Pair --> MarketData["Market Data Display"]
    Pair --> QParams["Quoting Parameters"]
    Pair --> Orders["Order List"]
    Pair --> Trades["Trade List"]
    Pair --> Position["Position Information"]
    
    MarketData --> Book["Order Book Levels"]
    MarketData --> FV["Fair Value"]
    MarketData --> Quotes["Current Quotes"]
```

Sources: [src/static/index.html:112-302](), [src/admin/client.ts:34-132]()

## Connection and State Management

The interface maintains connection state with both the trading service and the exchange. It visually indicates connection status and provides error messages when disconnected.

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> ConnectedToServer: Server connection established
    ConnectedToServer --> FullyConnected: Exchange connection established
    FullyConnected --> ConnectedToServer: Exchange connection lost
    ConnectedToServer --> Disconnected: Server connection lost
    FullyConnected --> Disconnected: All connections lost
```

Sources: [src/admin/pair.ts:92-138]()

## Main UI Components

### Navigation Bar

The navigation bar provides quick access to key functions and important information:
- Target Base Position display
- Trade Safety indicator
- Order submission form
- Cancel All Orders button

Sources: [src/static/index.html:114-144]()

### Trading Pair Display

The main display area shows information about the current trading pair:
- Connection status (indicated by background color)
- Trading pair activation toggle
- Current positions in base and quote currencies
- Market data and quotes
- Order book visualization

Sources: [src/static/index.html:148-178](), [src/admin/pair.ts:91-167]()

### Quoting Parameters Control

A key component that allows traders to modify the behavior of the automated market maker:

| Parameter | Description |
|-----------|-------------|
| Mode | Quoting mode (determines how orders are placed) |
| FV | Fair value model for price determination |
| apMode | Auto position mode |
| Width | Spread width |
| Size | Order size |
| tbp | Target base position |
| pDiv | Position divergence |
| ewma? | EWMA protection enabled |
| apr? | Aggressive position rebalancing enabled |
| trds | Trades per minute limit |
| /sec | Trade rate seconds |

The interface provides indicators to show whether changes are pending or applied.

Sources: [src/static/index.html:180-293](), [src/admin/pair.ts:64-89]()

### Order List

Displays all active and recent orders with their statuses.

Sources: [src/static/index.html:295-299]()

## Communication with Backend

The interface uses a publish/subscribe pattern to communicate with the backend service:

```mermaid
classDiagram
    class SubscriberFactory {
        +getSubscriber()
    }
    
    class FireFactory {
        +getFire()
    }
    
    class ISubscribe {
        +registerSubscriber()
        +registerConnectHandler()
        +registerDisconnectedHandler()
        +connected: boolean
        +disconnect()
    }
    
    class IFire {
        +fire()
    }
    
    class FormViewModel {
        +master: T
        +display: T
        +pending: boolean
        +connected: boolean
        +reset()
        +update()
        +submit()
    }
    
    class DisplayPair {
        +name: string
        +connected: boolean
        +connectedToExchange: boolean
        +connectedToServer: boolean
        +connectionMessage: string
        +active: QuotingButtonViewModel
        +quotingParameters: DisplayQuotingParameters
        +dispose()
        +updateParameters()
    }
    
    SubscriberFactory --> ISubscribe: creates
    FireFactory --> IFire: creates
    DisplayPair --> FormViewModel: uses
    DisplayPair --> ISubscribe: subscribes via
    DisplayPair --> IFire: fires via
```

The interface subscribes to multiple message topics from the backend:
- Exchange connectivity status
- Fair value updates
- Quote changes
- Order status reports
- Trade executions
- Position updates
- Quoting parameter changes

It can also send messages to the backend to:
- Submit new orders
- Cancel orders
- Modify quoting parameters
- Enable/disable active quoting

Sources: [src/admin/pair.ts:12-49](), [src/admin/client.ts:85-129]()

## User Interaction Flow

The typical workflow for a trader using the web interface is:

```mermaid
sequenceDiagram
    actor Trader
    participant UI as Web Interface
    participant Backend as Trading Service
    participant Exchange
    
    Trader->>UI: Access web interface
    UI->>Backend: Connect via Socket.IO
    Backend->>UI: Send product advertisement
    UI->>Trader: Display trading interface
    
    Backend->>Exchange: Connect to exchange
    Exchange->>Backend: Market data updates
    Backend->>UI: Market data & position updates
    UI->>Trader: Display market & position info
    
    Note over Trader,UI: Configure trading parameters
    Trader->>UI: Update quoting parameters
    UI->>Backend: Send parameter updates
    Backend->>UI: Confirm parameters applied
    
    Note over Trader,UI: Activate trading
    Trader->>UI: Toggle active button
    UI->>Backend: Send active state change
    Backend->>Exchange: Begin automated trading
    
    Note over Exchange,Backend: Automated trading loop
    Exchange->>Backend: Market updates
    Backend->>Exchange: Place/cancel orders
    Backend->>UI: Send order/trade updates
    UI->>Trader: Display orders and trades
    
    Note over Trader,UI: Manual order management
    Trader->>UI: Submit manual order
    UI->>Backend: Send order request
    Backend->>Exchange: Place order
    Exchange->>Backend: Order confirmation
    Backend->>UI: Order status update
    UI->>Trader: Display updated order
```

Sources: [src/admin/client.ts:81-132](), [src/admin/pair.ts:91-167]()

## Order Submission Form

The interface includes a form for manual order submission:

| Field | Description |
|-------|-------------|
| Side | Buy or Sell |
| Price | Order price |
| Size | Order quantity |
| TIF | Time in force |
| Type | Order type (limit, market, etc.) |

Sources: [src/static/index.html:69-96](), [src/admin/client.ts:44-80]()

## Position and Risk Display

The interface shows current positions and provides risk metrics:
- Base currency position (available and held)
- Quote currency position (available and held)
- Position value
- Trade safety indicators

Sources: [src/static/index.html:98-110]()

## Market Data Display

The market data section shows:
- Order book depth visualization
- Fair value and spread
- Current quotes (bid/ask prices and sizes)
- Visual indicators for when quotes are live in the market

Sources: [src/static/index.html:37-67]()

## Implementation Details

The web interface is implemented using:
- Angular.js framework
- Bootstrap for styling
- UI-Grid for tabular data display
- Socket.IO for real-time communication

The main file structure includes:
- `client.ts`: Main Angular module and controller
- `pair.ts`: Trading pair display and management
- `index.html`: HTML template and layout

Sources: [src/admin/client.ts:1-146](), [src/admin/pair.ts:1-167](), [src/static/index.html:1-304]()

---


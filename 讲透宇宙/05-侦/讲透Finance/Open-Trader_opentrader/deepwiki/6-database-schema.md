<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Trader/opentrader · page 6 Database Schema · fetched 2026-11-12 -->

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backtesting/src/backtesting.ts](packages/backtesting/src/backtesting.ts)
- [packages/bot-processor/src/strategy-runner.ts](packages/bot-processor/src/strategy-runner.ts)
- [packages/bot-processor/src/types/bot/bot-context.type.ts](packages/bot-processor/src/types/bot/bot-context.type.ts)
- [packages/bot-processor/src/utils/createContext.ts](packages/bot-processor/src/utils/createContext.ts)
- [packages/bot-templates/src/templates/test/index.ts](packages/bot-templates/src/templates/test/index.ts)
- [packages/bot-templates/src/templates/test/testError.ts](packages/bot-templates/src/templates/test/testError.ts)
- [packages/bot-templates/src/templates/test/testMarketOrder.ts](packages/bot-templates/src/templates/test/testMarketOrder.ts)
- [packages/db/src/entities/order.entity.ts](packages/db/src/entities/order.entity.ts)
- [packages/db/src/entities/smart-trade.entity.ts](packages/db/src/entities/smart-trade.entity.ts)
- [packages/db/src/extension/models/custom-bot.model.ts](packages/db/src/extension/models/custom-bot.model.ts)
- [packages/db/src/extension/models/grid-bot.model.ts](packages/db/src/extension/models/grid-bot.model.ts)
- [packages/db/src/extension/models/order.model.ts](packages/db/src/extension/models/order.model.ts)
- [packages/db/src/extension/models/smart-trade.model.ts](packages/db/src/extension/models/smart-trade.model.ts)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/db/src/types/bot/bot.schema.ts](packages/db/src/types/bot/bot.schema.ts)
- [packages/db/src/types/bot/index.ts](packages/db/src/types/bot/index.ts)
- [packages/db/src/types/exchange-account/exchange-account-with-credentials.ts](packages/db/src/types/exchange-account/exchange-account-with-credentials.ts)
- [packages/db/src/types/grid-bot/grid-bot.schema.ts](packages/db/src/types/grid-bot/grid-bot.schema.ts)
- [packages/db/src/xprisma.ts](packages/db/src/xprisma.ts)
- [packages/db/tsconfig.json](packages/db/tsconfig.json)
- [packages/prisma/src/schema.prisma](packages/prisma/src/schema.prisma)
- [packages/processing/src/bot/bot.processing.ts](packages/processing/src/bot/bot.processing.ts)
- [packages/trpc/src/routers/private/grid-bot/get-bot/handler.ts](packages/trpc/src/routers/private/grid-bot/get-bot/handler.ts)

</details>



This page documents the database schema used in OpenTrader, describing the core data models, their relationships, and how they're accessed in the codebase. It covers the Prisma schema definition, model extensions, and integration with the trading engine. For information about the API that interacts with this database, see [API and Server](#5).

## Database Configuration

OpenTrader uses Prisma as its ORM (Object-Relational Mapping) tool with SQLite as the default database provider. 

```mermaid
graph TD
    PrismaClient["PrismaClient"] --> xprisma["xprisma (Extended Client)"]
    
    xprisma --> BotModels["Bot Models"]
    xprisma --> OrderModel["Order Model"]
    xprisma --> SmartTradeModel["SmartTrade Model"]
    
    subgraph "Bot Model Extensions"
        BotModels --> GridBotModel["Grid Bot Model"]
        BotModels --> DcaBotModel["DCA Bot Model"]
        BotModels --> CustomBotModel["Custom Bot Model"]
    end
    
    subgraph "Core Database Models"
        User
        ExchangeAccount
        Bot
        SmartTrade
        Order
        BotLog
        Markets
        PaperAsset
        PaperOrder
    end
    
    Core["Core Trading Engine"] --> xprisma
```

The database configuration is defined in the Prisma schema file, which specifies the models, relationships, and data sources.

Sources: [packages/prisma/src/schema.prisma:1-28](), [packages/db/src/xprisma.ts:1-114]()

## Entity Relationship Diagram

The following diagram shows the key entities in the database and their relationships:

```mermaid
erDiagram
    User ||--o{ ExchangeAccount : "owns"
    User ||--o{ Bot : "owns"
    User ||--o{ SmartTrade : "owns"
    
    ExchangeAccount ||--o{ Bot : "primary for"
    ExchangeAccount }o--o{ Bot : "additional for"
    ExchangeAccount ||--o{ SmartTrade : "used by"
    ExchangeAccount ||--o{ Order : "places"
    
    Bot ||--o{ SmartTrade : "creates"
    Bot ||--o{ BotLog : "generates"
    
    SmartTrade ||--o{ Order : "consists of"
    
    Markets {
        string exchangeCode PK
        string markets
        datetime updatedAt
    }
    
    PaperAsset {
        string currency PK
        float balance
    }
    
    PaperOrder {
        int id PK
        string type
        string symbol
        string side
        float quantity
        float price
        string status
    }
```

Sources: [packages/prisma/src/schema.prisma:92-263]()

## Core Data Models

### User Model

The `User` model represents a user of the trading system with their associated trading entities.

```mermaid
classDiagram
    class User {
        +int id
        +string email
        +string? displayName
        +string role
        +ExchangeAccount[] exchangeAccounts
        +SmartTrade[] smartTrades
        +Bot[] bots
    }
```

Sources: [packages/prisma/src/schema.prisma:92-101]()

### ExchangeAccount Model

The `ExchangeAccount` model stores credentials and configuration for connecting to cryptocurrency exchanges.

```mermaid
classDiagram
    class ExchangeAccount {
        +int id
        +string name
        +string? label
        +string exchangeCode
        +string apiKey
        +string secretKey
        +string? password
        +boolean isDemoAccount
        +boolean isPaperAccount
        +int ownerId
        +datetime createdAt
        +datetime updatedAt
        +boolean expired
    }
```

Each exchange account is owned by a user and can be used by multiple bots and smart trades. The model includes fields for API credentials, account type (paper or real), and metadata.

Sources: [packages/prisma/src/schema.prisma:103-129](), [packages/db/src/types/exchange-account/exchange-account-with-credentials.ts:1-7]()

### SmartTrade Model

The `SmartTrade` model represents a trading operation with specific entry and exit strategies.

```mermaid
classDiagram
    class SmartTrade {
        +int id
        +string type
        +string entryType
        +string takeProfitType
        +string symbol
        +string? ref
        +int exchangeAccountId
        +int? botId
        +int ownerId
        +datetime createdAt
        +datetime updatedAt
        +Order[] orders
    }
```

Key characteristics:
- Each SmartTrade has a type (e.g., "Trade" or "DCA")
- Entry types include "Order" or "Ladder"
- Take profit types include "Order", "Ladder", or "None"
- Contains multiple orders for execution
- Can be created manually or by a bot

Sources: [packages/prisma/src/schema.prisma:131-154](), [packages/db/src/entities/smart-trade.entity.ts:1-168](), [packages/db/src/extension/models/smart-trade.model.ts:1-35]()

### Order Model

The `Order` model represents an order placed on an exchange.

```mermaid
classDiagram
    class Order {
        +int id
        +string status
        +string type
        +string entityType
        +string side
        +float? price
        +float? stopPrice
        +float? relativePrice
        +float? filledPrice
        +float? fee
        +string symbol
        +int exchangeAccountId
        +string? exchangeOrderId
        +float quantity
        +int smartTradeId
        +datetime createdAt
        +datetime? placedAt
        +datetime? syncedAt
        +datetime? filledAt
        +datetime updatedAt
    }
```

Key characteristics:
- Tracks complete order lifecycle (Idle, Placed, Filled, Canceled, etc.)
- Supports different order types (Limit, Market)
- Records execution details (filled price, fee, timestamps)
- Part of a SmartTrade

Sources: [packages/prisma/src/schema.prisma:156-183](), [packages/db/src/entities/order.entity.ts:1-192](), [packages/db/src/extension/models/order.model.ts:1-85]()

### Bot Model

The `Bot` model represents a trading bot with specific settings and state.

```mermaid
classDiagram
    class Bot {
        +int id
        +string type
        +string name
        +string? label
        +string symbol
        +boolean enabled
        +boolean logging
        +string template
        +string? timeframe
        +boolean processing
        +datetime createdAt
        +string settings
        +string state
        +int exchangeAccountId
        +int ownerId
    }
```

Key characteristics:
- Supports different bot types (e.g., Grid Bot, DCA Bot)
- Settings and state are stored as JSON strings
- Links to a template that defines its behavior
- Can operate on a specific timeframe

Sources: [packages/prisma/src/schema.prisma:185-225](), [packages/db/src/extension/models/grid-bot.model.ts:1-149](), [packages/db/src/extension/models/custom-bot.model.ts:1-143](), [packages/processing/src/bot/bot.processing.ts:1-249]()

### BotLog Model

The `BotLog` model records bot actions and errors for debugging and auditing.

```mermaid
classDiagram
    class BotLog {
        +int id
        +string action
        +string? triggerEventType
        +string? context
        +string? error
        +datetime startedAt
        +datetime endedAt
        +datetime createdAt
        +int botId
    }
```

Sources: [packages/prisma/src/schema.prisma:227-238]()

### Paper Trading Models

The system includes models for paper trading simulation:

```mermaid
classDiagram
    class PaperAsset {
        +string currency
        +float balance
    }
    
    class PaperOrder {
        +int id
        +string type
        +string symbol
        +string side
        +float quantity
        +float? price
        +float? filledPrice
        +datetime lastTradeTimestamp
        +string status
        +float fee
        +datetime createdAt
    }
```

Sources: [packages/prisma/src/schema.prisma:246-263]()

## Model Extensions

OpenTrader extends the basic Prisma models with custom functionality through model extensions in the `xprisma` client.

### Extended Prisma Client (xprisma)

The `xprisma` client extends the base PrismaClient to add specialized methods and type-safe access:

```mermaid
graph TD
    Client["PrismaClient"] -->|extends| xprisma["xprisma"]
    
    xprisma --> BotExt["Bot Extensions"]
    xprisma --> OrderExt["Order Extensions"]
    xprisma --> STExt["SmartTrade Extensions"]
    
    BotExt --> GridBot["grid: Type-safe Grid Bot methods"]
    BotExt --> DcaBot["dca: Type-safe DCA Bot methods"]
    BotExt --> CustomBot["custom: Type-safe Custom Bot methods"]
    BotExt --> SetProcess["setProcessing: Update processing state"]
    BotExt --> UpdateState["updateState: Update bot state"]
    
    OrderExt --> FindByExchange["findByExchangeOrderId"]
    OrderExt --> RemoveRef["removeRef"]
    OrderExt --> UpdateStatus["updateStatus"]
    OrderExt --> FilledStatus["updateStatusToFilled"]
    OrderExt --> SyncedAt["updateSyncedAt"]
    
    STExt --> ClearRef["clearRef"]
    STExt --> SetRef["setRef"]
    STExt --> FindByExOrder["findByExchangeOrderId"]
```

Sources: [packages/db/src/xprisma.ts:1-114]()

### Bot Model Extensions

Bot model extensions provide type-safe access to different types of bots:

1. **Grid Bot Model**: Handles Grid Bot specific settings and operations
   - Parses Grid Bot settings JSON using the `ZGridBotSettings` schema
   - Enforces type checking on Grid Bot operations

2. **Custom Bot Model**: Handles generic bot settings and operations
   - Parses generic bot settings JSON using the `ZBotSettings` schema
   - Provides methods for managing bot state

Sources: [packages/db/src/extension/models/grid-bot.model.ts:1-149](), [packages/db/src/extension/models/custom-bot.model.ts:1-143]()

### Order Model Extension

The Order model extension provides specialized methods for order operations:

```typescript
// Methods available on xprisma.order
{
  findByExchangeOrderId(exchangeOrderId: string)
  removeRef(orderId: number)
  updateStatus(status: "Canceled" | "Revoked" | "Deleted", orderId: number)
  updateStatusToFilled({ orderId, filledPrice, filledAt, fee })
  updateSyncedAt(orderId: number)
}
```

Sources: [packages/db/src/extension/models/order.model.ts:1-85]()

### SmartTrade Model Extension

The SmartTrade model extension provides specialized methods for SmartTrade operations:

```typescript
// Methods available on xprisma.smartTrade
{
  clearRef(id: number)
  setRef(id: number, ref: string | null)
  findByExchangeOrderId(exchangeOrderId: string)
}
```

Sources: [packages/db/src/extension/models/smart-trade.model.ts:1-35]()

## Entity Type Safety

OpenTrader includes entity builders that convert database records to type-safe entities:

### Order Entity

The `OrderEntity` provides type-safe handling of orders based on their type and status:

```mermaid
graph TD
    OrderModel["Order (Database Model)"] -->|toOrderEntity| OrderEntity["OrderEntity"]
    
    OrderEntity --> LimitOrder["LimitOrder"]
    OrderEntity --> MarketOrder["MarketOrder"]
    
    LimitOrder --> LimitIdle["LimitOrderIdle"]
    LimitOrder --> LimitPlaced["LimitOrderPlaced"]
    LimitOrder --> LimitFilled["LimitOrderFilled"]
    LimitOrder --> LimitCanceled["LimitOrderCanceled"]
    LimitOrder --> LimitRevoked["LimitOrderRevoked"]
    LimitOrder --> LimitDeleted["LimitOrderDeleted"]
    
    MarketOrder --> MarketIdle["MarketOrderIdle"]
    MarketOrder --> MarketPlaced["MarketOrderPlaced"]
    MarketOrder --> MarketFilled["MarketOrderFilled"]
    MarketOrder --> MarketCanceled["MarketOrderCanceled"]
    MarketOrder --> MarketRevoked["MarketOrderRevoked"]
    MarketOrder --> MarketDeleted["MarketOrderDeleted"]
```

Sources: [packages/db/src/entities/order.entity.ts:1-192]()

### SmartTrade Entity

The `SmartTradeEntity` provides type-safe access to SmartTrades based on their entry and take-profit types:

```mermaid
graph TD
    STModel["SmartTrade (Database Model)"] -->|toSmartTradeEntity| STEntity["SmartTradeEntity"]
    
    STEntity --> OrderNone["SmartTradeEntity_Order_None"]
    STEntity --> OrderOrder["SmartTradeEntity_Order_Order"]
    STEntity --> OrderLadder["SmartTradeEntity_Order_Ladder"]
    STEntity --> LadderOrder["SmartTradeEntity_Ladder_Order"]
    STEntity --> LadderLadder["SmartTradeEntity_Ladder_Ladder"]
```

Sources: [packages/db/src/entities/smart-trade.entity.ts:1-168]()

## Integration with Trading Engine

The database schema integrates with the trading engine through the bot processing system:

```mermaid
sequenceDiagram
    participant TE as "Trading Engine"
    participant BP as "BotProcessing"
    participant DB as "xprisma (Database)"
    participant SR as "StrategyRunner"
    participant ST as "SmartTradeExecutor"
    
    TE->>BP: process(botId)
    BP->>DB: Load bot with exchangeAccount
    BP->>DB: Set processing=true
    BP->>SR: Start/Process/Stop
    SR->>ST: Create SmartTrade
    ST->>DB: Store SmartTrade and Orders
    SR-->>BP: Complete execution
    BP->>DB: Update bot state
    BP->>DB: Set processing=false
    BP->>DB: Log execution
```

The `BotProcessing` class manages the interaction between bots and the database, handling state persistence, order creation, and event logging.

Sources: [packages/processing/src/bot/bot.processing.ts:1-249](), [packages/bot-processor/src/strategy-runner.ts:1-111]()

## JSON Serialization

Several database fields store structured data as JSON strings:

1. **Bot Settings**: Stores bot configuration
   - Grid Bot settings use `ZGridBotSettings` schema
   - Generic bot settings use `ZBotSettings` schema
   - Settings are validated on save and parsed on load

2. **Bot State**: Stores bot execution state
   - Persisted between bot executions
   - Allows bots to maintain state across restarts

3. **BotLog Context**: Stores market data for debugging
   - Records the market conditions that triggered a bot action
   - Helps with debugging and analysis

Sources: [packages/db/src/extension/models/grid-bot.model.ts:31-39](), [packages/db/src/extension/models/custom-bot.model.ts:26-32](), [packages/db/src/xprisma.ts:59-70]()

## Practical Database Operations

Here are examples of common database operations in the codebase:

1. **Loading a Bot**:
```typescript
const bot = await xprisma.bot.grid.findUniqueOrThrow({
  where: { id: botId },
  include: { exchangeAccount: true }
});
```

2. **Updating Bot State**:
```typescript
await xprisma.bot.updateState(botState, botId);
```

3. **Creating Bot Log**:
```typescript
await xprisma.botLog.log({
  startedAt: new Date(t0),
  endedAt: new Date(),
  botId: bot.id,
  context: market,
  action: command,
  triggerEventType
});
```

4. **Finding Orders by Exchange ID**:
```typescript
const order = await xprisma.order.findByExchangeOrderId(exchangeOrderId);
```

Sources: [packages/processing/src/bot/bot.processing.ts:22-27](), [packages/processing/src/bot/bot.processing.ts:107](), [packages/processing/src/bot/bot.processing.ts:109-118](), [packages/db/src/extension/models/order.model.ts:5-13]()

## Testing and Backtesting Support

The database schema includes support for backtesting through the `MemoryStore` and `MemoryExchange` components, which simulate database operations during backtesting without persisting data.

```mermaid
graph TD
    BT["Backtesting"] --> MS["MarketSimulator"]
    BT --> ME["MemoryExchange"]
    BT --> MST["MemoryStore"]
    
    ME --> MS
    MST --> MS
    
    BT --> SR["StrategyRunner"]
    SR --> ME
    SR --> MST
```

Sources: [packages/backtesting/src/backtesting.ts:1-96]()

---


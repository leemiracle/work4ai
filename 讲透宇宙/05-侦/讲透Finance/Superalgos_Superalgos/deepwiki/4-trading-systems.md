<!-- source: DeepWiki mcp.deepwiki.com · repo Superalgos/Superalgos · page 4 Trading Systems · fetched 2026-11-12 -->

# Trading Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Platform/Client/eventServer.js](Platform/Client/eventServer.js)
- [Platform/Client/webSocketsInterface.js](Platform/Client/webSocketsInterface.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingExecution.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js)
- [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js](Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js)
- [Projects/Community-Plugins/SA/Utilities/PluginsAtGithub.js](Projects/Community-Plugins/SA/Utilities/PluginsAtGithub.js)
- [Projects/Decentralized-Exchanges/Icons/DeFi/install-pair.png](Projects/Decentralized-Exchanges/Icons/DeFi/install-pair.png)
- [Projects/Decentralized-Exchanges/Icons/DeFi/uninstall-pair.png](Projects/Decentralized-Exchanges/Icons/DeFi/uninstall-pair.png)
- [Projects/Decentralized-Exchanges/UI/Node-Action-Functions/DecentralizedExchangesFunctions.js](Projects/Decentralized-Exchanges/UI/Node-Action-Functions/DecentralizedExchangesFunctions.js)
- [Projects/Decentralized-Exchanges/UI/Node-Action-Functions/NodeActionSwitch.js](Projects/Decentralized-Exchanges/UI/Node-Action-Functions/NodeActionSwitch.js)
- [Projects/Foundations/SA/Utilities/WebAccess.js](Projects/Foundations/SA/Utilities/WebAccess.js)
- [Projects/Foundations/TS/Function-Libraries/TaskFunctions.js](Projects/Foundations/TS/Function-Libraries/TaskFunctions.js)
- [Projects/Foundations/TS/Task-Modules/DebugLog.js](Projects/Foundations/TS/Task-Modules/DebugLog.js)
- [Projects/Foundations/TS/Task-Modules/EventServerClient.js](Projects/Foundations/TS/Task-Modules/EventServerClient.js)
- [Projects/Governance/SA/Utilities/SigningAccounts.js](Projects/Governance/SA/Utilities/SigningAccounts.js)
- [Projects/Network/NT/Modules/HttpInterface.js](Projects/Network/NT/Modules/HttpInterface.js)
- [Projects/Network/SA/Modules/HttpNetworkClient.js](Projects/Network/SA/Modules/HttpNetworkClient.js)
- [Projects/Network/SA/Modules/P2PNetworkStart.js](Projects/Network/SA/Modules/P2PNetworkStart.js)
- [Projects/Open-Storage/SA/Modules/OpenStorageNetworkClient.js](Projects/Open-Storage/SA/Modules/OpenStorageNetworkClient.js)
- [Projects/Open-Storage/SA/Modules/OpenStorageTaskServerClient.js](Projects/Open-Storage/SA/Modules/OpenStorageTaskServerClient.js)
- [Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js](Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js)
- [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js](Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js)
- [Projects/Social-Trading/SA/Function-Libraries/UserProfile.js](Projects/Social-Trading/SA/Function-Libraries/UserProfile.js)
- [Projects/Social-Trading/SA/Globals/PostTypes.js](Projects/Social-Trading/SA/Globals/PostTypes.js)
- [Projects/Social-Trading/SA/Globals/ReactionTypes.js](Projects/Social-Trading/SA/Globals/ReactionTypes.js)
- [Projects/Social-Trading/SA/Modules/P2PNetworkInterface.js](Projects/Social-Trading/SA/Modules/P2PNetworkInterface.js)
- [Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js](Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js)
- [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js](Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js)
- [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js](Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js)
- [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js)
- [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js](Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js)
- [Projects/User-Apps/Schemas/App-Schema/desktop-apps.json](Projects/User-Apps/Schemas/App-Schema/desktop-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/mobile-apps.json](Projects/User-Apps/Schemas/App-Schema/mobile-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/server-apps.json](Projects/User-Apps/Schemas/App-Schema/server-apps.json)
- [Projects/User-Apps/Schemas/App-Schema/user-apps.json](Projects/User-Apps/Schemas/App-Schema/user-apps.json)
- [Social-Trading/Client/cleanHttpInterface.js](Social-Trading/Client/cleanHttpInterface.js)
- [Social-Trading/Client/expressHttpInterface/controllers/posts.controller.js](Social-Trading/Client/expressHttpInterface/controllers/posts.controller.js)
- [Social-Trading/Client/expressHttpInterface/controllers/social.controller.js](Social-Trading/Client/expressHttpInterface/controllers/social.controller.js)
- [Social-Trading/Client/expressHttpInterface/controllers/users.controller.js](Social-Trading/Client/expressHttpInterface/controllers/users.controller.js)
- [Social-Trading/Client/expressHttpInterface/expressServer.js](Social-Trading/Client/expressHttpInterface/expressServer.js)
- [Social-Trading/Client/expressHttpInterface/routes/index.js](Social-Trading/Client/expressHttpInterface/routes/index.js)
- [Social-Trading/Client/expressHttpInterface/routes/post.routes.js](Social-Trading/Client/expressHttpInterface/routes/post.routes.js)
- [Social-Trading/Client/expressHttpInterface/routes/social.routes.js](Social-Trading/Client/expressHttpInterface/routes/social.routes.js)
- [Social-Trading/Client/expressHttpInterface/routes/user.routes.js](Social-Trading/Client/expressHttpInterface/routes/user.routes.js)
- [Social-Trading/Client/expressHttpInterface/services/index.js](Social-Trading/Client/expressHttpInterface/services/index.js)
- [Social-Trading/Client/expressHttpInterface/services/post.service.js](Social-Trading/Client/expressHttpInterface/services/post.service.js)
- [Social-Trading/Client/expressHttpInterface/services/social.service.js](Social-Trading/Client/expressHttpInterface/services/social.service.js)
- [Social-Trading/Client/expressHttpInterface/services/user.service.js](Social-Trading/Client/expressHttpInterface/services/user.service.js)
- [Social-Trading/Vue-UI/src/assets/superalgos.png](Social-Trading/Vue-UI/src/assets/superalgos.png)
- [Social-Trading/Vue-UI/src/components/CommentComponents/Comment.vue](Social-Trading/Vue-UI/src/components/CommentComponents/Comment.vue)
- [Social-Trading/Vue-UI/src/components/CommentComponents/CommentInput.vue](Social-Trading/Vue-UI/src/components/CommentComponents/CommentInput.vue)
- [Social-Trading/Vue-UI/src/components/CommentComponents/CommentList.vue](Social-Trading/Vue-UI/src/components/CommentComponents/CommentList.vue)
- [Social-Trading/Vue-UI/src/components/EmojiComponents/EmojiPicker.vue](Social-Trading/Vue-UI/src/components/EmojiComponents/EmojiPicker.vue)
- [Social-Trading/Vue-UI/src/components/EmojiComponents/ReactionPicker.vue](Social-Trading/Vue-UI/src/components/EmojiComponents/ReactionPicker.vue)
- [Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue](Social-Trading/Vue-UI/src/components/FollowComponents/FollowPanel.vue)
- [Social-Trading/Vue-UI/src/components/LogoutComponent.vue](Social-Trading/Vue-UI/src/components/LogoutComponent.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostComments.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostComponent.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostComponent.vue)
- [Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue](Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/ProfilePanel.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/ProfilePanel.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/UpdateProfileComponent.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/MyProfileComponents/UpdateProfileComponent.vue)
- [Social-Trading/Vue-UI/src/components/ProfileComponents/UsersProfileComponents/UsersProfilePanel.vue](Social-Trading/Vue-UI/src/components/ProfileComponents/UsersProfileComponents/UsersProfilePanel.vue)
- [Social-Trading/Vue-UI/src/components/SettingsComponents/SettingsPanel.vue](Social-Trading/Vue-UI/src/components/SettingsComponents/SettingsPanel.vue)
- [Social-Trading/Vue-UI/src/components/UploaderComponents/UploadImagePanel.vue](Social-Trading/Vue-UI/src/components/UploaderComponents/UploadImagePanel.vue)
- [Social-Trading/Vue-UI/src/components/WalletComponents/WalletPanel.vue](Social-Trading/Vue-UI/src/components/WalletComponents/WalletPanel.vue)
- [Social-Trading/Vue-UI/src/services/PostService.js](Social-Trading/Vue-UI/src/services/PostService.js)
- [Social-Trading/Vue-UI/src/services/ProfileService.js](Social-Trading/Vue-UI/src/services/ProfileService.js)
- [Social-Trading/Vue-UI/src/services/SocialService.js](Social-Trading/Vue-UI/src/services/SocialService.js)
- [Social-Trading/Vue-UI/src/store/index.js](Social-Trading/Vue-UI/src/store/index.js)
- [Social-Trading/Vue-UI/src/views/SocialTradingView.vue](Social-Trading/Vue-UI/src/views/SocialTradingView.vue)
- [Social-Trading/Vue-UI/utils/EmojiList.js](Social-Trading/Vue-UI/utils/EmojiList.js)
- [Social-Trading/Vue-UI/utils/EmojiReactions.js](Social-Trading/Vue-UI/utils/EmojiReactions.js)

</details>



Trading Systems in Superalgos provide a structured framework for defining, executing, and sharing automated trading strategies. This document explains how trading systems work, their components, and how they integrate with other parts of the platform. For information about social trading, see [Social Trading](#4.2).

## Overview

A Trading System is a user-defined set of rules that controls how a trading bot operates. It defines the logic for:

1. When to consider entering a trade
2. How to open positions
3. How to manage open positions
4. When and how to close positions
5. Broadcasting trading signals to the network

Trading systems operate through a well-defined protocol with specific stages, making strategy development systematic and repeatable.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:1-5]()

## Architecture

Trading Systems form a central part of the algorithmic trading functionality in Superalgos, connecting multiple components together.

### Trading Systems Architecture

```mermaid
graph TD
    subgraph "Trading System"
        TS["tradingSystem"]
        Conditions["conditions Map"]
        Formulas["formulas Map"]
        Highlights["highlights Array"]
        Values["values Array"]
        DynamicInd["dynamicIndicators"]
    end

    subgraph "Trading Engine"
        TE["tradingEngine"]
        CurrentState["tradingCurrent State"]
        LastState["tradingLast State"]
        Episode["tradingEpisode"]
        Statistics["Statistics"]
    end

    subgraph "Trading Stages"
        TriggerStage["Trigger Stage"]
        OpenStage["Open Stage"]
        ManageStage["Manage Stage"]
        CloseStage["Close Stage"]
    end

    subgraph "Market Data"
        Chart["chart"]
        Exchange["exchange"]
        Market["market"]
    end

    subgraph "External Systems"
        SignalSystem["Trading Signals"]
        ExchangeAPI["Exchange API"]
        P2PNetwork["P2P Network"]
        SocialTrading["Social Trading"]
        Portfolio["Portfolio Manager"]
    end

    TS --- Conditions
    TS --- Formulas
    TS --- Highlights
    TS --- Values
    TS --- DynamicInd

    TS --- TriggerStage
    TS --- OpenStage
    TS --- ManageStage
    TS --- CloseStage

    TS --- Market
    TS --- Chart
    TS --- Exchange

    TS --- TE

    TriggerStage --> SignalSystem
    OpenStage --> ExchangeAPI
    OpenStage --> SignalSystem
    CloseStage --> ExchangeAPI
    CloseStage --> SignalSystem
    ManageStage --> SignalSystem

    SignalSystem --- P2PNetwork
    P2PNetwork --- SocialTrading
    TS --- Portfolio
```

The Trading System interacts with market data, maintains internal state, and connects to the broader ecosystem including exchanges, signal networks, and social trading capabilities.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:23-38](), [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:19-37]()

### Key Components

1. **Trading System**: Contains conditions, formulas, stages, and user-defined code that define trading logic
2. **Trading Engine**: Maintains state, including current positions, orders, and trading statistics
3. **Trading Stages**: Manages the sequence of operations in a trading strategy
4. **Data Structures**: Provides access to chart, exchange, and market data
5. **External Systems**: Connects to exchanges, broadcast signals, and integrates with social trading

### Data Flow

```mermaid
sequenceDiagram
    participant Market as Market Data
    participant TS as Trading System
    participant TE as Trading Engine
    participant Exchange as Exchange API
    participant Signals as Trading Signals
    participant Social as Social Trading

    Market->>TS: Provide candle/market data
    TS->>TE: Update state
    TS->>TS: Run Trigger Stage
    
    alt Strategy Triggered
        TS->>Signals: Broadcast Trigger Signal
        TS->>TS: Run Open Stage
        TS->>Exchange: Place Orders
        Exchange->>TE: Update Order Status
        TS->>Signals: Broadcast Position Signal
        Signals->>Social: Share with Followers
        
        loop While Position Open
            Market->>TS: New candle data
            TS->>TS: Run Manage Stage
            
            alt Exit Condition Met
                TS->>TS: Run Close Stage
                TS->>Exchange: Close Position
                TS->>Signals: Broadcast Close Signal
                Signals->>Social: Share with Followers
            end
        end
    end
```

This diagram illustrates how data flows through the Trading System, showing the interaction between market data, trading logic, exchange operations, and signal broadcasting.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:242-266]()

## Trading Stages

Trading Systems operate through four sequential stages, each with specific responsibilities and conditions.

### Stage Overview

```mermaid
stateDiagram-v2
    [*] --> "Trigger Stage"
    "Trigger Stage" --> "Open Stage": Take Position
    "Trigger Stage" --> [*]: Trigger Off
    "Open Stage" --> "Manage Stage": Position Opened
    "Manage Stage" --> "Close Stage": Exit Condition Met
    "Close Stage" --> [*]: Position Closed
    
    state "Trigger Stage" {
        [*] --> "Not Open"
        "Not Open" --> "Open": Trigger On Event
        "Open" --> "Closed": Trigger Off Event/Position Taken
    }
    
    state "Open Stage" {
        [*] --> "Not Open"
        "Not Open" --> "Opening": From Trigger Stage
        "Opening" --> "Open": Initial Targets Set
        "Open" --> "Closing": Close Stage Opening
        "Closing" --> "Closed": Orders Processed
    }
    
    state "Manage Stage" {
        [*] --> "Not Open"
        "Not Open" --> "Opening": From Open Stage
        "Opening" --> "Open": Stage Initialized
        "Open" --> "Closed": Position Closed
    }
    
    state "Close Stage" {
        [*] --> "Not Open"
        "Not Open" --> "Opening": From Manage Stage
        "Opening" --> "Open": Stage Initialized
        "Open" --> "Closing": Close Orders Placed
        "Closing" --> "Closed": Position Closed
    }
```

This diagram shows how a trading strategy progresses through the four main stages, including the substates within each stage.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:115-302](), [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:304-451]()

### Trigger Stage

The Trigger Stage determines when to activate a trading strategy:

- **Trigger On**: Identifies potential trading opportunities based on user-defined conditions
- **Trigger Off**: Cancels a triggered strategy before taking a position
- **Take Position**: Initiates position opening when conditions are right

When a strategy is triggered, it selects one of the available trading strategies defined in the system.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:115-302]()

### Open Stage

The Open Stage handles position entry:

- Sets position size and target rates
- Places orders according to execution algorithms (market or limit orders)
- Monitors order status and updates statistics
- Transitions to Manage Stage when position is opened

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:304-451]()

### Manage Stage

The Manage Stage handles ongoing position management:

- Implements stop loss strategies, which can have multiple phases
- Implements take profit strategies, which can also have multiple phases
- Monitors position risk and profit
- Makes decisions about exiting positions

This stage can dynamically adjust stop loss and take profit levels based on market conditions.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:452-610]()

### Close Stage

The Close Stage handles position exit:

- Places exit orders (market or limit)
- Monitors order execution
- Updates position statistics
- Finalizes the trading episode

The Close Stage can be triggered by stop loss, take profit, or user-defined exit conditions.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:611-730]()

## Order Execution

Trading Systems interact with exchanges through a dedicated order execution system.

### Order Types and Workflow

```mermaid
graph TD
    subgraph "Order Creation"
        PlaceOrder["Place Order"]
        CreateEvent["Create Order Event"]
    end
    
    subgraph "Order Types"
        MarketBuy["Market Buy Order"]
        MarketSell["Market Sell Order"]
        LimitBuy["Limit Buy Order"]
        LimitSell["Limit Sell Order"]
    end
    
    subgraph "Order Lifecycle"
        NotOpen["Status: Not Open"]
        Open["Status: Open"]
        Closing["Status: Closing"]
        Closed["Status: Closed"]
    end
    
    subgraph "Exchange Operations"
        SubmitOrder["Submit to Exchange"]
        CheckStatus["Check Order Status"]
        CancelOrder["Cancel Order"]
    end
    
    subgraph "Order Statistics"
        SizePlaced["Size Placed"]
        SizeFilled["Size Filled"]
        FeesPaid["Fees Paid"]
        RateExecuted["Rate Executed"]
    end
    
    CreateEvent --> PlaceOrder
    
    PlaceOrder --> MarketBuy
    PlaceOrder --> MarketSell
    PlaceOrder --> LimitBuy
    PlaceOrder --> LimitSell
    
    MarketBuy --> SubmitOrder
    MarketSell --> SubmitOrder
    LimitBuy --> SubmitOrder
    LimitSell --> SubmitOrder
    
    SubmitOrder --> Open
    NotOpen --> Open
    Open --> CheckStatus
    CheckStatus --> Closing
    Closing --> CancelOrder
    CancelOrder --> Closed
    CheckStatus --> Closed
    
    Open --> SizePlaced
    CheckStatus --> SizeFilled
    CheckStatus --> FeesPaid
    CheckStatus --> RateExecuted
```

This diagram shows the lifecycle of orders in the Trading System, from creation to submission, status monitoring, and completion.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js:122-226]()

### Order Management

The Trading System manages orders through the following process:

1. Create orders based on trading stage logic
2. Submit orders to exchanges through the Exchange API
3. Monitor order status to track fills and cancellations
4. Update trading statistics based on order execution
5. Maintain a history of orders for analysis and reporting

Orders can be cancelled due to:
- User-defined cancel conditions
- Stage transitions (e.g., when Close Stage is initiated)
- Explicit cancellation from the Trading System

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingOrders.js:228-253]()

## Trading Signals

Trading Systems can both generate and consume trading signals, enabling communication between traders.

### Signal Flow Architecture

```mermaid
graph TD
    subgraph "Trading System"
        TradingSystem["Trading System"]
        Stages["Trading Stages"]
        Events["Trading Events"]
    end
    
    subgraph "Signal Generation"
        OutgoingSignals["outgoingTradingSignalsModule"]
        SignalBroadcast["broadcastSignal()"]
        CandleSignals["outgoingCandleSignals"]
    end
    
    subgraph "P2P Network"
        P2PClient["P2P Network Client"]
        HTTPInterface["HTTP Network Interface"]
        NetworkNode["P2P Network Node"]
    end
    
    subgraph "Signal Reception"
        IncomingSignals["incomingTradingSignalsModule"]
        GetSignals["getAllSignals()"]
        CandleSignalReceive["incomingCandleSignals"]
    end
    
    subgraph "Social Trading"
        SocialEntity["Social Entity"]
        SocialGraph["Social Graph"]
        Followers["Followers"]
    end
    
    Events --> OutgoingSignals
    OutgoingSignals --> SignalBroadcast
    SignalBroadcast --> CandleSignals
    CandleSignals --> P2PClient
    
    P2PClient --> HTTPInterface
    HTTPInterface --> NetworkNode
    NetworkNode --> SocialGraph
    
    SocialGraph --> Followers
    Followers --> IncomingSignals
    IncomingSignals --> GetSignals
    GetSignals --> CandleSignalReceive
    CandleSignalReceive --> TradingSystem
    
    SocialEntity --> SocialGraph
```

This diagram illustrates how trading signals flow from a Trading System through the P2P network to followers, and how incoming signals are received and processed.

Sources: [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:21-97](), [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js:20-63](), [Projects/Network/SA/Modules/HttpNetworkClient.js:45-78]()

### Signal Components

Trading signals contain the following information:

| Component | Description |
|-----------|-------------|
| uniqueId | Unique identifier for the signal |
| timestamp | Time when the signal was generated |
| source.tradingSystem.node.type | Type of node that generated the signal |
| source.tradingSystem.node.formula.value | Value of the formula that triggered the signal |
| source.tradingSystem.node.context | Context information for the signal |
| source.tradingSystem.node.candle | Candle data at the time of signal generation |
| signalDefinition.id | ID of the signal definition |
| signalDefinition.type | Type of signal being broadcast |

Sources: [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:56-83]()

### Signal Broadcasting

Trading signals are broadcast through the following process:

1. A trading event occurs in a Trading Stage (trigger, open, close, etc.)
2. The `broadcastSignal` function is called with the event node
3. The signal is created with a unique ID, timestamp, and event data
4. The signal is sent to the P2P network through the Trading Signals network service
5. The signal is stored in the Open Storage for retrieval by followers

Sources: [Projects/Trading-Signals/TS/Modules/OutgoingTradingSignals.js:21-97](), [Projects/Trading-Signals/TS/Modules/OutgoingCandleSignals.js:21-44]()

### Signal Reception

Trading signals are received through the following process:

1. The P2P network delivers signals to nodes with relevant subscriptions
2. Incoming signals are stored in the `incomingCandleSignals` module
3. Trading Systems request signals with `getAllSignals` during condition evaluation
4. Signals are filtered by candle time and signal definition ID
5. Signals are used in trading decisions according to user-defined conditions

Sources: [Projects/Trading-Signals/TS/Modules/IncomingTradingSignals.js:20-63](), [Projects/Trading-Signals/TS/Modules/IncomingCandleSignals.js:28-57]()

## Integration with Social Trading

Trading Systems integrate with Superalgos' Social Trading functionality, allowing traders to share and follow strategies.

### Social Trading Integration Architecture

```mermaid
graph TD
    subgraph "Trading System Components"
        TradingSystem["Trading System"]
        TradingSignals["Trading Signals"]
    end
    
    subgraph "Network Components"
        P2PNetwork["P2P Network"]
        HTTPNetworkClient["HttpNetworkClient"]
        SocialGraphService["socialGraphNetworkServiceClient"]
    end
    
    subgraph "Social Components"
        SocialPersona["Social Persona"]
        SocialTradingBot["Social Trading Bot"]
        AvailableStorage["Available Storage"]
        SigningAccount["Signing Account"]
    end
    
    subgraph "User Interface"
        VueUI["Social Trading Vue UI"]
        PostList["PostList Component"]
        FollowPanel["Follow Panel"]
        PostButtonBar["Post Button Bar"]
    end
    
    subgraph "Storage Components"
        OpenStorage["Open Storage"]
        Github["Github Storage"]
    end
    
    TradingSystem --> TradingSignals
    TradingSignals --> P2PNetwork
    P2PNetwork --> HTTPNetworkClient
    HTTPNetworkClient --> SocialGraphService
    
    SocialGraphService --> SocialPersona
    SocialGraphService --> SocialTradingBot
    
    SocialPersona --> AvailableStorage
    SocialTradingBot --> AvailableStorage
    SocialPersona --> SigningAccount
    SocialTradingBot --> SigningAccount
    
    AvailableStorage --> OpenStorage
    OpenStorage --> Github
    
    SocialGraphService --> VueUI
    VueUI --> PostList
    VueUI --> FollowPanel
    PostList --> PostButtonBar
```

This diagram shows how Trading Systems integrate with Social Trading through the P2P network, social entities, and user interface components.

Sources: [Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js:40-105](), [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js:11-132]()

### Social Entities

Trading Systems interact with social trading through two types of social entities:

1. **Social Personas**: Represent individual traders who can share signals and follow others
2. **Social Trading Bots**: Represent automated trading bots that can generate and share signals

Each social entity has:
- A unique identifier
- A user-friendly handle
- Storage containers for signals and posts
- Signing accounts for authentication

Sources: [Projects/Social-Trading/SA/Function-Libraries/SocialEntitiesProfile.js:11-132](), [Projects/Social-Trading/SA/Function-Libraries/UserProfile.js:139-217]()

### Social Trading UI

The Social Trading interface provides a social media-like experience for trading signals:

- Trading signals appear as posts in a feed
- Users can follow other traders to see their signals
- Interactions include comments, likes, reposts, and emoji reactions
- Profiles show trader information and performance

Sources: [Social-Trading/Vue-UI/src/views/SocialTradingView.vue:1-109](), [Social-Trading/Vue-UI/src/components/PostComponents/PostList.vue:1-54](), [Social-Trading/Vue-UI/src/components/PostComponents/PostButtonBar.vue:1-45]()

### Signal Sharing Process

When a Trading System shares signals with followers:

1. The Trading System generates signals during trading operations
2. Signals are broadcast to the P2P network through the Trading Signals network service
3. The P2P network delivers signals to nodes with subscriptions to the trader
4. Signals are stored in the social entity's storage container
5. Followers receive the signals and can view them in their social trading interface
6. Signals can be used in followers' own Trading Systems as input for decisions

Sources: [Projects/Social-Trading/SA/Modules/SocialGraphNetworkServiceClient.js:129-200](), [Projects/Social-Trading/SA/Function-Libraries/PostsStorage.js:11-32]()

## Configuration and Usage

Trading Systems are configured through a hierarchical structure of nodes in the Superalgos platform.

### Basic Structure

A Trading System typically includes:

1. A root Trading System node
2. Multiple Trading Strategies
3. Trading Stages for each strategy (Trigger, Open, Manage, Close)
4. Conditions for each stage
5. Formulas for calculations
6. Signal definitions for broadcasting and receiving

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:59-118]()

### Conditions and Formulas

Trading decisions are based on:

- **Conditions**: Boolean expressions that evaluate to true or false
- **Formulas**: Calculations that produce values used in trading decisions

Both can access:
- Chart data (candles, indicators, etc.)
- Exchange data (accounts, balances, etc.)
- Market data (order books, tickers, etc.)
- Trading signals from other traders

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:285-394]()

### Example Trading System Structure

```mermaid
graph TD
    TS["Trading System"] --> TS1["Trading Strategy 1"]
    TS --> TS2["Trading Strategy 2"]
    
    TS1 --> TriggerStage1["Trigger Stage"]
    TS1 --> OpenStage1["Open Stage"]
    TS1 --> ManageStage1["Manage Stage"]
    TS1 --> CloseStage1["Close Stage"]
    
    TriggerStage1 --> TriggerOn["Trigger On Event"]
    TriggerStage1 --> TriggerOff["Trigger Off Event"]
    TriggerStage1 --> TakePosition["Take Position Event"]
    
    TriggerOn --> Situation1["Situation 1"]
    TriggerOn --> Situation2["Situation 2"]
    
    Situation1 --> Condition1["Condition 1"]
    Situation1 --> Condition2["Condition 2"]
    
    OpenStage1 --> OpenExecution["Open Execution"]
    OpenExecution --> Algorithm1["Execution Algorithm"]
    
    Algorithm1 --> MarketBuy["Market Buy Orders"]
    Algorithm1 --> LimitBuy["Limit Buy Orders"]
    
    ManageStage1 --> ManagedStopLoss["Managed Stop Loss"]
    ManageStage1 --> ManagedTakeProfit["Managed Take Profit"]
    
    ManagedStopLoss --> Phase1["Phase 1"]
    ManagedStopLoss --> Phase2["Phase 2"]
    
    CloseStage1 --> CloseExecution["Close Execution"]
```

This diagram illustrates the structure of a typical Trading System, showing the hierarchy of nodes from the root Trading System down to individual conditions and orders.

Sources: [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingSystem.js:134-190](), [Projects/Algorithmic-Trading/TS/Bot-Modules/Trading-Bot/Low-Frequency-Trading/TradingStages.js:124-135]()

## Conclusion

Trading Systems in Superalgos provide a comprehensive framework for automated trading, from strategy definition to execution and social sharing. Through the structured approach of Trading Stages, the flexible order execution system, and the integration with Social Trading, users can create sophisticated trading strategies and share them with the community.

The modular design allows for:
- Systematic strategy development
- Precise order execution
- Real-time signal sharing
- Social interaction among traders
- Community-driven strategy improvement

Trading Systems form a core part of the Superalgos platform, connecting algorithmic trading capabilities with social features to create a collaborative trading ecosystem.

---


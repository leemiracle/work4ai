<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/zipline · page 4 Execution System · fetched 2026-11-19 -->

# Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/finance/test_commissions.py](tests/finance/test_commissions.py)
- [tests/finance/test_slippage.py](tests/finance/test_slippage.py)
- [tests/test_blotter.py](tests/test_blotter.py)
- [zipline/finance/commission.py](zipline/finance/commission.py)
- [zipline/finance/slippage.py](zipline/finance/slippage.py)

</details>



The Execution System in Zipline simulates how trading orders are executed in the market, modeling the real-world friction of trading such as price impact (slippage) and transaction costs (commissions). It forms a critical component for creating realistic backtests by ensuring that simulated trades accurately reflect the challenges of real market execution. For information about how orders are managed, see [Blotter and Order Management](#4.1).

## Overview

In any trading system, orders don't simply execute at the exact price you observe when making a decision. The Execution System models this reality by:

1. Determining realistic fill prices based on market conditions (slippage)
2. Calculating transaction costs for each trade (commissions)
3. Managing the state of orders as they progress through their lifecycle

```mermaid
flowchart TB
    subgraph "Order Creation"
        Algo["TradingAlgorithm"]
        Order["Order"]
    end

    subgraph "Execution System"
        Blotter["SimulationBlotter"]
        Slippage["SlippageModel"]
        Commission["CommissionModel"]
        Transaction["Transaction"]
    end

    subgraph "Market Data"
        BarData["BarData"]
    end

    Algo -->|"Creates orders"| Order
    Order -->|"Managed by"| Blotter
    Blotter -->|"Applies"| Slippage
    Blotter -->|"Applies"| Commission
    BarData -->|"Provides market context"| Slippage
    Slippage -->|"Produces"| Transaction
    Transaction -->|"Incurs"| Commission
```

Sources: [zipline/finance/slippage.py:83-215](), [zipline/finance/commission.py:33-73]()

## Order Execution Flow

When an algorithm submits an order, it doesn't immediately execute. Instead, it goes through a series of steps:

1. The algorithm creates an order through API calls
2. The order is placed in the blotter's open orders list
3. On each bar (e.g., minute), the blotter processes open orders:
   - Determines how much of the order can be filled based on market conditions
   - Calculates the fill price using slippage models
   - Creates transactions for the filled portion
   - Calculates commission costs using commission models
4. The resulting transactions are returned to update the algorithm's portfolio and positions

```mermaid
sequenceDiagram
    participant Algorithm as "TradingAlgorithm"
    participant Blotter as "SimulationBlotter"
    participant SlippageModel as "SlippageModel"
    participant CommissionModel as "CommissionModel"
    
    Algorithm->>Blotter: order(asset, amount, style)
    Note over Blotter: Adds order to open_orders
    
    loop For each bar
        Algorithm->>Blotter: get_transactions(bar_data)
        Blotter->>SlippageModel: simulate(bar_data, asset, orders)
        SlippageModel->>SlippageModel: process_order(data, order)
        SlippageModel-->>Blotter: Return execution price and volume
        
        Blotter->>Blotter: Create transaction
        Blotter->>CommissionModel: calculate(order, transaction)
        CommissionModel-->>Blotter: Return commission cost
        
        Blotter-->>Algorithm: Return transactions, commissions
    end
```

Sources: [tests/test_blotter.py:106-190](), [zipline/finance/slippage.py:164-211]()

## Slippage Models

Slippage models simulate the difference between the expected execution price and the actual fill price, which occurs due to market impact, bid-ask spread, and other factors.

### SlippageModel Hierarchy

Zipline provides several built-in slippage models for different simulation needs:

```mermaid
classDiagram
    class SlippageModel {
        <<abstract>>
        +allowed_asset_types
        +volume_for_bar
        +process_order()* 
        +simulate()
    }
    
    class NoSlippage {
        +process_order()
    }
    
    class EquitySlippageModel {
        +allowed_asset_types = (Equity)
    }
    
    class FutureSlippageModel {
        +allowed_asset_types = (Future)
    }
    
    class VolumeShareSlippage {
        +volume_limit
        +price_impact
        +process_order()
    }
    
    class FixedSlippage {
        +spread
        +process_order()
    }
    
    class FixedBasisPointsSlippage {
        +basis_points
        +volume_limit
        +process_order()
    }
    
    class MarketImpactBase {
        <<abstract>>
        +get_txn_volume()*
        +get_simulated_impact()*
        +process_order()
    }
    
    class VolatilityVolumeShare {
        +volume_limit
        +get_simulated_impact()
        +get_txn_volume()
    }
    
    SlippageModel <|-- NoSlippage
    SlippageModel <|-- EquitySlippageModel
    SlippageModel <|-- FutureSlippageModel
    SlippageModel <|-- VolumeShareSlippage
    SlippageModel <|-- FixedSlippage
    SlippageModel <|-- FixedBasisPointsSlippage
    SlippageModel <|-- MarketImpactBase
    MarketImpactBase <|-- VolatilityVolumeShare
```

Sources: [zipline/finance/slippage.py:83-567]()

### Key Slippage Models

#### VolumeShareSlippage
Models slippage as a quadratic function of the order size relative to market volume. Orders to buy will be filled at a price higher than the current price, while orders to sell will be filled at a price lower than the current price.

```
price_impact = price * volume_share^2 * price_impact_constant
```

Where `volume_share` is the percentage of bar volume being filled, capped by `volume_limit`.

#### FixedSlippage
Applies a fixed price difference from the current price for all orders.

#### FixedBasisPointsSlippage
Models slippage as a fixed percentage of price, with a volume limit.

#### VolatilityVolumeShare
Specifically for futures, models slippage based on market impact, which considers both market volatility and order size relative to volume.

Sources: [zipline/finance/slippage.py:247-290](), [zipline/finance/slippage.py:341-374](), [zipline/finance/slippage.py:602-676](), [zipline/finance/slippage.py:524-599]()

## Commission Models

Commission models calculate the transaction costs associated with executing trades. Different brokers and asset classes have different commission structures.

### CommissionModel Hierarchy

```mermaid
classDiagram
    class CommissionModel {
        <<abstract>>
        +allowed_asset_types
        +calculate()*
    }
    
    class NoCommission {
        +calculate()
    }
    
    class EquityCommissionModel {
        +allowed_asset_types = (Equity)
    }
    
    class FutureCommissionModel {
        +allowed_asset_types = (Future)
    }
    
    class PerShare {
        +cost_per_share
        +min_trade_cost
        +calculate()
    }
    
    class PerContract {
        +cost_per_contract
        +exchange_fee
        +min_trade_cost
        +calculate()
    }
    
    class PerTrade {
        +cost
        +calculate()
    }
    
    class PerFutureTrade {
        +cost_per_trade
    }
    
    class PerDollar {
        +cost_per_dollar
        +calculate()
    }
    
    CommissionModel <|-- NoCommission
    CommissionModel <|-- EquityCommissionModel
    CommissionModel <|-- FutureCommissionModel
    EquityCommissionModel <|-- PerShare
    EquityCommissionModel <|-- PerDollar
    FutureCommissionModel <|-- PerContract
    CommissionModel <|-- PerTrade
    PerContract <|-- PerFutureTrade
```

Sources: [zipline/finance/commission.py:33-382]()

### Key Commission Models

#### PerShare
Calculates commission based on the number of shares traded, with an optional minimum cost per trade.

#### PerTrade
Applies a fixed commission per trade, regardless of size.

#### PerContract
For futures, calculates commission based on the number of contracts traded, plus an exchange fee.

#### PerDollar
Calculates commission as a percentage of the total dollar value of the trade.

Sources: [zipline/finance/commission.py:144-187](), [zipline/finance/commission.py:280-319](), [zipline/finance/commission.py:190-277](), [zipline/finance/commission.py:355-382]()

## Blotter

The blotter is responsible for tracking orders and simulating their execution. It maintains the state of all orders and applies the appropriate slippage and commission models to generate transactions.

```mermaid
flowchart LR
    subgraph "Blotter"
        OpenOrders["open_orders (dict)"]
        OrdersDict["orders (dict)"]
        NewOrders["new_orders (list)"]
        SlippageModels["slippage_models (dict)"]
        CommissionModels["commission_models (dict)"]
    end
    
    subgraph "Order Management"
        Order["Order creation"]
        Cancel["Order cancellation"]
        Get["Get transactions"]
        Prune["Prune orders"]
    end
    
    Order -->|"Updates"| OpenOrders
    Order -->|"Updates"| OrdersDict
    Order -->|"Updates"| NewOrders
    Cancel -->|"Updates"| OpenOrders
    Cancel -->|"Updates"| OrdersDict
    Get -->|"Uses"| SlippageModels
    Get -->|"Uses"| CommissionModels
    Get -->|"Reads"| OpenOrders
    Prune -->|"Updates"| OpenOrders
```

Sources: [tests/test_blotter.py:110-190]()

### Order Processing

When the `get_transactions` method is called on the blotter, it:

1. Retrieves all open orders for each asset
2. Applies the appropriate slippage model based on asset type (equity or future)
3. Creates transactions for filled portions of orders
4. Calculates commissions for each transaction
5. Updates order state (filled amounts, commission paid)
6. Returns the created transactions, calculated commissions, and closed orders

This process happens on each bar during the simulation.

### Slippage and Commission Model Selection

The blotter maintains separate slippage and commission models for different asset types:

```python
# Default model mapping in SimulationBlotter
self.slippage_models = {
    Equity: VolumeShareSlippage(),
    Future: VolatilityVolumeShare(volume_limit=DEFAULT_FUTURE_VOLUME_SLIPPAGE_BAR_LIMIT)
}

self.commission_models = {
    Equity: PerShare(),
    Future: PerContract()
}
```

When processing an order, the blotter selects the appropriate model based on the asset type of the order.

Sources: [tests/test_blotter.py:365-412]()

## Custom Execution Models

Zipline allows users to create custom slippage and commission models by subclassing the base models.

### Creating a Custom Slippage Model

To create a custom slippage model, subclass `SlippageModel` and implement the `process_order` method:

```python
class MySlippageModel(SlippageModel):
    def process_order(self, data, order):
        # Custom logic to determine fill price and quantity
        # Return (price, amount) tuple
        return price, amount
```

### Creating a Custom Commission Model

To create a custom commission model, subclass `CommissionModel` and implement the `calculate` method:

```python
class MyCommissionModel(CommissionModel):
    def calculate(self, order, transaction):
        # Custom logic to calculate commission
        # Return commission amount as a float
        return commission_amount
```

Sources: [zipline/finance/slippage.py:83-162](), [zipline/finance/commission.py:33-73]()

## Asset-Type Compatibility

Both slippage and commission models specify which asset types they're compatible with through the `allowed_asset_types` class attribute:

```python
# Base model supports all asset types
SlippageModel.allowed_asset_types = (Equity, Future)

# Specialized models
EquitySlippageModel.allowed_asset_types = (Equity,)
FutureSlippageModel.allowed_asset_types = (Future,)
```

This ensures that appropriate models are used for each asset type.

Sources: [zipline/finance/slippage.py:114-116](), [zipline/finance/commission.py:46]()

## Conclusion

The Execution System in Zipline provides a realistic simulation of order execution by modeling slippage and commission costs. By understanding and configuring these components, users can create more accurate backtests that account for the practical limitations of real-world trading.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo bbfamily/abu · page 5 Order Management and Execution · fetched 2026-11-12 -->

# Order Management and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyBreak.py](abupy/FactorBuyBu/ABuFactorBuyBreak.py)
- [abupy/FactorSellBu/ABuFactorSellBreak.py](abupy/FactorSellBu/ABuFactorSellBreak.py)
- [abupy/FactorSellBu/__init__.py](abupy/FactorSellBu/__init__.py)
- [abupy/RomDataBu/futures_gb.csv](abupy/RomDataBu/futures_gb.csv)
- [abupy/TradeBu/ABuOrder.py](abupy/TradeBu/ABuOrder.py)
- [abupy/TradeBu/ABuTradeExecute.py](abupy/TradeBu/ABuTradeExecute.py)

</details>



This document describes the order management and execution systems in the Abu Quantitative Trading System. It explains how orders are created, managed, and executed within the quantitative trading framework, as well as how the system handles different market types and position sizing. For details on strategy implementation that generates trading signals, see [Trading Strategy Framework](#4).

## System Overview

The order management and execution system is responsible for:
- Creating and tracking trading orders based on signals from buy/sell factors
- Managing order lifecycle from creation to execution
- Handling market-specific trading requirements
- Converting orders into actions for capital management
- Calculating trade profits and performance metrics

```mermaid
flowchart TB
    subgraph "Order Lifecycle"
        BuySignal["Buy Signal\nfrom Factor"] --> |"fit_buy_order()"|BuyOrder["Buy Order\nCreated"]
        BuyOrder --> |"Held until\nsell signal"|ActiveOrder["Active Order\n(sell_type='keep')"]
        ActiveOrder --> |"fit_sell_order()"|SellOrder["Sell Order\nExecuted"]
    end

    subgraph "Order Processing"
        Orders["AbuOrder\nCollection"] --> |"make_orders_pd()"|OrdersPD["Orders DataFrame"]
        OrdersPD --> |"transform_action()"|ActionPD["Action Timeline"]
        ActionPD --> |"apply_action_to_capital()"|Capital["Capital Management"]
    end

    BuySignal -.-> |"Generates"|Orders
    SellOrder -.-> |"Updates"|Orders
```

Sources: [abupy/TradeBu/ABuOrder.py:40-232](), [abupy/TradeBu/ABuTradeExecute.py:24-41]()

## Order Management

The order management system is centered around the `AbuOrder` class, which represents a complete trading order with both buy and sell information.

### Order Structure

The `AbuOrder` class maintains all the information about a trading order through its lifecycle:

```mermaid
classDiagram
    class AbuOrder {
        order_deal: bool
        buy_symbol: str
        buy_date: int
        buy_factor: str
        buy_factor_class: str
        buy_price: float
        buy_cnt: float
        buy_pos: str
        buy_type_str: str
        expect_direction: int
        sell_date: int
        sell_type: str
        keep_days: int
        sell_price: float
        sell_type_extra: str
        ml_features: object
        fit_buy_order()
        fit_sell_order()
    }
```

Key attributes:
- `order_deal`: Indicates if the order is active
- `buy_symbol`: Trading symbol
- `buy_date`: Date of purchase
- `buy_price`: Purchase price
- `buy_cnt`: Quantity purchased
- `sell_date`: Date of sale
- `sell_price`: Sale price
- `sell_type`: Order status ('keep', 'win', or 'loss')

Sources: [abupy/TradeBu/ABuOrder.py:40-48]()

### Order Creation Process

When a buy factor identifies a trading opportunity, it creates an order through the following process:

```mermaid
sequenceDiagram
    participant BF as Buy Factor
    participant AO as AbuOrder
    participant SC as Slippage Class
    participant PC as Position Class
    participant MM as Market Module

    BF->>AO: fit_buy_order(day_ind, factor_object)
    AO->>SC: fact = slippage_class(kl_pd_buy, factor_name)
    SC->>AO: bp = fact.fit()
    
    alt bp < np.inf
        AO->>PC: position = position_class(...)
        PC->>AO: bc = position.fit_position(factor_object)
        
        alt Valid position size
            AO->>MM: Get minimum trading unit
            MM->>AO: Return min_cnt
            AO->>AO: Adjust buy_cnt to market rules
            
            alt buy_cnt >= min_cnt
                AO->>AO: Set order attributes
                AO->>AO: order_deal = True
            end
        end
    end
```

Sources: [abupy/TradeBu/ABuOrder.py:53-181]()

### Market-Specific Rules

The system handles different markets with specific trading rules:

| Market | Minimum Trading Unit | Adjustment Method |
|--------|---------------------|-------------------|
| US Stock | 1 share | No adjustment needed |
| Cryptocurrency | 0.01 unit | Round to 3 decimal places |
| China A-Shares | 100 shares/lot | Round down to nearest lot |
| Hong Kong | Variable by stock | Query from AbuHkUnit and round down |
| China Futures | Variable by contract | Query from AbuFuturesCn and round down |
| US Options | 100 shares/contract | Round down to nearest contract |
| Global Futures | Variable by contract | Query from AbuFuturesGB and round down |

Sources: [abupy/TradeBu/ABuOrder.py:101-140](), [abupy/RomDataBu/futures_gb.csv:1-21]()

### Order Completion

When a sell factor identifies a selling opportunity, it updates the order with sell information:

```mermaid
sequenceDiagram
    participant SF as Sell Factor
    participant AO as AbuOrder
    participant SC as Slippage Class

    SF->>AO: fit_sell_order(day_ind, factor_object)
    
    alt sell_type == 'keep'
        AO->>SF: make_sell_order(order, day_ind)
        
        alt make_sell_order returns True
            AO->>SC: slippage_class(kl_pd_sell, factor_name)
            SC->>AO: sell_price = fact.fit()
            
            alt sell_price != -np.inf
                AO->>AO: Set sell_price, sell_type_extra
                AO->>AO: Determine sell_type (win/loss)
                AO->>AO: Set sell_date
            end
        end
    end
```

Sources: [abupy/TradeBu/ABuOrder.py:182-219]()

## Order Execution

The order execution system processes completed orders and applies them to capital management:

### Order to DataFrame Conversion

The `make_orders_pd` function converts a collection of `AbuOrder` objects into a pandas DataFrame for easier analysis:

```mermaid
flowchart LR
    Orders["AbuOrder\nCollection"] --> OrdersPD["Orders DataFrame\nColumns: buy_date, buy_price,\nbuy_cnt, sell_date, sell_price,\nsell_type, profit, result"]
```

Key added columns:
- `profit`: Calculated profit for each order
- `result`: Indicates win (1), loss (-1), or ongoing (0)

Sources: [abupy/TradeBu/ABuTradeExecute.py:43-97]()

### Action Timeline Creation

The `transform_action` function converts order information into a chronological sequence of buy and sell actions:

```mermaid
flowchart TB
    OrdersPD["Orders DataFrame"] --> |"Extract buy actions"|BuyActions["Buy Actions"]
    OrdersPD --> |"Extract sell actions"|SellActions["Sell Actions"]
    BuyActions --> |"Concatenate"|ActionPD["Action Timeline\nColumns: Date, Price, Cnt,\nsymbol, Direction, action"]
    SellActions --> |"Concatenate"|ActionPD
    ActionPD --> |"Sort by Date and action"|SortedActionPD["Sorted Action Timeline"]
```

This timeline represents the exact sequence of trading activities in chronological order.

Sources: [abupy/TradeBu/ABuTradeExecute.py:100-138]()

### Capital Application

The `apply_action_to_capital` function applies the action timeline to a capital management object:

```mermaid
flowchart TB
    ActionPD["Action Timeline"] --> |"apply_init_kl()"|CapitalInit["Initialize Capital\nHoldings Columns"]
    CapitalInit --> |"apply_action()"|DealActions["Apply Each Action\nwith Deal Flag"]
    DealActions --> |"apply_kl()"|UpdatedCapital["Updated Capital\nTime Series"]
    UpdatedCapital --> |"Calculate"|FinalCapital["Final Capital with\nstocks_blance and\ncapital_blance columns"]
```

This process:
1. Initializes capital holdings for each symbol
2. Processes each buy/sell action to update capital
3. Updates the capital time series with current holdings values
4. Calculates total portfolio value (cash + securities)

Sources: [abupy/TradeBu/ABuTradeExecute.py:141-178]()

## Integration with Trading Strategies

The order management and execution system integrates with the buy and sell factors to create a complete trading system:

```mermaid
flowchart TB
    subgraph "Buy Factors"
        BuyBreak["AbuFactorBuyBreak"]
        DoubleMaBuy["AbuDoubleMaBuy"]
        OtherBuy["Other Buy Factors"]
    end

    subgraph "Order Management"
        BuyOrder["fit_buy_order()"]
        SellOrder["fit_sell_order()"]
        OrderCollection["AbuOrder Collection"]
    end

    subgraph "Sell Factors"
        SellBreak["AbuFactorSellBreak"]
        NDay["AbuFactorSellNDay"]
        OtherSell["Other Sell Factors"]
    end

    subgraph "Execution"
        make_orders_pd["make_orders_pd()"]
        transform_action["transform_action()"]
        apply_to_capital["apply_action_to_capital()"]
    end

    BuyBreak --> |"Creates"|BuyOrder
    DoubleMaBuy --> |"Creates"|BuyOrder
    OtherBuy --> |"Creates"|BuyOrder
    
    BuyOrder --> OrderCollection
    
    SellBreak --> |"Updates"|SellOrder
    NDay --> |"Updates"|SellOrder
    OtherSell --> |"Updates"|SellOrder
    
    SellOrder --> OrderCollection
    
    OrderCollection --> make_orders_pd
    make_orders_pd --> transform_action
    transform_action --> apply_to_capital
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBreak.py:17-42](), [abupy/FactorSellBu/ABuFactorSellBreak.py:16-41](), [abupy/FactorSellBu/__init__.py:1-25]()

## Simple Profit Calculation

For quick analysis, the system provides a simple profit calculation function that doesn't consider transaction fees:

```python
def calc_simple_profit(orders, kl_pd):
    all_profit = 0
    now_price = kl_pd[-1:].close
    for order in orders:
        if order.sell_type == 'keep':
            # For orders not yet sold, use current price
            all_profit += (now_price - order.buy_price) * order.buy_cnt * order.expect_direction
        else:
            # For completed orders, use sell price
            all_profit += (order.sell_price - order.buy_price) * order.buy_cnt * order.expect_direction
    return all_profit
```

This calculation handles both completed orders and orders still active in the portfolio.

Sources: [abupy/TradeBu/ABuTradeExecute.py:24-40]()

## Summary

The Order Management and Execution system in Abu provides a complete framework for:

1. Creating orders based on buy signals
2. Updating orders based on sell signals
3. Handling market-specific trading rules
4. Converting orders into a chronological action timeline
5. Applying actions to capital management
6. Calculating profits and performance metrics

This system serves as the bridge between trading strategy signals and portfolio management, ensuring that trading decisions are properly executed according to market rules and capital constraints.

---


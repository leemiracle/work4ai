<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 8 Usage Examples · fetched 2026-11-12 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/usage.md](docs/usage.md)

</details>



This page provides practical examples of using the easytrader library for common trading scenarios. It demonstrates how to initialize different trader types, connect to trading platforms, and perform various trading operations. For installation and setup information, see [Installation and Setup](#2), and for in-depth API documentation, see [Core API](#3).

## Basic Usage Flow

Before diving into specific examples, let's understand the typical workflow when using easytrader:

```mermaid
flowchart TD
    A["Initialize Trader"] --> B["Connect/Login"]
    B --> C["Perform Trading Operations"]
    C --> D["Refresh Data"]
    D --> C
    C --> E["Exit"]
    
    subgraph "Initialize Trader"
        A1["Choose broker type"]
        A2["Create trader instance"]
    end
    
    subgraph "Connect/Login"
        B1["Configure credentials"]
        B2["Connect to client/API"]
    end
    
    subgraph "Trading Operations"
        C1["Check balance"]
        C2["Get positions"]
        C3["Buy/Sell"]
        C4["Cancel orders"]
        C5["Check orders/trades"]
    end
```

Sources: [docs/usage.md:1-25](), [docs/usage.md:52-125](), [docs/usage.md:126-292]()

## Initializing Different Trader Types

easytrader supports various brokers and platforms. Here are examples of how to initialize different trader types:

```mermaid
classDiagram
    class "easytrader.api" {
        +use(broker_type)
    }
    
    class "Trader" {
        +balance
        +position
        +buy()
        +sell()
        +cancel_entrust()
        +refresh()
        +exit()
    }
    
    class "Client Traders" {
        +connect()
        +prepare()
    }
    
    class "Web Traders" {
        +login()
    }
    
    "easytrader.api" --> "Trader" : creates
    "Trader" <|-- "Client Traders"
    "Trader" <|-- "Web Traders"
    
    "Client Traders" <|-- "universal_client"
    "Client Traders" <|-- "ths"
    "Client Traders" <|-- "gj_client"
    "Client Traders" <|-- "ht_client"
    "Client Traders" <|-- "htzq_client"
    
    "Web Traders" <|-- "xq"
```

Sources: [docs/usage.md:5-50](), [docs/index.md:16-24]()

### Universal Tonghuashun Client

Universal client is the default version of Tonghuashun client that supports multiple brokers:

```python
import easytrader

# Initialize the universal client
user = easytrader.use('universal_client')

# For the first usage, manual login is required
# After first login with "save password" checked, you can use prepare
user.prepare(user='account_name', password='any_text')

# Connect to the client
user.connect(r'path_to_xiadan.exe')  # e.g., r'C:\tonghuashun\xiadan.exe'
```

Sources: [docs/usage.md:11-17](), [docs/usage.md:66-69]()

### Broker-Specific Tonghuashun Client

For broker-specific Tonghuashun clients:

```python
# Initialize the THS broker-specific client
user = easytrader.use('ths')

# Connect to client after manual login
user.connect(r'path_to_xiadan.exe')  # e.g., r'C:\broker_ths\xiadan.exe'
```

Sources: [docs/usage.md:20-25](), [docs/usage.md:55-62]()

### Other Broker Clients

```python
# Guojin client
user = easytrader.use('gj_client')
user.prepare(user='account_name', password='password')

# Haitong client
user = easytrader.use('htzq_client')
user.prepare(user='account_name', password='password')

# Huatai client
user = easytrader.use('ht_client')
user.prepare(user='account_name', password='password', comm_password='communication_password')
```

Sources: [docs/usage.md:34-50](), [docs/usage.md:74-113]()

### Xueqiu (Web Platform)

```python
# Initialize Xueqiu trader
user = easytrader.use('xq')

# Login method 1: Using function parameters
user.prepare(cookies='xueqiu_cookies', portfolio_code='ZH123456', portfolio_market='cn')

# Login method 2: Using configuration file
user.prepare('/path/to/xueqiu_config.json')
```

Sources: [docs/usage.md:28-32](), [docs/usage.md:117-124]()

## Common Trading Operations

After initializing and connecting to a trader, you can perform various trading operations.

### Checking Account Balance

```python
# Get account balance
balance_info = user.balance

# Example output:
# [{'参考市值': 21642.0,
#   '可用资金': 28494.21,
#   '币种': '0',
#   '总资产': 50136.21,
#   '股份参考盈亏': -90.21,
#   '资金余额': 28494.21,
#   '资金帐号': 'xxx'}]
```

Sources: [docs/usage.md:134-146]()

### Checking Positions

```python
# Get current positions
positions = user.position

# Example output:
# [{'买入冻结': 0,
#   '交易市场': '沪A',
#   '卖出冻结': '0',
#   '参考市价': 4.71,
#   '参考市值': 10362.0,
#   '参考成本价': 4.672,
#   '参考盈亏': 82.79,
#   '当前持仓': 2200,
#   '盈亏比例(%)': '0.81%',
#   '股东代码': 'xxx',
#   '股份余额': 2200,
#   '股份可用': 2200,
#   '证券代码': '601398',
#   '证券名称': '工商银行'}]
```

Sources: [docs/usage.md:149-169]()

### Buying Stocks

```python
# Buy 100 shares of stock with code 162411 at price 0.55
result = user.buy('162411', price=0.55, amount=100)

# Example output:
# {'entrust_no': 'xxxxxxxx'}
```

Sources: [docs/usage.md:171-180]()

### Selling Stocks

```python
# Sell 100 shares of stock with code 162411 at price 0.55
result = user.sell('162411', price=0.55, amount=100)

# Example output:
# {'entrust_no': 'xxxxxxxx'}
```

Sources: [docs/usage.md:182-189]()

### Canceling Orders

```python
# Cancel an order using the entrust_no returned by buy/sell
result = user.cancel_entrust('entrust_no')

# Example output:
# {'message': 'success'}
```

Sources: [docs/usage.md:192-199]()

### Checking Today's Trades

```python
# Get today's completed trades
trades = user.today_trades

# Example output:
# [{'买卖标志': '买入',
#   '交易市场': '深A',
#   '委托序号': '12345',
#   '成交价格': 0.626,
#   '成交数量': 100,
#   '成交日期': '20170313',
#   '成交时间': '09:50:30',
#   '成交金额': 62.60,
#   '股东代码': 'xxx',
#   '证券代码': '162411',
#   '证券名称': '华宝油气'}]
```

Sources: [docs/usage.md:201-218]()

### Checking Today's Orders

```python
# Get today's orders (both executed and pending)
entrusts = user.today_entrusts

# Example output:
# [{'买卖标志': '买入',
#   '交易市场': '深A',
#   '委托价格': 0.627,
#   '委托序号': '111111',
#   '委托数量': 100,
#   '委托日期': '20170313',
#   '委托时间': '09:50:30',
#   '成交数量': 100,
#   '撤单数量': 0,
#   '状态说明': '已成',
#   '股东代码': 'xxxxx',
#   '证券代码': '162411',
#   '证券名称': '华宝油气'}]
```

Sources: [docs/usage.md:220-252]()

### Refreshing Data

To get the latest data from the trading platform:

```python
user.refresh()
```

Sources: [docs/usage.md:273-278]()

## Advanced Features

### Automated IPO Subscription

easytrader provides a convenience function to automatically subscribe to IPO (Initial Public Offerings) for the day:

```python
# Check available IPOs for today
from easytrader.utils.stock import get_today_ipo_data
ipo_data = get_today_ipo_data()

# Example output:
# [{'stock_code': '股票代码',
#   'stock_name': '股票名称',
#   'price': 发行价,
#   'apply_code': '申购代码'}]

# Automatically subscribe to all available IPOs
user.auto_ipo()
```

Sources: [docs/usage.md:255-272]()

### Xueqiu Portfolio Weight Adjustment

For Xueqiu users, you can adjust the weight of stocks in your portfolio:

```python
# Adjust the weight of stock '000001' (Ping An Bank) to 10% in the portfolio
user.adjust_weight('000001', 10)
```

Sources: [docs/usage.md:280-286]()

### Data Extraction Strategies

Some Tonghuashun clients don't allow copying grid data via the clipboard. In this case, you can use an alternative strategy:

```mermaid
flowchart LR
    A["Default: Clipboard Strategy"] --> B["Data in Grid"]
    C["Alternative: XLS Strategy"] --> B
    
    subgraph "Grid Strategies"
        A
        C
    end
    
    B --> D["User receives data"]
```

```python
# Use XLS strategy instead of clipboard
from easytrader import grid_strategies
user.grid_strategy = grid_strategies.Xls

# Optionally set a custom temporary folder for XLS files
user.grid_strategy_instance.tmp_folder = 'C:\\custom_folder'
```

Sources: [docs/usage.md:296-324]()

### Custom Refresh Strategies

The default refresh strategy can be slow as it uses menu switching. You can speed this up by using the toolbar refresh button:

```python
# Use the toolbar refresh button instead of menu switching
from easytrader import refresh_strategies
user.refresh_strategy = refresh_strategies.Toolbar(refresh_btn_index=4)
```

Sources: [docs/usage.md:308-316]()

## Type Keys Workaround

Some clients have issues with text input. You can enable an alternative input method:

```python
# Enable type_keys for text input 
user.enable_type_keys_for_editor()
```

Sources: [docs/usage.md:127-132]()

## Cleanup: Exiting the Client

When you're done with trading, you can exit the client:

```python
# Exit the client software
user.exit()
```

Sources: [docs/usage.md:288-292]()

## Common Issues and Troubleshooting

### Debug Log Control

You can control debug log output when initializing a trader:

```python
# Disable debug logs
user = easytrader.use('universal_client', debug=False)
```

Sources: [docs/usage.md:326-332]()

### JSON Configuration File Errors

If you encounter JSON decoding errors when using configuration files:

```
JSONDecodeError: Expecting value
```

Make sure you're not using Notepad to edit JSON files. Use Notepad++ or Sublime Text instead.

Sources: [docs/usage.md:334-346]()

## Complete Usage Example

Below is a complete example showing the typical workflow with easytrader:

```python
import easytrader

# Initialize a universal client
user = easytrader.use('universal_client')

# Connect to the client (after manual login for first time)
user.prepare(user='account_name', password='any_text')
user.connect(r'C:\tonghuashun\xiadan.exe')

# Check account balance and positions
print("Balance:", user.balance)
print("Positions:", user.position)

# Buy and sell operations
result = user.buy('162411', price=0.55, amount=100)
print("Buy result:", result)

result = user.sell('162411', price=0.57, amount=100)
print("Sell result:", result)

# Check orders and trades
print("Today's orders:", user.today_entrusts)
print("Today's trades:", user.today_trades)

# Refresh data to get the latest information
user.refresh()

# Exit when done
user.exit()
```

Sources: [docs/usage.md:1-292]()

---


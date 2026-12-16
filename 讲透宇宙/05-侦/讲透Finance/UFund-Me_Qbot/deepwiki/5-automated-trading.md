<!-- source: DeepWiki mcp.deepwiki.com · repo UFund-Me/Qbot · page 5 Automated Trading · fetched 2026-11-12 -->

# Automated Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/run_all.sh](.github/scripts/run_all.sh)
- [.github/scripts/update_national_holiday.sh](.github/scripts/update_national_holiday.sh)
- [.github/workflows/auto-trade.yml](.github/workflows/auto-trade.yml)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [pytrader/.gitignore](pytrader/.gitignore)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [requirements.txt](requirements.txt)
- [web/css/style.css](web/css/style.css)
- [web/js/handle.js](web/js/handle.js)
- [web/src/static/logo.ico](web/src/static/logo.ico)

</details>



This document provides a technical overview of Qbot's automated trading system architecture, including signal generation, trade execution, scheduling, and notification mechanisms. For information about specific trading strategy implementations, see [Trading Strategies](4), and for details on strategy testing, see [Backtesting Interface](3.1).

## System Overview

Qbot's automated trading system enables unattended trading based on pre-defined strategies and schedules. The system consists of several key components that work together to monitor markets, generate signals, make trading decisions, and execute trades automatically.

### Automated Trading Architecture

```mermaid
flowchart TD
    subgraph "Signal Generation"
        A1["MarketDataAcquisition"]
        A2["TechnicalIndicators"]
        A3["MLAIPrediction"]
        A1 --> A2
        A1 --> A3
        A2 --> A4["SignalGeneration"]
        A3 --> A4
    end
    
    subgraph "Decision Making"
        B1["cal_fusion_result()"]
        B2["TradingDecision"]
        A4 --> B1
        B1 --> B2
    end
    
    subgraph "Execution"
        C1["OrderManagement"]
        C2["TradeExecution"]
        B2 --> C1
        C1 --> C2
    end
    
    subgraph "Notifications"
        D1["send_signal_message_screen()"]
        D2["send_signal_sounds()"]
        D3["plivo/action-sms"]
        C2 --> D1
        C2 --> D2
        C2 --> D3
    end
    
    subgraph "Scheduling"
        E1["auto-trade.yml"]
        E2["run_all.sh"]
        E3["national_holidays.csv"]
        E1 --> C1
        E2 --> E1
        E3 --> E2
    end
```

Sources: [qbot_main.py:124-313](), [.github/workflows/auto-trade.yml:1-60](), [.github/scripts/run_all.sh:1-58]()

## Signal Generation and Decision Making

Qbot generates trading signals through technical analysis indicators and machine learning predictions. It then combines these signals through a weighted fusion mechanism to make trading decisions.

### Technical Indicators

```mermaid
flowchart LR
    A["Stock Price Data"] --> B1["BIAS Calculation"]
    A --> B2["Moving Average Calculation"]
    A --> B3["KDJ Calculation"]
    A --> B4["RSI Calculation"]
    A --> B5["Bollinger Bands Calculation"]
    A --> B6["LSTM Prediction"]
    
    B1 --> C1["BIAS Signal"]
    B2 --> C2["MA Signal"]
    B3 --> C3["KDJ Signal"]
    B4 --> C4["RSI Signal"]
    B5 --> C5["BOLL Signal"]
    B6 --> C6["LSTM Signal"]
    
    C1 --> D["Signal Fusion"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    C6 --> D
    
    D --> E["Trading Decision"]
```

Qbot calculates the following technical indicators for signal generation:

| Indicator | Buy Signal | Sell Signal | Implementation | Weight |
|-----------|------------|-------------|----------------|--------|
| BIAS | BIAS1 > BIAS2 and BIAS1 > BIAS3 | BIAS1 < BIAS2 and BIAS1 < BIAS3 | [qbot_main.py:194-204]() | 0.1 |
| Moving Averages | MA5 > MA10 and MA5 > MA20 | MA5 < MA10 and MA5 < MA20 | [qbot_main.py:208-219]() | 0.1 |
| KDJ | K line crosses above D line and K < 80 | K line crosses below D line | [qbot_main.py:222-230]() | 0.2 |
| RSI | RSI > 80 | RSI < 20 | [qbot_main.py:232-239]() | 0.15 |
| Bollinger Bands | Price < Lower Band | Price > Upper Band | [qbot_main.py:242-251]() | 0.25 |
| LSTM | Current price < predicted price | Not implemented | [qbot_main.py:257-265]() | 0.1 |
| MACD | MACD line crosses above signal line | MACD line crosses below signal line | Not shown in provided code | 0.2 |

Sources: [qbot_main.py:157-265](), [qbot_main.py:79]()

### Signal Fusion Mechanism

```mermaid
flowchart LR
    subgraph "Technical Indicators"
        A1["BIAS"]
        A2["Moving Averages"]
        A3["Bollinger Bands"]
        A4["RSI"]
        A5["KDJ"]
        A6["MACD"]
        A7["LSTM Prediction"]
    end
    
    subgraph "Weighted Signals"
        B1["BIAS (0.1)"]
        B2["MA (0.1)"]
        B3["BOLL (0.25)"]
        B4["RSI (0.15)"]
        B5["KDJ (0.2)"]
        B6["MACD (0.2)"]
        B7["LSTM (0.1)"]
        A1 --> B1
        A2 --> B2
        A3 --> B3
        A4 --> B4
        A5 --> B5
        A6 --> B6
        A7 --> B7
    end
    
    subgraph "Decision"
        C1["Signal Fusion"]
        C2{"Threshold Check"}
        C3["Buy Decision"]
        C4["Sell Decision"]
        C5["Hold Decision"]
        B1 --> C1
        B2 --> C1
        B3 --> C1
        B4 --> C1
        B5 --> C1
        B6 --> C1
        B7 --> C1
        C1 --> C2
        C2 -->|"Above Buy Threshold"| C3
        C2 -->|"Above Sell Threshold"| C4
        C2 -->|"Neither"| C5
    end
```

Qbot uses a weighted approach for signal fusion, implemented in the `cal_fusion_result` function. Each strategy is assigned a weight in the `default_weights` dictionary, and the final decision is made by comparing the combined weight against a threshold.

```python
default_weights = {"BIAS": 0.1, "KDJ": 0.2, "RSI": 0.15, "BOLL": 0.25, "MACD": 0.2, "LSTM": 0.1}
```

Sources: [qbot_main.py:79](), [qbot_main.py:105-118](), [qbot_main.py:267-274]()

## Trading Execution Modes

Qbot supports two main execution modes: local execution and automated execution via GitHub Actions.

### Local Execution

In local execution mode, `qbot_main.py` continuously runs in a loop:
1. Fetches real-time stock data via Tushare API
2. Calculates technical indicators
3. Generates buy/sell signals for each indicator
4. Performs signal fusion to determine the final action
5. Executes trades based on the decision
6. Sends notifications
7. Updates visualization
8. Pauses and repeats

The main trading logic is implemented in the while loop from lines 124-313 in `qbot_main.py`.

```mermaid
sequenceDiagram
    participant Main as "qbot_main.py"
    participant API as "Tushare API"
    participant Indicators as "Technical Indicators"
    participant Fusion as "cal_fusion_result()"
    participant Execution as "Order Execution"
    participant Notify as "Notification System"
    
    loop Trading Loop
        Main->>API: Fetch real-time data
        API-->>Main: Return stock data
        Main->>Indicators: Calculate indicators (BIAS, MA, KDJ, RSI, BOLL)
        Indicators-->>Main: Return indicator signals
        Main->>Fusion: Combine signals with weights
        Fusion-->>Main: Return final decision
        alt Buy Signal
            Main->>Execution: Execute buy order
            Main->>Notify: Send buy notification
        else Sell Signal
            Main->>Execution: Execute sell order
            Main->>Notify: Send sell notification
        else Hold
            Main->>Main: No action
        end
        Main->>Main: Wait for next cycle
    end
```

Sources: [qbot_main.py:124-313]()

### Automated Execution via GitHub Actions

```mermaid
flowchart TD
    A["GitHub Repository"] --> B["auto-trade.yml Workflow"]
    B --> C["Scheduled Triggers"]
    C --> D["run_all.sh Script"]
    D --> E1["bigger_than_ema_bt.py"]
    D --> E2["boll_strategy_bt.py"]
    D --> E3["qbot_main.py"]
    E1 --> F["Trading Decisions"]
    E2 --> F
    E3 --> F
    F --> G["SMS Notification"]
    
    H["Trading Calendar"] --> C
    I["national_holidays.csv"] --> H
    J["update_national_holiday.sh"] --> I
```

For fully automated trading, Qbot leverages GitHub Actions with the following schedule:
- At minute 1 of every hour (`cron: '01 * * * *'`)
- At 9:25 AM and 1:25 PM on Monday to Friday (`cron: '25 9,13 * * 1,5'`)
- At 1:00 PM and 3:00 PM on Monday to Friday (`cron: '00 13,15 * * 1,5'`)

The system is configured to skip executions on weekends and national holidays through conditional checks in the workflow:

```yaml
- name: Not on weekend
  if: github.event.schedule != '30 5 * * 0,6'
  run: echo "This step will be skipped on weekend"
- name: Not on national holiday
  if: github.event.schedule != '30 5 * * 0,6'
  run: echo "This step will be skipped on weekend"
```

Sources: [.github/workflows/auto-trade.yml:16-44](), [.github/scripts/run_all.sh:39-43](), [.github/scripts/update_national_holiday.sh:16-37]()

## Notification System

Qbot implements a multi-channel notification system to alert users about trading signals and executed trades.

### Notification Architecture

```mermaid
flowchart TD
    A["Trading Signal"] --> B["Notification Router"]
    B --> C1["Desktop Notifications"]
    B --> C2["Sound Alerts"]
    B --> C3["SMS Notifications"]
    
    subgraph "Desktop Notifications"
        C1 --> D1["pync.notify()"]
        D1 --> E1["macOS Notification Center"]
    end
    
    subgraph "Sound Alerts"
        C2 --> D2["send_signal_sounds()"]
        D2 --> E2["OS Sound System"]
    end
    
    subgraph "SMS Notifications"
        C3 --> D3["plivo/action-sms"]
        D3 --> E3["Mobile Phone"]
    end
```

### Desktop Notifications

Desktop notifications are implemented using the `pync` library for macOS. When a trading signal is generated, a notification appears with the stock name, current price, and signal type.

```python
def send_signal_message_screen(symbol, price, type=default):
    pync.notify(
        f'{symbol}当前价格为{price}',
        title=f'Qbot - {symbol}{type}',
        open="https://ufund-me.github.io/",
        appIcon="./qbot/gui/imgs/logo.ico",
    )
```

Sources: [qbot_main.py:55-61](), [utils/push_local_sigal.py:32-38]()

### Sound Alerts

Sound alerts play when buy or sell signals are generated, providing audible notifications:

```python
def send_signal_sounds(type="buy"):
    if type == "buy":
        # if linux
        # os.system('play ./qbot/asserts/statics/sounds/alert-bells.wav')
        # if MacOs
        os.system(f"afplay {sounds_file}")
    elif type == "sell":
        os.system(f"afplay {sounds_file}")
```

Sources: [qbot_main.py:46-53](), [utils/push_local_sigal.py:23-30]()

### SMS Notifications

For automated trading via GitHub Actions, SMS notifications can be sent using the Plivo service:

```yaml
- name: 'Sending SMS Notification'
  uses: plivo/action-sms@v1
  with:
    fromPhoneNumber: ${{ secrets.FROM_NUMBER }}
    toPhoneNumber: ${{ secrets.TO_NUMBER }}
    message: '💡There has been new release to ${{ github.repository }}'
  env:
    PLIVO_AUTH_ID: ${{ secrets.PLIVO_AUTH_ID }}
    PLIVO_AUTH_TOKEN: ${{ secrets.PLIVO_AUTH_TOKEN }}
```

Sources: [.github/workflows/auto-trade.yml:51-59]()

## Configuration

Users can customize the trading system through several configuration parameters:

### Trading Parameters

Key parameters in `qbot_main.py` include:

| Parameter | Description | Default Value | Purpose |
|-----------|-------------|---------------|---------|
| `stocks_pool` | List of stocks to monitor | [{"code": "sz000063", "name": "中兴通讯", "min_threshold": "26", "max_threshold": "38"}, ...] | Defines trading universe |
| `ma_short`, `ma_mid`, `ma_long` | Moving average periods | 5, 10, 20 | Used for MA crossover signals |
| `boll_period` | Bollinger Bands period | 20 | Used for volatility-based signals |
| `default_weights` | Signal weights for fusion | {"BIAS": 0.1, "KDJ": 0.2, "RSI": 0.15, "BOLL": 0.25, "MACD": 0.2, "LSTM": 0.1} | Determines importance of each signal |

The weights in `default_weights` are particularly important as they control how much influence each technical indicator has on the final trading decision. Adjusting these weights allows for customization of the trading strategy without modifying the underlying code.

Sources: [qbot_main.py:65-80]()

### Broker Settings

Trading account parameters:

```python
broker_config = [{"setcash": 100000, "ballance": 100000, "stake": 100, "commission": 0.0005}]
```

- `setcash`: Initial capital (100,000)
- `stake`: Order size (100 shares per trade)
- `commission`: Commission rate (0.05%)

Sources: [qbot_main.py:80-86]()

## Trading Schedule Management

Qbot includes tools to manage trading schedules and avoid trading on non-market days:

```mermaid
flowchart LR
    A["national_holidays.csv"] --> B["update_national_holiday.sh"]
    B --> C["parse_holiday()"]
    C --> D["Update auto-trade.yml"]
    D --> E["Skip Trading on Holidays"]
```

The `update_national_holiday.sh` script reads holiday data from a CSV file and updates the GitHub Actions workflow to skip execution on these days. The script uses `parse_holiday()` function to extract holiday dates and format them as cron expressions:

```bash
function parse_holiday() {
  local cron_items=()
  cron_items+=("$(grep '2022' "${_file}" | awk -F ',' '{print $3, $4}' | awk -F '-' '{print $3, $2, $1, $4}' | awk -F ' ' '{print 00, 9, $4, $2}')" + " *")
  cron_items+=("$(grep '2022' "${_file}" | awk -F ',' '{print $3, $4}' | awk -F '-' '{print $3, $2, $1, $4}' | awk -F ' ' '{print 00, 9, $3, $1}')" + " *")

  line=$(grep -n "cron" "${TOP_DIR}/.github/workflows/auto_trade.yml" | cut -d ":" -f 1)
  echo "${line}"

  for cron_item in "${cron_items[@]}"; do
    sed -i "${line}c     - cron: '${cron_item}' " "${TOP_DIR}/.github/workflows/auto_trade.yml"
  done
}
```

Sources: [.github/scripts/update_national_holiday.sh:16-37](), [.github/workflows/auto-trade.yml:39-44](), [qbot/config/national_holidays.csv]()

## Risk Management

Qbot implements basic risk management, such as stopping trading when losses exceed a certain threshold:

```python
if broker_config[0]["ballance"] < broker_config[0]["ballance"] * 0.16:
    print("⚠️ 亏损大于 16%，停止交易程序。")
    exit()
```

This stops the trading system if losses exceed 16% of the initial balance.

Sources: [qbot_main.py:126-128]()

---


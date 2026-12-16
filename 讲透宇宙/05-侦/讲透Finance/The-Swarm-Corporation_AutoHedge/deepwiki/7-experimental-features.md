<!-- source: DeepWiki mcp.deepwiki.com · repo The-Swarm-Corporation/AutoHedge · page 7 Experimental Features · fetched 2026-11-12 -->

# Experimental Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [experimental/btc_agent.py](experimental/btc_agent.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)
- [experimental/market_making.py](experimental/market_making.py)
- [logs/trades_20250305_193100.csv](logs/trades_20250305_193100.csv)
- [logs/trades_20250305_193129.csv](logs/trades_20250305_193129.csv)

</details>



This document covers experimental and in-development components that extend AutoHedge beyond its core multi-agent trading system. These features are not yet integrated into the main production pipeline but demonstrate potential future capabilities in market making, cryptocurrency analysis, and real-time blockchain monitoring.

For the core trading system architecture, see [Core Trading System](#3). For production API deployment, see [REST API Server](#4.2).

**Scope**: This page documents three experimental modules:
- Market making strategies for cryptocurrency trading
- Real-time Bitcoin transaction monitoring and analysis
- Cryptocurrency analysis wrapper for on-chain data

These features operate independently from the main AutoHedge trading pipeline and require separate configuration and deployment.

---

## Overview

The experimental features are located in the `experimental/` directory and represent three distinct capabilities currently being developed:

| Feature | File | Primary Class | Status | Purpose |
|---------|------|---------------|--------|---------|
| Market Making | `experimental/market_making.py` | `MarketMaker` | Simulation Phase | Automated crypto market making with order simulation |
| Bitcoin Monitor | `experimental/btc_agent.py` | `BTCTransactionMonitor` | Development | Real-time BTC transaction analysis using AI |
| Crypto Wrapper | `experimental/crypto_agent_wrapper.py` | `CryptoAgentWrapper` | Development | Cryptocurrency analysis agent integration |

These features are **not** currently integrated with the main `AutoHedge` class in [autohedge/main.py]() and require separate instantiation and configuration.

**Sources**: [experimental/market_making.py:1-352](), [experimental/btc_agent.py:1-243](), [experimental/crypto_agent_wrapper.py:1-52]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Core AutoHedge System"
        MainEngine["AutoHedge Class<br/>main.py<br/>Multi-Agent Trading"]
    end
    
    subgraph "Experimental Features - Isolated Modules"
        MM["MarketMaker<br/>market_making.py<br/>━━━━━━━━━━━━<br/>Crypto Market Making<br/>Order Simulation"]
        BTC["BTCTransactionMonitor<br/>btc_agent.py<br/>━━━━━━━━━━━━<br/>Real-time BTC Analysis<br/>WebSocket Monitoring"]
        Crypto["CryptoAgentWrapper<br/>crypto_agent_wrapper.py<br/>━━━━━━━━━━━━<br/>Crypto Analysis<br/>Agent Wrapper"]
    end
    
    subgraph "External Data Sources"
        Coinbase["Coinbase API<br/>Spot Price Data"]
        Binance["Binance API<br/>Ticker Data"]
        Blockchain["Blockchain.info<br/>WebSocket API<br/>wss://ws.blockchain.info/inv"]
        CoinGecko["CryptoAgent API<br/>On-chain Data"]
    end
    
    subgraph "Outputs"
        CSV["CSV Logs<br/>trades_*.csv<br/>Order Simulation"]
        JSON["JSON Analysis<br/>analysis_*.json<br/>Transaction Data"]
        State["Agent State<br/>btc_agent_state.json<br/>crypto_agent.json"]
    end
    
    MM -->|HTTP GET| Coinbase
    MM -->|HTTP GET| Binance
    MM --> CSV
    
    BTC -->|WebSocket| Blockchain
    BTC --> JSON
    BTC --> State
    
    Crypto -->|API Calls| CoinGecko
    Crypto --> State
    
    MainEngine -.->|Future Integration| MM
    MainEngine -.->|Future Integration| BTC
    MainEngine -.->|Future Integration| Crypto
    
    style MainEngine fill:#ff9,stroke:#333,stroke-width:3px
    style MM fill:#f9f,stroke:#333,stroke-width:2px
    style BTC fill:#f9f,stroke:#333,stroke-width:2px
    style Crypto fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram**: Experimental features architecture showing isolated modules with external dependencies

The experimental features are completely decoupled from the main trading engine. Each module:
- Has its own configuration and dependencies
- Writes to separate output files
- Connects to different external APIs
- Can be run independently via direct Python execution

**Sources**: [experimental/market_making.py:40-275](), [experimental/btc_agent.py:36-225](), [experimental/crypto_agent_wrapper.py:10-43]()

---

## Market Making Strategy

### Overview

The `MarketMaker` class implements an automated market making algorithm designed for cryptocurrency trading pairs. The system simulates order placement and tracks profit/loss without executing real trades on any exchange.

**Key Characteristics**:
- **Simulation-based**: All orders are simulated, no real capital at risk
- **CSV logging**: Complete trade history written to timestamped CSV files
- **Dual API fallback**: Attempts Coinbase first, falls back to Binance
- **Configurable spreads**: Adjustable spread percentages and order sizes
- **Backtesting support**: Includes `backtest_market_maker()` function for historical analysis

**Sources**: [experimental/market_making.py:40-68](), [experimental/market_making.py:256-275]()

### Configuration Data Model

```mermaid
classDiagram
    class MarketMakingConfig {
        +str trading_pair
        +float total_capital
        +float spread_percentage
        +float order_size_percentage
        +float max_inventory_exposure
        +float rebalance_threshold
        +float min_profit_threshold
    }
    
    class MarketData {
        +float timestamp
        +float best_bid
        +float best_ask
        +float last_price
        +float volume
    }
    
    class MarketMaker {
        +MarketMakingConfig config
        +MarketData market_data
        +Dict current_inventory
        +Dict active_orders
        +str csv_filename
        +fetch_market_data() MarketData
        +calculate_order_size() float
        +simulate_order() Dict
        +market_making_strategy() async
        +run() async
    }
    
    MarketMaker --> MarketMakingConfig
    MarketMaker --> MarketData
```

**Diagram**: MarketMaker class structure with configuration and data models

The `MarketMakingConfig` dataclass defines strategy parameters:
- `trading_pair`: Default "BTC/USDT"
- `total_capital`: Starting capital allocation (default 10,000.0)
- `spread_percentage`: Bid-ask spread (default 0.001 = 0.1%)
- `order_size_percentage`: Size per order as % of capital (default 0.01 = 1%)
- `max_inventory_exposure`: Max position size (default 0.2 = 20%)
- `rebalance_threshold`: Trigger for rebalancing (default 0.1 = 10%)
- `min_profit_threshold`: Minimum profit target (default 0.002 = 0.2%)

**Sources**: [experimental/market_making.py:20-30](), [experimental/market_making.py:32-38]()

### Market Data Fetching

```python
# Dual-source market data with fallback
# Primary: Coinbase API
url = f"https://api.coinbase.com/v2/prices/{trading_pair}/spot"

# Fallback: Binance API  
url = f"https://api.binance.com/api/v3/ticker/price?symbol={trading_pair}"

# Emergency fallback: Simulated data
MarketData(timestamp=time.time(), best_bid=50000.0, 
           best_ask=50100.0, last_price=50050.0, volume=100.0)
```

The `fetch_market_data()` method implements a three-tier fallback strategy defined in [experimental/market_making.py:79-134]():

1. **Coinbase Public API** (no authentication required): Fetches spot price and calculates spread
2. **Binance Public API**: Used if Coinbase fails
3. **Simulated Data**: Hardcoded fallback if both APIs fail

All API calls use `aiohttp.ClientSession` for async operations with 10-second timeouts.

**Sources**: [experimental/market_making.py:79-134]()

### Order Simulation and Logging

The `simulate_order()` method implements virtual order execution:

```mermaid
sequenceDiagram
    participant User
    participant MM as MarketMaker
    participant Inventory as current_inventory
    participant CSV as CSV Log File
    
    User->>MM: simulate_order(type, price, amount)
    
    alt Order Type: BUY
        MM->>MM: Check quote inventory >= price * amount
        alt Sufficient Funds
            MM->>Inventory: base += amount
            MM->>Inventory: quote -= price * amount
            MM->>CSV: Write BUY record
            MM-->>User: Order details with status='filled'
        else Insufficient Funds
            MM-->>User: Empty dict (order rejected)
        end
    else Order Type: SELL
        MM->>MM: Check base inventory >= amount
        alt Sufficient Base Asset
            MM->>Inventory: base -= amount
            MM->>Inventory: quote += price * amount
            MM->>CSV: Write SELL record
            MM-->>User: Order details with status='filled'
        else Insufficient Base Asset
            MM-->>User: Empty dict (order rejected)
        end
    end
```

**Diagram**: Order simulation flow with inventory management

The `current_inventory` dictionary tracks two assets:
- `'base'`: Amount of the base asset (e.g., BTC quantity)
- `'quote'`: Amount of the quote asset (e.g., USDT quantity)

**CSV Output Format**:
Each trade is logged with these fields:
- `timestamp`: Unix timestamp of execution
- `event_type`: "BUY" or "SELL"
- `price`: Execution price
- `amount`: Order size in base asset
- `base_inventory`: Remaining base asset after trade
- `quote_inventory`: Remaining quote asset after trade
- `total_value`: Current portfolio value (base * price + quote)

**Sources**: [experimental/market_making.py:163-219](), [experimental/market_making.py:66-77]()

### Main Trading Loop

The `market_making_strategy()` async method runs the continuous trading loop:

```python
while True:
    # 1. Fetch latest market data
    self.market_data = await self.fetch_market_data()
    
    # 2. Calculate order size based on capital and exposure limits
    order_size = self.calculate_order_size()
    
    # 3. Place buy order below market
    buy_price = self.market_data.best_bid * (1 - self.config.spread_percentage/2)
    self.simulate_order('buy', buy_price, order_size)
    
    # 4. Place sell order above market
    sell_price = self.market_data.best_ask * (1 + self.config.spread_percentage/2)
    self.simulate_order('sell', sell_price, order_size)
    
    # 5. Wait before next iteration (default 5 seconds)
    await asyncio.sleep(5)
```

The order size calculation in [experimental/market_making.py:136-161]() includes risk management:
- Base calculation: `total_capital * order_size_percentage / last_price`
- Maximum limit: `total_capital * max_inventory_exposure / last_price`
- Returns the minimum of these two values to prevent over-exposure

**Sources**: [experimental/market_making.py:221-248](), [experimental/market_making.py:136-161]()

### Backtesting Functionality

The `backtest_market_maker()` function enables historical performance evaluation:

```python
def backtest_market_maker(historical_data_path: str, config: MarketMakingConfig):
    """
    Backtest the market making strategy on historical data.
    
    Args:
        historical_data_path: Path to CSV with historical price data
        config: Market making configuration
        
    Returns:
        Dict: Performance metrics
    """
```

**Backtest Process**:
1. Load historical price data from CSV (expects columns: `close`, etc.)
2. Initialize simulated inventory matching `MarketMakingConfig.total_capital`
3. Iterate through each price bar:
   - Calculate spread-adjusted buy/sell prices
   - Simulate order execution based on available inventory
   - Track all trades
4. Calculate final portfolio value and performance metrics

**Output Metrics**:
- `initial_capital`: Starting capital
- `final_value`: Ending portfolio value
- `total_return_percentage`: (final - initial) / initial * 100
- `total_trades`: Number of simulated orders

**Sources**: [experimental/market_making.py:277-344]()

### Usage Example

```python
# Initialize with custom configuration
config = MarketMakingConfig(
    trading_pair='BTC/USDT',
    total_capital=10000.0,
    spread_percentage=0.001,  # 0.1%
    order_size_percentage=0.01  # 1% per order
)

market_maker = MarketMaker(config)

# Run the strategy (async)
await market_maker.run()
```

Multiple market makers can run concurrently for different trading pairs as shown in [experimental/market_making.py:256-271]().

**Sources**: [experimental/market_making.py:256-275]()

---

## Bitcoin Transaction Monitor

### Overview

The `BTCTransactionMonitor` class provides real-time analysis of Bitcoin blockchain transactions using AI-powered insights. It connects to the Blockchain.info WebSocket API to monitor specific Bitcoin addresses and uses the Swarms Agent framework with OpenAI models to generate analytical reports.

**Key Capabilities**:
- Real-time transaction detection via WebSocket
- AI-powered transaction analysis using GPT-4
- Pattern recognition and risk assessment
- Automatic analysis storage in JSON format
- Graceful shutdown handling

**Sources**: [experimental/btc_agent.py:36-56](), [experimental/btc_agent.py:18-33]()

### Agent Architecture

```mermaid
graph LR
    subgraph "BTCTransactionMonitor System"
        Monitor["BTCTransactionMonitor<br/>━━━━━━━━━━━━<br/>WebSocket Manager<br/>Transaction Handler"]
        
        Agent["Swarms Agent<br/>━━━━━━━━━━━━<br/>agent_name: BTC-Analysis-Agent<br/>max_loops: auto<br/>streaming_on: true"]
        
        State["Agent State<br/>━━━━━━━━━━━━<br/>btc_agent_state.json<br/>Conversation History"]
    end
    
    subgraph "External Services"
        WS["WebSocket API<br/>wss://ws.blockchain.info/inv<br/>Real-time Transaction Feed"]
        
        OpenAI["OpenAI API<br/>model: gpt-4o<br/>Transaction Analysis"]
    end
    
    subgraph "Output"
        JSON["JSON Files<br/>analysis_{tx_hash}.json<br/>━━━━━━━━━━━━<br/>- transaction data<br/>- analysis results<br/>- timestamp"]
        
        Logs["Loguru Logs<br/>Transaction Events<br/>Analysis Results"]
    end
    
    WS -->|"op: utx/tx"| Monitor
    Monitor -->|"analyze_transaction()"| Agent
    Agent -->|LLM API Call| OpenAI
    Agent -->|Analysis Result| Monitor
    Monitor --> JSON
    Monitor --> Logs
    Agent --> State
    
    Monitor -->|"op: addr_sub"| WS
```

**Diagram**: BTCTransactionMonitor system architecture with WebSocket connection and AI agent

The monitor initializes a Swarms `Agent` with specialized configuration:
- `agent_name`: "BTC-Analysis-Agent"
- `system_prompt`: `BTC_AGENT_SYSTEM_PROMPT` (multi-line prompt at [experimental/btc_agent.py:18-33]())
- `llm`: OpenAI GPT-4 model configured with API key from environment
- `max_loops`: "auto" for adaptive reasoning
- `autosave`: True to persist state
- `streaming_on`: True for real-time output
- `saved_state_path`: "btc_agent_state.json"
- `retry_attempts`: 3 for fault tolerance
- `context_length`: 4000 tokens

**Sources**: [experimental/btc_agent.py:36-56]()

### System Prompt Analysis

The `BTC_AGENT_SYSTEM_PROMPT` at [experimental/btc_agent.py:18-33]() instructs the AI agent to analyze:

1. **Transaction Significance**: Value assessment and market context
2. **Pattern Analysis**: Behavioral indicators and anomaly detection
3. **Risk Assessment**: Unusual characteristics and red flags
4. **Network Flow**: Relationship analysis between addresses
5. **Economic Implications**: Market impact evaluation

For each transaction, the agent evaluates:
- Transaction value and market significance
- Historical context of involved addresses
- Unusual patterns or behaviors
- Network flow implications
- Risk indicators and notable characteristics

The agent is instructed to provide "actionable insights in a clear, structured format."

**Sources**: [experimental/btc_agent.py:18-33]()

### WebSocket Connection Management

```mermaid
sequenceDiagram
    participant User
    participant Monitor as BTCTransactionMonitor
    participant WS as WebSocket Connection
    participant Blockchain as blockchain.info
    
    User->>Monitor: monitor_address(address)
    Monitor->>Monitor: Set monitored_address
    Monitor->>Monitor: Setup signal handlers
    
    Monitor->>WS: Create WebSocketApp
    Monitor->>WS: Start ws_thread (daemon)
    
    WS->>Blockchain: Connect wss://ws.blockchain.info/inv
    Blockchain-->>WS: Connection established
    
    WS->>Monitor: _on_open() callback
    Monitor->>WS: Send {"op":"addr_sub", "addr":"..."}
    
    loop Real-time Monitoring
        Blockchain->>WS: Transaction message
        WS->>Monitor: _on_message() callback
        Monitor->>Monitor: Parse JSON data
        
        alt Address matches monitored
            Monitor->>Monitor: analyze_transaction()
            Monitor->>Monitor: _store_analysis()
            Monitor->>User: Log analysis results
        else Address not matched
            Monitor->>Monitor: Ignore
        end
    end
    
    User->>Monitor: SIGINT/SIGTERM
    Monitor->>WS: Close connection
    WS->>Blockchain: Disconnect
    Monitor-->>User: Shutdown complete
```

**Diagram**: WebSocket connection lifecycle and message handling flow

The WebSocket connection is managed through callback methods:

- **`_on_open(ws)`** [experimental/btc_agent.py:149-157](): Sends subscription message to monitor specific address
- **`_on_message(ws, message)`** [experimental/btc_agent.py:93-136](): Parses incoming transactions and triggers analysis
- **`_on_error(ws, error)`** [experimental/btc_agent.py:138-140](): Logs WebSocket errors
- **`_on_close(ws, ...)`** [experimental/btc_agent.py:142-147](): Attempts automatic reconnection if still running

The subscription message format:
```json
{
    "op": "addr_sub",
    "addr": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"
}
```

**Sources**: [experimental/btc_agent.py:149-167](), [experimental/btc_agent.py:93-136]()

### Transaction Analysis Pipeline

The `analyze_transaction()` method at [experimental/btc_agent.py:58-91]() processes incoming transaction data:

**Input Data Structure**:
```python
tx_data = {
    'hash': 'transaction_hash_string',
    'time': unix_timestamp,
    'out': [{'value': satoshi_amount, 'addr': 'address'}, ...],
    'inputs': [{'prev_out': {'addr': 'address', 'value': amount}}, ...]
}
```

**Processing Steps**:
1. Calculate total transaction value in BTC: `sum(out['value']) / 100000000.0`
2. Extract metadata: hash, timestamp, input/output counts
3. Format analysis prompt with transaction details
4. Invoke Swarms agent: `self.agent.run(analysis_prompt)`
5. Return analysis string

**Analysis Prompt Format**:
```
New Bitcoin transaction detected:
Transaction Hash: {hash}
Time: {formatted_datetime}
Value: {value_btc} BTC
Inputs: {input_count}
Outputs: {output_count}

Please analyze this transaction focusing on:
1. Transaction significance
2. Pattern recognition
3. Risk indicators
4. Network flow implications
5. Notable characteristics
```

**Sources**: [experimental/btc_agent.py:58-91]()

### Storage and Logging

The `_store_analysis()` method at [experimental/btc_agent.py:169-183]() persists analysis results:

**Output File Format**: `analysis_{tx_hash}.json`

**JSON Structure**:
```json
{
    "transaction": {
        "hash": "...",
        "time": 1234567890,
        "out": [...],
        "inputs": [...]
    },
    "analysis": "AI-generated analysis text...",
    "timestamp": "2025-03-05T11:31:00.123456"
}
```

The system uses Loguru for comprehensive logging throughout:
- Transaction detection events
- Analysis generation progress
- Error conditions
- WebSocket connection status

**Sources**: [experimental/btc_agent.py:169-183]()

### Usage and Execution

```python
# Initialize monitor
btc_monitor = BTCTransactionMonitor()

# Monitor a specific Bitcoin address
address = "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"  # Satoshi's genesis address
btc_monitor.monitor_address(address)

# The monitor runs until interrupted (Ctrl+C)
```

The `monitor_address()` method at [experimental/btc_agent.py:185-211]() handles:
- Setting the monitored address
- Configuring signal handlers for `SIGINT` and `SIGTERM`
- Starting the WebSocket thread as a daemon
- Keeping the main thread alive with `signal.pause()`

**Graceful Shutdown**:
The `_handle_shutdown()` method at [experimental/btc_agent.py:213-217]() ensures clean termination by calling `stop()` and exiting.

**Sources**: [experimental/btc_agent.py:185-225](), [experimental/btc_agent.py:227-239]()

---

## Crypto Agent Wrapper

### Overview

The `CryptoAgentWrapper` class provides a simplified interface for cryptocurrency analysis by wrapping the `CryptoAgent` from an external package. It integrates with the Swarms Agent framework to analyze cryptocurrency data using AI.

**Purpose**: Abstract away the complexity of crypto analysis by providing a single-method interface (`run()`) that handles agent initialization, model configuration, and analysis execution.

**Sources**: [experimental/crypto_agent_wrapper.py:10-43]()

### Class Structure

```mermaid
classDiagram
    class CryptoAgentWrapper {
        -str api_key
        -OpenAIChat model
        -Agent input_agent
        -CryptoAgent crypto_analyzer
        +__init__()
        +run(coin_id, analysis_prompt) str
    }
    
    class OpenAIChat {
        +str openai_api_key
        +str model_name
        +float temperature
    }
    
    class Agent {
        +str agent_name
        +str system_prompt
        +OpenAIChat llm
        +int max_loops
        +bool autosave
        +bool verbose
        +str saved_state_path
        +int retry_attempts
        +int context_length
    }
    
    class CryptoAgent {
        +Agent agent
        +bool autosave
        +run(coin_ids, prompt) str
    }
    
    CryptoAgentWrapper --> OpenAIChat
    CryptoAgentWrapper --> Agent
    CryptoAgentWrapper --> CryptoAgent
    Agent --> OpenAIChat
    CryptoAgent --> Agent
```

**Diagram**: CryptoAgentWrapper composition with external dependencies

**Sources**: [experimental/crypto_agent_wrapper.py:10-34]()

### Initialization and Configuration

The `__init__()` method at [experimental/crypto_agent_wrapper.py:11-34]() sets up the complete agent stack:

**Model Configuration**:
```python
self.model = OpenAIChat(
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    model_name="gpt-4o-mini",
    temperature=0.1
)
```
- Uses GPT-4o-mini for cost-effective analysis
- Low temperature (0.1) for deterministic responses
- API key loaded from environment variable

**Agent Configuration**:
```python
self.input_agent = Agent(
    agent_name="Crypto-Analysis-Agent",
    system_prompt=CRYPTO_AGENT_SYS_PROMPT,  # Imported from cryptoagent.prompts
    llm=self.model,
    max_loops=1,  # Single-pass analysis
    autosave=True,
    dashboard=False,
    verbose=True,
    dynamic_temperature_enabled=True,
    saved_state_path="crypto_agent.json",
    user_name="swarms_corp",
    retry_attempts=1,
    context_length=10000
)
```

**CryptoAgent Initialization**:
```python
self.crypto_analyzer = CryptoAgent(
    agent=self.input_agent,
    autosave=True
)
```

The `CRYPTO_AGENT_SYS_PROMPT` is imported from the external `cryptoagent.prompts` module and contains instructions for cryptocurrency analysis.

**Sources**: [experimental/crypto_agent_wrapper.py:11-34]()

### Analysis Execution

The `run()` method provides a simplified interface:

```python
def run(self, coin_id: str, analysis_prompt: str) -> str:
    """
    Run cryptocurrency analysis
    
    Args:
        coin_id: Cryptocurrency identifier (e.g., "bitcoin", "ethereum")
        analysis_prompt: Natural language analysis request
        
    Returns:
        Analysis summary as string
    """
    summaries = self.crypto_analyzer.run(
        [coin_id],
        analysis_prompt,
        # real_time=True,  # Commented out in current implementation
    )
    return summaries
```

**Usage Example** (commented in source):
```python
crypto_agent_wrapper = CryptoAgentWrapper()
coin_ids = ["bitcoin", "ethereum"]
analysis_prompt = "Conduct a thorough analysis of the following coins:"
summaries = crypto_agent_wrapper.run(coin_ids[0], analysis_prompt)
print(summaries)
```

The method delegates to `CryptoAgent.run()` which handles:
- Fetching on-chain data for specified coins
- Processing the data through the AI agent
- Generating analysis summaries
- Saving state to "crypto_agent.json"

**Sources**: [experimental/crypto_agent_wrapper.py:36-43]()

### Integration with External Package

The wrapper depends on the `cryptoagent` package (not part of AutoHedge core):
- `from cryptoagent.main import CryptoAgent` at [experimental/crypto_agent_wrapper.py:6]()
- `from cryptoagent.prompts import CRYPTO_AGENT_SYS_PROMPT` at [experimental/crypto_agent_wrapper.py:7]()

This external dependency must be installed separately and is not listed in the main AutoHedge `requirements.txt` or `pyproject.toml`.

**Sources**: [experimental/crypto_agent_wrapper.py:1-8]()

---

## Integration Considerations

### Current Status

All experimental features are **standalone modules** with no integration into the main AutoHedge system. They can be executed independently but are not accessible through the `AutoHedge` class or REST API.

**Isolation Level**:
```mermaid
graph TB
    subgraph "Production System"
        API["AutoHedgeAPI<br/>api/api.py"]
        Core["AutoHedge<br/>autohedge/main.py"]
        API --> Core
    end
    
    subgraph "Experimental - No Integration"
        MM["MarketMaker"]
        BTC["BTCTransactionMonitor"]
        Crypto["CryptoAgentWrapper"]
    end
    
    Core -.->|"Not Connected"| MM
    Core -.->|"Not Connected"| BTC
    Core -.->|"Not Connected"| Crypto
    
    API -.->|"Not Accessible"| MM
    API -.->|"Not Accessible"| BTC
    API -.->|"Not Accessible"| Crypto
    
    style Core fill:#9f9,stroke:#333,stroke-width:2px
    style API fill:#9f9,stroke:#333,stroke-width:2px
    style MM fill:#faa,stroke:#333,stroke-width:2px
    style BTC fill:#faa,stroke:#333,stroke-width:2px
    style Crypto fill:#faa,stroke:#333,stroke-width:2px
```

**Diagram**: Isolation of experimental features from production system

**Sources**: [experimental/market_making.py:256-275](), [experimental/btc_agent.py:227-239](), [experimental/crypto_agent_wrapper.py:45-52]()

### Execution Methods

Each experimental feature must be run as a standalone Python script:

**Market Maker**:
```bash
python experimental/market_making.py
```
Runs multiple market makers concurrently as defined in `main()` at [experimental/market_making.py:256-271]().

**Bitcoin Monitor**:
```bash
python experimental/btc_agent.py
```
Starts WebSocket connection and monitors hardcoded address at [experimental/btc_agent.py:227-239]().

**Crypto Wrapper**:
The wrapper has no direct execution entry point. It must be imported and used in a separate script:
```python
from experimental.crypto_agent_wrapper import CryptoAgentWrapper

wrapper = CryptoAgentWrapper()
result = wrapper.run("bitcoin", "Analyze this cryptocurrency")
```

**Sources**: [experimental/market_making.py:273-275](), [experimental/btc_agent.py:241-243]()

### Data Persistence

Each experimental feature uses different persistence mechanisms:

| Feature | Storage Type | File Pattern | Format |
|---------|--------------|--------------|--------|
| MarketMaker | CSV logs | `market_making_{pair}_{timestamp}.csv` | Trade records |
| BTCTransactionMonitor | JSON analysis | `analysis_{tx_hash}.json` | Transaction + AI analysis |
| BTCTransactionMonitor | Agent state | `btc_agent_state.json` | Conversation history |
| CryptoAgentWrapper | Agent state | `crypto_agent.json` | Analysis state |

**Trade Log Example** (from [logs/trades_20250305_193100.csv]()):
```csv
2025-03-05 11:31:00.f,BTCUSDT,BUY,Price:859.7183017603039,Quantity:4.451135992833031,PnL:0
2025-03-05 11:31:00.f,BTCUSDT,SELL,Price:859.8902626167416,Quantity:4.921997762526216,PnL:0.8463909506281353
```

All files are written to the current working directory when scripts are executed.

**Sources**: [experimental/market_making.py:66-77](), [experimental/btc_agent.py:169-183](), [logs/trades_20250305_193100.csv:1-10]()

### Dependencies and Requirements

**MarketMaker** dependencies:
- `aiohttp`: Async HTTP client for API calls
- `pandas`: Data manipulation for backtesting
- `numpy`: Numerical operations
- `loguru`: Logging
- `websockets`: (imported but not used in current implementation)

**BTCTransactionMonitor** dependencies:
- `swarm_models`: OpenAI model wrapper
- `swarms`: Agent framework
- `websocket`: WebSocket client for blockchain.info
- `loguru`: Logging

**CryptoAgentWrapper** dependencies:
- `swarm_models`: OpenAI model wrapper
- `swarms`: Agent framework
- `cryptoagent`: External crypto analysis package (not in core requirements)

None of these dependencies are explicitly listed in the main [pyproject.toml]() for AutoHedge, indicating these features are truly experimental and not part of the production dependency tree.

**Sources**: [experimental/market_making.py:1-18](), [experimental/btc_agent.py:1-11](), [experimental/crypto_agent_wrapper.py:1-8]()

### Future Integration Paths

To integrate these features into the main AutoHedge system, several architectural changes would be needed:

**Potential Integration Architecture**:
```mermaid
graph TB
    subgraph "Enhanced AutoHedge System - Future State"
        Main["AutoHedge Class<br/>Enhanced with Strategy Selection"]
        
        Strategy["Strategy Interface<br/>execute(task) -> Output"]
        
        MultiAgent["Multi-Agent Strategy<br/>Current Implementation"]
        MarketMaking["Market Making Strategy<br/>From MarketMaker"]
        CryptoStrategy["Crypto Analysis Strategy<br/>From CryptoAgentWrapper"]
    end
    
    subgraph "Supporting Services"
        Monitor["Transaction Monitor<br/>Background Service<br/>From BTCTransactionMonitor"]
    end
    
    subgraph "API Extensions"
        NewRoutes["New API Endpoints<br/>/market-making/start<br/>/market-making/status<br/>/crypto/analyze<br/>/btc/monitor"]
    end
    
    Main --> Strategy
    Strategy --> MultiAgent
    Strategy --> MarketMaking
    Strategy --> CryptoStrategy
    
    Main -.->|"Notify"| Monitor
    
    NewRoutes --> MarketMaking
    NewRoutes --> CryptoStrategy
    NewRoutes --> Monitor
```

**Diagram**: Potential future integration architecture with strategy pattern

**Required Changes**:
1. Create strategy interface in core system
2. Refactor experimental classes to implement interface
3. Add configuration to select active strategies
4. Extend API with new endpoints
5. Add dependency management for experimental features
6. Implement proper error handling and monitoring

**Sources**: Analysis based on [autohedge/main.py]() and experimental module structure

---

## Conclusion

The experimental features demonstrate potential extensions to AutoHedge's capabilities in cryptocurrency markets and blockchain analysis. Currently isolated from the production system, these modules provide:

- **Market making simulation** for strategy development and backtesting
- **Real-time blockchain monitoring** with AI-powered transaction analysis
- **Cryptocurrency analysis** through a simplified wrapper interface

All features are in active development and require manual execution. Integration into the main AutoHedge pipeline would require significant architectural work to maintain system stability while adding these new capabilities.

For questions about integrating experimental features, refer to the main system architecture documentation at [Architecture Overview](#3.1).

**Sources**: [experimental/market_making.py:1-352](), [experimental/btc_agent.py:1-243](), [experimental/crypto_agent_wrapper.py:1-52]()

---


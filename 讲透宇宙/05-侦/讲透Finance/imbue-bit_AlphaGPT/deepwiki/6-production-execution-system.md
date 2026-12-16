<!-- source: DeepWiki mcp.deepwiki.com · repo imbue-bit/AlphaGPT · page 6 Production Execution System · fetched 2026-11-12 -->

# Production Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [execution/config.py](execution/config.py)
- [execution/jupiter.py](execution/jupiter.py)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)
- [strategy_manager/__init__.py](strategy_manager/__init__.py)
- [strategy_manager/config.py](strategy_manager/config.py)

</details>



## Purpose and Scope

The Production Execution System is the operational layer of AlphaGPT that consumes trained trading strategies and executes live trades on the Solana blockchain. This system bridges the gap between offline strategy discovery (documented in [Model Core: AlphaGPT Training System](#4)) and real-world market interactions.

This document covers the architecture and components responsible for:
- Loading and applying trained trading formulas from `best_meme_strategy.json`
- Managing risk parameters and position limits
- Routing trades through Jupiter Aggregator
- Signing and submitting transactions to Solana
- Maintaining portfolio state

For real-time monitoring and control interfaces, see [Dashboard and Monitoring](#7). For the underlying data sources that feed the execution system, see [Data Pipeline](#3).

**Sources:** Diagram 1 and Diagram 4 from high-level overview, README.md

---

## System Architecture Overview

The Production Execution System operates as a stateful service that continuously evaluates market conditions and executes trades according to the learned strategy. Unlike the training system which generates formulas offline, this system operates in real-time with actual capital at risk.

### High-Level Architecture

```mermaid
graph TB
    subgraph Input["Input Artifacts"]
        STRATEGY["best_meme_strategy.json<br/>(Trained Formula)"]
        CACHE[("PostgreSQL Database<br/>ohlcv table<br/>tokens table")]
    end
    
    subgraph Core["Core Execution Components"]
        LOADER["Strategy Loader<br/>(Parse formula tokens)"]
        VM["StackVM<br/>(Execute formula)"]
        SIGNAL["Signal Generator<br/>(tanh + sign thresholds)"]
    end
    
    subgraph Risk["Risk Management Layer"]
        CONFIG["StrategyConfig<br/>MAX_OPEN_POSITIONS<br/>STOP_LOSS_PCT<br/>TAKE_PROFIT_Target1"]
        CHECKS["Risk Checks<br/>(Position limits<br/>Liquidity filters)"]
    end
    
    subgraph Execution["Blockchain Execution Layer"]
        JUPITER["JupiterAggregator<br/>get_quote()<br/>get_swap_tx()"]
        SIGNER["Transaction Signer<br/>PAYER_KEYPAIR"]
        RPC["Solana RPC<br/>(QuickNode)"]
    end
    
    subgraph State["State Persistence"]
        PORTFOLIO["portfolio_state.json<br/>(Positions & PnL)"]
        LOGS["strategy.log<br/>(Execution history)"]
    end
    
    STRATEGY --> LOADER
    CACHE --> VM
    LOADER --> VM
    VM --> SIGNAL
    
    SIGNAL --> CHECKS
    CONFIG --> CHECKS
    
    CHECKS --> JUPITER
    JUPITER --> SIGNER
    SIGNER --> RPC
    
    RPC --> PORTFOLIO
    JUPITER --> LOGS
    
    PORTFOLIO -.->|"Read by"| CHECKS
```

**Key Characteristics:**
- **Stateless Formula Execution**: The StackVM interpreter executes the same formula repeatedly on new market data
- **Risk-First Design**: All trading signals pass through risk checks before execution
- **Atomic State Updates**: Portfolio state is persisted after each successful transaction
- **Separation of Concerns**: Configuration (StrategyConfig, ExecutionConfig) is decoupled from execution logic

**Sources:** Diagram 4 from high-level overview, strategy_manager/config.py, execution/jupiter.py, execution/config.py

---

## Component Architecture

### Module Organization

The production system is organized into two primary modules:

| Module | File(s) | Responsibility |
|--------|---------|----------------|
| `strategy_manager` | `config.py` | Trading strategy parameters (position sizing, risk limits) |
| `execution` | `jupiter.py`, `config.py` | Blockchain interactions (Jupiter API, Solana RPC, transaction signing) |

### Component Relationships

```mermaid
graph LR
    subgraph SM["strategy_manager/"]
        SC["StrategyConfig<br/>(class)"]
    end
    
    subgraph EX["execution/"]
        EC["ExecutionConfig<br/>(class)"]
        JA["JupiterAggregator<br/>(class)"]
    end
    
    subgraph External["External Systems"]
        JAPI["Jupiter API<br/>quote-api.jup.ag/v6"]
        SRPC["Solana RPC<br/>(QuickNode)"]
    end
    
    SC -->|"Provides risk params"| LOGIC["Trading Logic<br/>(Application Layer)"]
    EC -->|"Provides wallet/RPC"| JA
    JA -->|"HTTP requests"| JAPI
    JA -->|"Submit txn"| SRPC
    LOGIC -->|"Calls methods"| JA
```

**Sources:** strategy_manager/config.py, execution/jupiter.py, execution/config.py

---

## Configuration Management

### StrategyConfig Class

The `StrategyConfig` class [strategy_manager/config.py:1-10]() defines all trading parameters as class-level constants:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `MAX_OPEN_POSITIONS` | `3` | Maximum concurrent positions |
| `ENTRY_AMOUNT_SOL` | `2.0` | Position size in SOL |
| `STOP_LOSS_PCT` | `-0.05` | Exit position at -5% loss |
| `TAKE_PROFIT_Target1` | `0.10` | First profit target at +10% |
| `TP_Target1_Ratio` | `0.5` | Close 50% of position at Target1 |
| `TRAILING_ACTIVATION` | `0.05` | Activate trailing stop at +5% |
| `TRAILING_DROP` | `0.03` | Trail by 3% below peak |
| `BUY_THRESHOLD` | `0.85` | Enter when signal > 0.85 |
| `SELL_THRESHOLD` | `0.45` | Exit when signal < 0.45 |

**Design Notes:**
- All percentages are expressed as decimals (e.g., `-0.05` = -5%)
- Thresholds are designed for `tanh()` activation outputs in range `[-1, 1]`
- The asymmetric thresholds (0.85 buy vs 0.45 sell) implement a momentum strategy

**Sources:** strategy_manager/config.py:1-10

### ExecutionConfig Class

The `ExecutionConfig` class [execution/config.py:8-27]() manages blockchain-specific configuration:

```mermaid
graph TB
    ENV[".env file"]
    
    subgraph EC["ExecutionConfig (execution/config.py)"]
        RPC["RPC_URL<br/>(from QUICKNODE_RPC_URL)"]
        PRIV["_PRIV_KEY_STR<br/>(from SOLANA_PRIVATE_KEY)"]
        KP["PAYER_KEYPAIR<br/>(Keypair object)"]
        WALLET["WALLET_ADDRESS<br/>(Public key string)"]
        SLIP["DEFAULT_SLIPPAGE_BPS = 200"]
        PRIOR["PRIORITY_LEVEL = 'High'"]
        SOLM["SOL_MINT<br/>(address)"]
        USDCM["USDC_MINT<br/>(address)"]
    end
    
    ENV -->|"load_dotenv()"| PRIV
    ENV -->|"os.getenv()"| RPC
    PRIV -->|"Keypair.from_base58_string()<br/>or Keypair.from_bytes()"| KP
    KP -->|"str(pubkey())"| WALLET
```

**Key Features:**
- **Environment-Based Secrets**: Private key loaded from `.env` file [execution/config.py:10-18]()
- **Flexible Key Formats**: Supports both base58 strings and JSON byte arrays [execution/config.py:14-18]()
- **Derived Wallet Address**: Public key automatically extracted from keypair [execution/config.py:20]()
- **Default Slippage**: 200 bps (2%) to handle MEV and low liquidity [execution/config.py:22]()
- **Well-Known Addresses**: SOL and USDC mint addresses hardcoded [execution/config.py:26-27]()

**Sources:** execution/config.py:1-27

---

## Jupiter Aggregator Integration

The `JupiterAggregator` class [execution/jupiter.py:8-69]() provides the interface to Jupiter's DEX aggregator API for optimal trade routing.

### JupiterAggregator Architecture

```mermaid
graph TB
    subgraph JA["JupiterAggregator Class"]
        INIT["__init__()<br/>base_url = 'https://quote-api.jup.ag/v6'<br/>session = None"]
        SESS["_get_session()<br/>(Lazy aiohttp.ClientSession)"]
        QUOTE["get_quote()<br/>inputMint, outputMint, amount_integer, slippage_bps"]
        SWAP["get_swap_tx()<br/>quote_response"]
        SIGN["deserialize_and_sign()<br/>b64_tx_str"]
        CLOSE["close()<br/>(Cleanup session)"]
    end
    
    subgraph API["Jupiter API Endpoints"]
        QAPI["/v6/quote<br/>(GET)"]
        SAPI["/v6/swap<br/>(POST)"]
    end
    
    SESS --> QUOTE
    SESS --> SWAP
    QUOTE -->|"HTTP GET"| QAPI
    SWAP -->|"HTTP POST"| SAPI
    SAPI -->|"Returns base64 transaction"| SIGN
    SIGN -->|"VersionedTransaction"| RESULT["Signed Transaction"]
```

**Sources:** execution/jupiter.py:8-69

### Quote Retrieval Flow

The `get_quote()` method [execution/jupiter.py:18-35]() retrieves optimal routing from Jupiter:

**Parameters:**
- `input_mint`: Source token mint address (e.g., SOL_MINT)
- `output_mint`: Destination token mint address
- `amount_integer`: Amount in token's smallest unit (lamports for SOL)
- `slippage_bps`: Slippage tolerance in basis points (default from `ExecutionConfig.DEFAULT_SLIPPAGE_BPS`)

**Query Parameters Sent:**
| Parameter | Example | Description |
|-----------|---------|-------------|
| `inputMint` | `So11111...112` | Source token |
| `outputMint` | `EPjFW...1v` | Destination token |
| `amount` | `"2000000000"` | Amount (2 SOL = 2×10⁹ lamports) |
| `slippageBps` | `"200"` | 2% slippage |
| `onlyDirectRoutes` | `"false"` | Allow multi-hop routes |
| `asLegacyTransaction` | `"false"` | Use versioned transactions |

**Response Handling:**
- Success (200): Returns JSON quote with routing information
- Error: Logs error text and returns `None` [execution/jupiter.py:31-34]()

**Sources:** execution/jupiter.py:18-35

### Transaction Generation and Signing

The `get_swap_tx()` method [execution/jupiter.py:37-53]() converts a quote into a signable transaction:

**Request Payload:**
```json
{
  "quoteResponse": "<quote_from_get_quote>",
  "userPublicKey": "<WALLET_ADDRESS>",
  "wrapAndUnwrapSol": true,
  "computeUnitPriceMicroLamports": "auto",
  "prioritizationFeeLamports": "auto"
}
```

**Key Settings:**
- `wrapAndUnwrapSol: true` - Automatically wraps/unwraps SOL to WSOL [execution/jupiter.py:43]()
- `computeUnitPriceMicroLamports: "auto"` - Dynamic compute budget pricing [execution/jupiter.py:44]()
- `prioritizationFeeLamports: "auto"` - Priority fee calculation by Jupiter [execution/jupiter.py:45]()

**Signing Process** (`deserialize_and_sign()` [execution/jupiter.py:59-69]()):

```mermaid
sequenceDiagram
    participant API as Jupiter API
    participant JA as JupiterAggregator
    participant Solders as solders library
    participant KP as PAYER_KEYPAIR
    
    API->>JA: swapTransaction (base64 string)
    JA->>JA: base64.b64decode()
    JA->>Solders: VersionedTransaction.from_bytes()
    Solders->>JA: Unsigned transaction
    JA->>KP: sign_message(txn.message.to_bytes())
    KP->>JA: Signature
    JA->>Solders: VersionedTransaction.populate(message, [signature])
    Solders->>JA: Signed VersionedTransaction
```

**Error Handling:**
- All exceptions during signing are logged and re-raised [execution/jupiter.py:67-69]()
- Caller is responsible for handling signing failures

**Sources:** execution/jupiter.py:37-69

---

## Trading Execution Flow

The following diagram illustrates the complete flow from market data to executed trade:

```mermaid
sequenceDiagram
    participant DB as PostgreSQL
    participant VM as StackVM
    participant SG as Signal Generator
    participant RC as Risk Checks
    participant JA as JupiterAggregator
    participant SOL as Solana RPC
    participant PS as portfolio_state.json
    
    DB->>VM: Fetch latest OHLCV + liquidity + FDV
    Note over VM: Execute formula from<br/>best_meme_strategy.json
    VM->>VM: Compute factor values<br/>using defined operators
    VM->>SG: Raw factor value
    SG->>SG: Apply tanh() activation
    SG->>SG: Compare to BUY_THRESHOLD (0.85)<br/>or SELL_THRESHOLD (0.45)
    
    alt Signal > BUY_THRESHOLD
        SG->>RC: BUY signal
        RC->>PS: Read current positions
        RC->>RC: Check MAX_OPEN_POSITIONS (3)
        RC->>RC: Check ENTRY_AMOUNT_SOL (2.0)
        RC->>RC: Verify token liquidity
        
        alt Risk checks pass
            RC->>JA: get_quote(SOL_MINT, token_mint, 2×10⁹)
            JA->>JA: HTTP GET to Jupiter API
            JA->>RC: Quote response
            RC->>JA: get_swap_tx(quote)
            JA->>JA: HTTP POST to Jupiter API
            JA->>RC: Base64 transaction
            RC->>JA: deserialize_and_sign(b64_tx)
            JA->>JA: Sign with PAYER_KEYPAIR
            JA->>RC: Signed VersionedTransaction
            RC->>SOL: Submit transaction (RPC_URL)
            SOL->>RC: Transaction signature
            RC->>PS: Update positions + PnL
        else Risk checks fail
            RC->>RC: Log rejection reason
        end
    else Signal < SELL_THRESHOLD
        Note over SG,PS: Similar flow for SELL with position close logic
    else Neutral signal
        Note over SG: No action taken
    end
```

**Execution Stages:**

1. **Formula Evaluation**: StackVM executes the trained formula on current market data
2. **Signal Generation**: Raw output is normalized via `tanh()` and compared to thresholds
3. **Risk Validation**: `StrategyConfig` parameters enforce position limits and risk controls
4. **Quote Retrieval**: Jupiter API provides optimal routing for the desired swap
5. **Transaction Construction**: Jupiter builds the transaction with priority fees
6. **Transaction Signing**: Private key signs the transaction locally
7. **Blockchain Submission**: Signed transaction sent to Solana RPC endpoint
8. **State Persistence**: Portfolio state updated with new position

**Sources:** Diagram 4 from high-level overview, strategy_manager/config.py, execution/jupiter.py

---

## Risk Management Mechanisms

### Position Limits

The system enforces strict position limits to prevent overexposure:

```mermaid
graph TD
    SIGNAL["Trading Signal Generated"]
    CHECK1{"Current positions <<br/>MAX_OPEN_POSITIONS<br/>(3)?"}
    CHECK2{"Position size ==<br/>ENTRY_AMOUNT_SOL<br/>(2.0)?"}
    CHECK3{"Token liquidity<br/>sufficient?"}
    EXECUTE["Execute Trade"]
    REJECT["Reject Trade"]
    
    SIGNAL --> CHECK1
    CHECK1 -->|Yes| CHECK2
    CHECK1 -->|No| REJECT
    CHECK2 -->|Yes| CHECK3
    CHECK2 -->|No| REJECT
    CHECK3 -->|Yes| EXECUTE
    CHECK3 -->|No| REJECT
```

**Sources:** strategy_manager/config.py:2-4

### Stop Loss and Take Profit

The system implements a multi-tiered exit strategy:

| Exit Mechanism | Trigger | Action | Configuration |
|----------------|---------|--------|---------------|
| Stop Loss | Position PnL ≤ -5% | Close 100% of position | `STOP_LOSS_PCT = -0.05` |
| Take Profit Target 1 | Position PnL ≥ +10% | Close 50% of position | `TAKE_PROFIT_Target1 = 0.10`<br/>`TP_Target1_Ratio = 0.5` |
| Trailing Stop | PnL ≥ +5%, then drops 3% from peak | Close 100% of position | `TRAILING_ACTIVATION = 0.05`<br/>`TRAILING_DROP = 0.03` |
| Signal Exit | Signal < 0.45 | Close 100% of position | `SELL_THRESHOLD = 0.45` |

**Trailing Stop Logic:**
- Activated when position reaches +5% profit
- Tracks highest PnL achieved
- Exits if PnL drops 3% below peak (e.g., from +8% to +5%)
- Allows profits to run while protecting gains

**Sources:** strategy_manager/config.py:4-8

### Slippage Protection

The system protects against adverse price movement during execution:

- **Default Slippage**: 200 bps (2%) [execution/config.py:22]()
- **Transaction Type**: Versioned transactions for lower fees [execution/jupiter.py:28]()
- **Priority Fees**: Automatically calculated by Jupiter for faster confirmation [execution/jupiter.py:44-45]()
- **Route Optimization**: Multi-hop routes allowed for better pricing [execution/jupiter.py:27]()

**Sources:** execution/config.py:22, execution/jupiter.py:27-28,44-45

---

## State Persistence

### Portfolio State Structure

The `portfolio_state.json` file maintains the current state of all positions:

**Expected Schema:**
```json
{
  "positions": [
    {
      "token_mint": "string",
      "entry_price": "float",
      "current_price": "float",
      "quantity": "float",
      "entry_timestamp": "int",
      "pnl_pct": "float",
      "highest_pnl": "float"
    }
  ],
  "total_pnl": "float",
  "total_trades": "int",
  "last_update": "int"
}
```

**State Update Triggers:**
- Position opened (new buy order executed)
- Position closed (stop loss, take profit, or signal exit)
- Periodic price updates (for PnL tracking and trailing stop logic)

**Sources:** Diagram 1 and Diagram 4 from high-level overview

### Transaction Logging

All execution activity is logged to `strategy.log` [.gitignore:19]() using the `loguru` library:

**Log Levels:**
- **ERROR**: Failed API calls, signing errors, RPC failures [execution/jupiter.py:33,50,68]()
- **INFO**: Successful trades, position updates (expected in application layer)
- **DEBUG**: Quote details, transaction construction (expected in application layer)

**Sources:** execution/jupiter.py:4,33,50,68, .gitignore:19

---

## Integration Points

### Upstream Dependencies

```mermaid
graph LR
    subgraph Training["Training System (#4)"]
        FORMULA["best_meme_strategy.json"]
    end
    
    subgraph Data["Data Pipeline (#3)"]
        DB[("PostgreSQL<br/>ohlcv table<br/>tokens table")]
    end
    
    subgraph Execution["Production Execution System"]
        EXEC["Trading Logic"]
    end
    
    FORMULA -->|"Loaded once at startup"| EXEC
    DB -->|"Real-time queries"| EXEC
```

**Data Flow:**
- **Strategy Formula**: Loaded from `best_meme_strategy.json` once at initialization
- **Market Data**: Continuous queries to PostgreSQL for latest OHLCV data
- **Token Metadata**: Token addresses and liquidity information from database

**Sources:** Diagram 1 and Diagram 4 from high-level overview

### Downstream Consumers

```mermaid
graph LR
    subgraph Execution["Production Execution System"]
        PS["portfolio_state.json"]
        LOGS["strategy.log"]
    end
    
    subgraph Dashboard["Dashboard (#7)"]
        VIZ["Visualizations"]
        MONITOR["Monitoring"]
        CONTROL["Emergency Stop"]
    end
    
    PS -->|"Read portfolio metrics"| VIZ
    PS -->|"Calculate PnL"| MONITOR
    LOGS -->|"Display execution history"| MONITOR
    CONTROL -.->|"STOP_SIGNAL"| Execution
```

**Consumer Requirements:**
- **Dashboard**: Reads portfolio state for real-time PnL display
- **Monitoring**: Parses logs for error detection and alerting
- **Emergency Controls**: Can signal the execution system to halt trading

**Sources:** Diagram 4 from high-level overview

---

## Technology Stack

### Core Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| `aiohttp` | ≥3.9.0 | Async HTTP client for Jupiter API [execution/jupiter.py:1]() |
| `solana` | ≥0.30.0 | Solana Python SDK [execution/config.py:3]() |
| `solders` | ≥0.18.0 | Rust bindings for performance [execution/jupiter.py:5]() |
| `base58` | ≥2.1.0 | Address encoding [execution/config.py:4]() |
| `loguru` | ≥0.7.0 | Structured logging [execution/jupiter.py:4]() |
| `python-dotenv` | ≥1.0.0 | Environment configuration [execution/config.py:2]() |

**Sources:** requirements.txt:23-31, execution/jupiter.py:1-6, execution/config.py:1-5

### External Services

| Service | URL/Endpoint | Purpose |
|---------|--------------|---------|
| Jupiter API | `https://quote-api.jup.ag/v6` | DEX aggregator for optimal routing [execution/jupiter.py:10]() |
| QuickNode RPC | Configured in `.env` | Solana blockchain RPC provider [execution/config.py:9]() |
| Solana Mainnet | Via RPC | Transaction submission and confirmation |

**Sources:** execution/jupiter.py:10, execution/config.py:9

---

## Security Considerations

### Private Key Management

**Critical Security Practices:**
- Private key stored in `.env` file, excluded from version control [.gitignore:44-45]()
- Key loaded only at initialization [execution/config.py:10-18]()
- No key material logged or exposed in error messages
- Keypair object (`PAYER_KEYPAIR`) used directly for signing without re-serialization

**Supported Key Formats:**
```python
# Base58 format (preferred)
SOLANA_PRIVATE_KEY=5J4k2h3k...

# JSON byte array format
SOLANA_PRIVATE_KEY=[123,45,67,...]
```

**Sources:** execution/config.py:10-18, .gitignore:44-45

### Transaction Safety

**Safety Mechanisms:**
- **Slippage Limits**: Maximum 2% adverse price movement [execution/config.py:22]()
- **Versioned Transactions**: Lower fees and better routing [execution/jupiter.py:28]()
- **Priority Fees**: Faster confirmation reduces sandwich attack exposure [execution/jupiter.py:44-45]()
- **Atomic State Updates**: Portfolio state only updated after confirmed transaction

**Sources:** execution/config.py:22, execution/jupiter.py:28,44-45

---

## Error Handling Patterns

### API Failure Modes

The system handles various failure scenarios:

| Failure Type | Detection | Response |
|--------------|-----------|----------|
| Jupiter API unavailable | HTTP status ≠ 200 | Log error, return `None` [execution/jupiter.py:31-34,48-50]() |
| Invalid quote response | Missing fields | Caller validation (expected in application layer) |
| Transaction signing failure | Exception during signing | Log error, raise exception [execution/jupiter.py:67-69]() |
| RPC submission failure | Network timeout/error | Caller retry logic (expected in application layer) |

**Sources:** execution/jupiter.py:31-34,48-50,67-69

### Resource Cleanup

The `JupiterAggregator` class implements proper resource management:

```python
async def close(self):
    if self.session:
        await self.session.close()
```

**Usage Pattern:**
```python
aggregator = JupiterAggregator()
try:
    # Execute trades
    quote = await aggregator.get_quote(...)
finally:
    await aggregator.close()  # Cleanup aiohttp session
```

**Sources:** execution/jupiter.py:55-57

---

## Operational Characteristics

### Performance Considerations

**Latency Profile:**
- Quote retrieval: ~100-300ms (Jupiter API)
- Swap transaction generation: ~200-500ms (Jupiter API)
- Transaction signing: <10ms (local operation)
- RPC submission: ~400-800ms (Solana confirmation)
- **Total execution latency**: ~700-1600ms per trade

**Throughput Limits:**
- Max concurrent positions: 3 [strategy_manager/config.py:2]()
- Position entry rate: Limited by signal generation frequency
- API rate limits: Governed by Jupiter and QuickNode quotas

**Sources:** strategy_manager/config.py:2

### Capital Requirements

**Minimum Capital:**
- Per-position entry: 2.0 SOL [strategy_manager/config.py:3]()
- Maximum deployed capital: 6.0 SOL (3 positions × 2.0 SOL) [strategy_manager/config.py:2-3]()
- Reserve for fees: ~0.01 SOL per transaction (priority fees + rent)
- **Recommended wallet balance**: ≥7.0 SOL

**Sources:** strategy_manager/config.py:2-3

---

## Summary

The Production Execution System provides a robust, risk-managed interface between AlphaGPT's strategy generation and the Solana blockchain. Key architectural principles include:

1. **Configuration-Driven**: All trading parameters externalized in `StrategyConfig` and `ExecutionConfig`
2. **Risk-First Design**: Multi-layered risk checks before any capital deployment
3. **Optimal Routing**: Jupiter Aggregator integration for best execution
4. **State Persistence**: Portfolio state maintained across restarts
5. **Error Resilience**: Comprehensive error handling and logging

The system is designed to execute the learned strategy faithfully while protecting capital through position limits, stop losses, and slippage controls. For details on specific components, see [Strategy Manager Configuration](#6.1) and [Execution Layer and Jupiter Integration](#6.2).

**Sources:** strategy_manager/config.py, execution/jupiter.py, execution/config.py, Diagrams 1-4 from high-level overview

---


<!-- source: DeepWiki mcp.deepwiki.com · repo imbue-bit/AlphaGPT · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CATREADME.md](CATREADME.md)
- [README.md](README.md)
- [dashboard/app.py](dashboard/app.py)
- [dashboard/data_service.py](dashboard/data_service.py)
- [dashboard/visualizer.py](dashboard/visualizer.py)
- [model_core/alphagpt.py](model_core/alphagpt.py)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)
- [times.py](times.py)

</details>



## Purpose and Scope

This page presents the high-level system architecture of AlphaGPT, documenting the four primary functional layers and their interactions. The architecture emphasizes a clean separation between offline strategy discovery (research/training) and online trading execution (production).

For detailed information about specific subsystems, see:
- Data ingestion and storage: [Data Pipeline](#3)
- Model training and formula generation: [Model Core: AlphaGPT Training System](#4)
- Trading execution on Solana: [Production Execution System](#6)
- Dashboard and monitoring: [Dashboard and Monitoring](#7)

**Sources:** [CATREADME.md:1-67](), [README.md:1-40]()

---

## Four-Layer Architecture

AlphaGPT is organized into four functional layers that operate with distinct responsibilities and minimal coupling:

```mermaid
graph TB
    subgraph Layer1["Data Pipeline Layer"]
        BirdeyeProvider["BirdeyeProvider"]
        DexScreenerProvider["DexScreenerProvider"]
        PostgreSQL[("PostgreSQL<br/>TimescaleDB")]
        
        BirdeyeProvider --> PostgreSQL
        DexScreenerProvider --> PostgreSQL
    end
    
    subgraph Layer2["Research & Training Layer"]
        FeatureEngineer["FeatureEngineer<br/>AdvancedFactorEngineer"]
        AlphaGPTModel["AlphaGPT Model<br/>LoopedTransformer"]
        AlphaEngine["AlphaEngine<br/>Training Orchestration"]
        StackVM["StackVM<br/>Formula Execution"]
        MemeBacktest["MemeBacktest<br/>Sortino Evaluation"]
        
        FeatureEngineer --> AlphaGPTModel
        AlphaGPTModel --> AlphaEngine
        AlphaEngine --> StackVM
        StackVM --> MemeBacktest
        MemeBacktest --> AlphaEngine
    end
    
    subgraph Layer3["Production Execution Layer"]
        StrategyManager["StrategyManager<br/>StrategyConfig"]
        JupiterAggregator["JupiterAggregator<br/>DEX Routing"]
        PortfolioState[("portfolio_state.json")]
        
        StrategyManager --> JupiterAggregator
        JupiterAggregator --> PortfolioState
    end
    
    subgraph Layer4["Monitoring & Control Layer"]
        DashboardService["DashboardService"]
        StreamlitApp["Streamlit Dashboard<br/>app.py"]
        
        DashboardService --> StreamlitApp
    end
    
    PostgreSQL -->|"Historical OHLCV"| FeatureEngineer
    AlphaEngine -->|"best_meme_strategy.json"| StrategyManager
    PostgreSQL -->|"Real-time Data"| StrategyManager
    PostgreSQL -->|"Market Overview"| DashboardService
    PortfolioState -->|"Position Status"| DashboardService
    DashboardService -.->|"STOP_SIGNAL"| StrategyManager
```

**Layer 1: Data Pipeline** - Abstracts external APIs (Birdeye, DexScreener) through provider interfaces and persists market data to PostgreSQL/TimescaleDB.

**Layer 2: Research & Training** - Generates trading formulas using a Transformer-based reinforcement learning approach. Feature engineering transforms OHLCV data into normalized factors, which feed into the `AlphaGPT` model. The `AlphaEngine` orchestrates formula generation, execution via `StackVM`, and evaluation via `MemeBacktest`.

**Layer 3: Production Execution** - Consumes the trained strategy formula and executes trades on Solana via `JupiterAggregator`. The `StrategyManager` applies risk controls and position sizing.

**Layer 4: Monitoring & Control** - Provides real-time visibility through a Streamlit dashboard. The `DashboardService` aggregates data from all layers and supports emergency shutdown via `STOP_SIGNAL`.

**Sources:** [CATREADME.md:5-11](), [dashboard/app.py:1-111](), [dashboard/data_service.py:1-82]()

---

## Data Flow and Processing Pipeline

The following diagram illustrates how data flows through the complete system, from external APIs through training to production execution:

```mermaid
flowchart TD
    Start([Solana Blockchain Activity])
    
    subgraph DataIngestion["Data Ingestion"]
        Birdeye["Birdeye API<br/>trending_tokens, token_history"]
        DexScreener["DexScreener API<br/>token_details_batch"]
    end
    
    subgraph Storage["Persistent Storage"]
        DB[("PostgreSQL/TimescaleDB<br/>tables: ohlcv, tokens")]
        BestStrategy["best_meme_strategy.json"]
        Portfolio["portfolio_state.json"]
        TrainingHistory["training_history.json"]
    end
    
    subgraph FeatureGen["Feature Generation"]
        RawFeatures["Raw OHLCV:<br/>open, high, low, close, volume"]
        FeatureEng["FeatureEngineer.compute<br/>or<br/>AdvancedFactorEngineer.compute"]
        NormalizedFactors["Normalized Factors<br/>6D or 12D tensors"]
    end
    
    subgraph Training["Training Loop (Offline)"]
        ModelForward["AlphaGPT.forward<br/>Generate formula tokens"]
        VMExec["StackVM.execute<br/>Interpret formula"]
        Backtest["MemeBacktest.run<br/>Compute Sortino ratio"]
        Optimize["AdamW + LoRD<br/>Update model weights"]
    end
    
    subgraph Production["Production Execution (Online)"]
        LoadStrategy["Load formula from JSON"]
        VMExecProd["StackVM.execute<br/>Real-time scoring"]
        RiskCheck["StrategyConfig checks:<br/>MAX_OPEN_POSITIONS<br/>STOP_LOSS_PCT"]
        Jupiter["JupiterAggregator.swap<br/>Execute on Solana"]
    end
    
    subgraph Monitor["Monitoring"]
        Dashboard["DashboardService<br/>+ Streamlit UI"]
        StopSignal["STOP_SIGNAL file"]
    end
    
    Start --> Birdeye
    Start --> DexScreener
    Birdeye --> DB
    DexScreener --> DB
    
    DB --> RawFeatures
    RawFeatures --> FeatureEng
    FeatureEng --> NormalizedFactors
    
    NormalizedFactors --> ModelForward
    ModelForward --> VMExec
    VMExec --> Backtest
    Backtest --> Optimize
    Optimize --> ModelForward
    Backtest -->|"Best formula"| BestStrategy
    
    BestStrategy --> LoadStrategy
    DB --> LoadStrategy
    LoadStrategy --> VMExecProd
    VMExecProd --> RiskCheck
    RiskCheck --> Jupiter
    Jupiter --> Portfolio
    
    DB --> Dashboard
    Portfolio --> Dashboard
    BestStrategy --> Dashboard
    TrainingHistory --> Dashboard
    Dashboard -.->|"Emergency"| StopSignal
    StopSignal -.-> RiskCheck
```

**Key Data Transformations:**

| Stage | Input | Transform | Output | Location |
|-------|-------|-----------|--------|----------|
| Ingestion | Blockchain events | API calls | Raw OHLCV records | [data_pipeline/providers/]() |
| Storage | Raw OHLCV | Insert/Update | TimescaleDB rows | [data_pipeline/]() |
| Feature Engineering | OHLCV arrays | `robust_norm`, indicators | 6D or 12D tensors | [model_core/factors.py]() |
| Formula Generation | Feature tensors | Transformer forward pass | Token sequences | [model_core/alphagpt.py:252-270]() |
| Formula Execution | Token sequences | StackVM interpretation | Factor values (signals) | [model_core/engine.py]() |
| Backtesting | Factor values | Position simulation | Sortino ratio | [model_core/engine.py]() |
| Production Scoring | Real-time features | StackVM execution | Entry/exit signals | [strategy_manager/]() |
| Trade Execution | Signals + portfolio | Jupiter API calls | Blockchain transactions | [execution/jupiter.py]() |

**Sources:** [CATREADME.md:13-18](), [model_core/alphagpt.py:1-270]()

---

## Critical Artifacts and State Management

The architecture uses JSON files as the primary mechanism for persisting state and communicating between training and production systems:

### best_meme_strategy.json

**Purpose:** Bridges the Research/Training layer to the Production Execution layer.

**Structure:**
```json
{
  "formula_tokens": [3, 8, 0, 2, ...],
  "sortino_score": 2.47,
  "vocab": ["RET", "VOL", "V_CHG", ...],
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Generation:** Created by `AlphaEngine` during training when a formula achieves the highest Sortino ratio on backtested data.

**Consumption:** Loaded by `StrategyManager` at startup to determine which tokens to buy/sell based on real-time market data.

**Location:** Root directory (not version-controlled per [.gitignore:44-45]())

### portfolio_state.json

**Purpose:** Maintains current position state for the production execution system.

**Typical Structure:**
```json
{
  "token_address_1": {
    "symbol": "BONK",
    "entry_price": 0.0000123,
    "amount_held": 1000000,
    "highest_price": 0.0000156,
    "is_moonbag": false,
    "entry_time": "2024-01-14T08:15:00Z"
  }
}
```

**Updates:** Modified by the execution layer after each trade and by the strategy manager when implementing trailing stops or moonbagging.

**Consumption:** Read by `DashboardService` for display and by `StrategyManager` for position limit checks.

### training_history.json

**Purpose:** Logs training metrics over time (optional, for research analysis).

**Updates:** Appended during `AlphaEngine` training iterations.

### STOP_SIGNAL

**Purpose:** Emergency shutdown mechanism.

**Trigger:** Created by dashboard "EMERGENCY STOP" button ([dashboard/app.py:45-48]()).

**Effect:** Checked by `StrategyManager` main loop to halt trading operations gracefully.

**Sources:** [dashboard/app.py:45-48](), [dashboard/data_service.py:41-53](), [CATREADME.md:63]()

---

## Technology Stack Mapping to Layers

The following diagram maps specific libraries and frameworks to their architectural roles:

```mermaid
graph TB
    subgraph External["External Services"]
        BirdeyeAPI["Birdeye REST API"]
        DexScreenerAPI["DexScreener REST API"]
        SolanaRPC["Solana RPC<br/>QuickNode"]
        JupiterAPI["Jupiter Aggregator API"]
    end
    
    subgraph PythonStack["Python Runtime Environment"]
        subgraph ML["Deep Learning Stack"]
            PyTorch["PyTorch 2.0+<br/>Model training & inference"]
            NumPy["NumPy<br/>Numerical arrays"]
        end
        
        subgraph Data["Data Processing"]
            Pandas["Pandas<br/>DataFrame manipulation"]
            SQLAlchemy["SQLAlchemy<br/>ORM layer"]
            AsyncPG["asyncpg<br/>Async PostgreSQL driver"]
        end
        
        subgraph Blockchain["Blockchain SDK"]
            SolanaPy["solana-py<br/>Transaction building"]
            Solders["solders<br/>Rust bindings"]
            Base58["base58<br/>Address encoding"]
        end
        
        subgraph Web["Web & API"]
            AIOHTTP["aiohttp<br/>Async HTTP client"]
            Streamlit["Streamlit<br/>Dashboard framework"]
            Plotly["Plotly<br/>Interactive charts"]
        end
        
        subgraph Infra["Infrastructure"]
            Loguru["loguru<br/>Structured logging"]
            DotEnv["python-dotenv<br/>Environment config"]
            TQDM["tqdm<br/>Progress bars"]
        end
    end
    
    subgraph Persistence["Persistence Layer"]
        PostgresDB[("PostgreSQL + TimescaleDB<br/>Time-series optimization")]
        JSONFiles["JSON State Files<br/>best_meme_strategy.json<br/>portfolio_state.json"]
        LogFiles["Log Files<br/>strategy.log"]
    end
    
    BirdeyeAPI -.->|"API calls"| AIOHTTP
    DexScreenerAPI -.->|"API calls"| AIOHTTP
    JupiterAPI -.->|"API calls"| AIOHTTP
    SolanaRPC -.->|"RPC calls"| SolanaPy
    
    AIOHTTP --> Pandas
    Pandas --> AsyncPG
    AsyncPG --> PostgresDB
    SQLAlchemy --> PostgresDB
    
    PostgresDB --> NumPy
    NumPy --> PyTorch
    PyTorch --> JSONFiles
    
    SolanaPy --> Solders
    Solders --> Base58
    
    JSONFiles --> Streamlit
    PostgresDB --> Streamlit
    Pandas --> Plotly
    Plotly --> Streamlit
    
    PyTorch -.->|"uses"| Loguru
    SolanaPy -.->|"uses"| Loguru
    AIOHTTP -.->|"uses"| Loguru
    Loguru --> LogFiles
    
    DotEnv -.->|"configures"| PyTorch
    DotEnv -.->|"configures"| SolanaPy
    DotEnv -.->|"configures"| AsyncPG
```

**Key Dependency Roles:**

| Library | Version | Primary Use | Layer |
|---------|---------|-------------|-------|
| `torch` | ≥2.0.0 | Transformer model training, autograd | Research/Training |
| `solana` | ≥0.30.0 | Transaction creation, RPC communication | Production Execution |
| `asyncpg` | ≥0.28.0 | Async database I/O | Data Pipeline |
| `aiohttp` | ≥3.9.0 | Non-blocking API calls to Birdeye/Jupiter | Data Pipeline, Execution |
| `streamlit` | ≥1.28.0 | Web UI framework | Monitoring |
| `plotly` | ≥5.17.0 | Chart rendering | Monitoring |
| `sqlalchemy` | ≥2.0.0 | Database ORM | Data Pipeline, Monitoring |
| `pandas` | ≥2.0.0 | Data transformation | All layers |

**Sources:** [requirements.txt:1-50](), [requirements-optional.txt:1-12]()

---

## Separation of Concerns: Research vs Production

The architecture enforces a strict boundary between experimental research and production trading systems:

```mermaid
graph LR
    subgraph Research["Research Track<br/>(Experimental)"]
        TimesScript["times.py<br/>Chinese stock market<br/>Tushare API"]
        LordExperiment["lord/experiment.py<br/>Grokking studies<br/>LoRD regularization"]
        PaperAssets["paper/<br/>Academic references"]
    end
    
    subgraph Core["Core Model Development"]
        ModelCore["model_core/<br/>AlphaGPT training"]
        Factors["factors.py<br/>Feature engineering"]
        Engine["engine.py<br/>Training orchestration"]
        OpsConfig["ops.py<br/>Operator definitions"]
    end
    
    subgraph Prod["Production Track<br/>(Live Trading)"]
        DataPipeline["data_pipeline/<br/>Birdeye, DexScreener"]
        StrategyMgr["strategy_manager/<br/>Risk controls"]
        Execution["execution/<br/>Jupiter integration"]
        Dashboard["dashboard/<br/>Monitoring UI"]
    end
    
    TimesScript -.->|"Validates approach"| ModelCore
    LordExperiment -.->|"Provides LoRD method"| ModelCore
    PaperAssets -.->|"Theoretical foundation"| ModelCore
    
    ModelCore --> BestStrategy["best_meme_strategy.json<br/>(Artifact Bridge)"]
    
    BestStrategy --> StrategyMgr
    DataPipeline --> StrategyMgr
    StrategyMgr --> Execution
    Execution --> Dashboard
    DataPipeline --> Dashboard
```

### Research Components (Not in Production Path)

**times.py** - Proof-of-concept implementation using Chinese stock market data via Tushare API. Validates that the formula generation and StackVM execution approach works on traditional markets before applying to crypto. Uses similar `AlphaGPT` architecture but with different data sources.

**lord/experiment.py** - Isolated experiments on grokking phenomena using modular addition tasks. Develops and validates the `NewtonSchulzLowRankDecay` regularization technique that is later integrated into the main model training.

**paper/** - Contains academic references and research documentation (e.g., differential game framework for AMM liquidity mentioned in [README.md:7]()).

These components operate independently and do not share runtime dependencies with production systems. They inform the core model development but can be modified or removed without affecting live trading.

### Core Model Development

The `model_core/` package serves as the integration point where research insights are formalized into the production-ready training system. It consumes:
- Feature engineering methodologies validated in research
- LoRD regularization from `lord/experiment.py`
- Operator definitions refined through experimentation

And produces:
- `best_meme_strategy.json` as the sole output artifact consumed by production

### Production Track

Production systems (`data_pipeline/`, `strategy_manager/`, `execution/`, `dashboard/`) are isolated from research code. They:
- Never import from `times.py` or `lord/`
- Only consume the `best_meme_strategy.json` artifact
- Maintain separate dependency trees (e.g., production uses `solana-py`, research uses `tushare`)

**Benefits of Separation:**
1. **Research Velocity** - Experimental code can iterate rapidly without production stability concerns
2. **Production Reliability** - Live trading system has minimal dependencies and attack surface
3. **Independent Deployment** - Training can run on GPU-equipped machines while execution runs on lightweight cloud instances
4. **Audit Trail** - The JSON artifact provides a clear versioned handoff point

**Sources:** [CATREADME.md:60-66](), [times.py:1-469](), [README.md:1-40](), [.gitignore:44-45]()

---

## Component Interaction Patterns

### Training Mode Interaction

```mermaid
sequenceDiagram
    participant DB as PostgreSQL
    participant FE as FeatureEngineer
    participant AG as AlphaGPT
    participant VM as StackVM
    participant BT as MemeBacktest
    participant Opt as AdamW+LoRD
    
    DB->>FE: Fetch historical OHLCV
    FE->>FE: robust_norm(features)
    FE->>AG: 6D or 12D tensors
    
    loop Training Iterations
        AG->>AG: Generate formula tokens
        AG->>VM: Token sequence
        VM->>VM: Execute formula (Polish notation)
        VM->>BT: Factor values
        BT->>BT: Simulate positions
        BT->>BT: Compute Sortino ratio
        BT->>Opt: Reward signal
        Opt->>AG: Update weights
    end
    
    AG->>File: Save best_meme_strategy.json
```

### Production Mode Interaction

```mermaid
sequenceDiagram
    participant API as Birdeye/DexScreener
    participant DB as PostgreSQL
    participant SM as StrategyManager
    participant VM as StackVM
    participant JA as JupiterAggregator
    participant Solana as Solana RPC
    
    loop Every Scan Cycle
        API->>DB: Push latest OHLCV
        SM->>File: Load best_meme_strategy.json
        SM->>DB: Fetch top N tokens
        SM->>VM: Execute formula on live data
        VM->>SM: Signal scores
        
        alt Signal > threshold & passes risk checks
            SM->>JA: get_quote(token_pair)
            JA->>SM: Quote with price impact
            SM->>JA: get_swap_tx(quote)
            JA->>SM: Unsigned transaction
            SM->>SM: Sign with PAYER_KEYPAIR
            SM->>Solana: Submit transaction
            Solana->>SM: Confirmation signature
            SM->>File: Update portfolio_state.json
        end
    end
```

**Sources:** [model_core/alphagpt.py:221-270](), [model_core/engine.py](), [execution/jupiter.py]()

---

## Scalability and Extension Points

The architecture supports several extension mechanisms:

### Adding New Features

New factors can be added to `FeatureEngineer` or `AdvancedFactorEngineer` without modifying the model. The vocabulary size is dynamic, and the training process will automatically explore new feature combinations.

**Extension Point:** [model_core/factors.py]()

### Adding New Operators

The `OPS_CONFIG` list in [model_core/ops.py]() defines available operations. New operators require:
1. Add `(name, lambda, arity)` tuple to `OPS_CONFIG`
2. StackVM will automatically support the new operator
3. Model will learn when to use it during training

**Extension Point:** [model_core/ops.py]()

### Supporting New DEXs

The `JupiterAggregator` class can be extended or replaced with other DEX aggregators by implementing the same interface:
- `get_quote(input_mint, output_mint, amount)`
- `get_swap_tx(quote_response)`

**Extension Point:** [execution/jupiter.py]()

### Alternative Backtesting Metrics

The `MemeBacktest` class can be subclassed to use different performance metrics beyond Sortino ratio (e.g., Calmar ratio, Information ratio).

**Extension Point:** [model_core/engine.py]()

**Sources:** [CATREADME.md:25-59](), [model_core/ops.py]()

---


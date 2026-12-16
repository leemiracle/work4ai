<!-- source: DeepWiki mcp.deepwiki.com · repo imbue-bit/AlphaGPT · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a high-level introduction to the AlphaGPT repository, an algorithmic trading system that uses reinforcement learning and Transformer-based models to discover and execute trading strategies for Solana meme tokens. The system employs policy gradient methods to train a neural network (`AlphaGPT`) that generates mathematical formulas in Polish notation, which are then evaluated via backtesting and executed on-chain through the Jupiter DEX aggregator.

For detailed information about specific subsystems, see:
- Data ingestion and storage: [Data Pipeline](#3)
- Model architecture and training: [Model Core: AlphaGPT Training System](#4)
- Live trading execution: [Production Execution System](#6)
- Monitoring and control: [Dashboard and Monitoring](#7)

**Sources**: [README.md](), high-level diagrams provided

## System Purpose

AlphaGPT addresses the challenge of discovering profitable trading strategies in the high-volatility Solana meme token market. Traditional approaches rely on hand-crafted technical indicators and fixed rule sets. AlphaGPT instead uses a Transformer model to automatically learn profitable combinations of market factors through reinforcement learning, generating mathematical formulas that combine signals like price momentum, volume, liquidity, and volatility.

The system operates in two distinct modes:

1. **Training Mode (Offline)**: The `AlphaGPT` model generates candidate trading formulas, which are executed by `StackVM` and evaluated by `MemeBacktest` using Sortino ratio. Policy gradients optimize the model to generate increasingly profitable formulas.

2. **Production Mode (Online)**: The best discovered formula (stored in `best_meme_strategy.json`) is loaded and applied to real-time market data to generate trading signals, which are executed on-chain via the `JupiterAggregator`.

**Sources**: [README.md](), high-level diagrams, [requirements.txt]()

## Core Architecture Overview

```mermaid
graph TB
    subgraph External["External APIs & Blockchain"]
        BIRDEYE["Birdeye API"]
        DEXSCREENER["DexScreener API"]
        SOLANA_RPC["Solana RPC"]
        JUPITER["Jupiter Aggregator"]
    end
    
    subgraph DataLayer["Data Pipeline Layer"]
        PROVIDERS["data_pipeline/providers/<br/>BirdeyeProvider<br/>DexScreenerProvider"]
        POSTGRES[("PostgreSQL<br/>ohlcv table<br/>tokens table")]
    end
    
    subgraph Research["Research & Training Layer"]
        FACTORS["model_core/factors.py<br/>FeatureEngineer<br/>AdvancedFactorEngineer"]
        ALPHAGPT["model_core/alphagpt.py<br/>AlphaGPT<br/>LoopedTransformer"]
        ENGINE["model_core/engine.py<br/>AlphaEngine<br/>MemeBacktest"]
        STRATEGY["best_meme_strategy.json"]
    end
    
    subgraph Production["Production Execution Layer"]
        CONFIG["strategy_manager/config.py<br/>StrategyConfig"]
        EXEC["execution/jupiter.py<br/>JupiterAggregator"]
        PORTFOLIO["portfolio_state.json"]
    end
    
    subgraph Monitor["Monitoring Layer"]
        DASHBOARD["dashboard/app.py<br/>Streamlit Dashboard"]
    end
    
    BIRDEYE --> PROVIDERS
    DEXSCREENER --> PROVIDERS
    PROVIDERS --> POSTGRES
    
    POSTGRES --> FACTORS
    FACTORS --> ALPHAGPT
    ALPHAGPT --> ENGINE
    ENGINE --> STRATEGY
    
    STRATEGY --> CONFIG
    POSTGRES --> CONFIG
    CONFIG --> EXEC
    EXEC --> JUPITER
    EXEC --> SOLANA_RPC
    EXEC --> PORTFOLIO
    
    POSTGRES --> DASHBOARD
    PORTFOLIO --> DASHBOARD
    STRATEGY --> DASHBOARD
```

**Key Data Flow**: Market data flows from external APIs through provider abstractions into PostgreSQL. During training, historical data is transformed by feature engineering into normalized factors, fed to the `AlphaGPT` model, which generates formulas evaluated by `AlphaEngine`. The best formula is saved to `best_meme_strategy.json`. In production, this formula is loaded by `StrategyConfig`, applied to real-time data, and trades are executed via `JupiterAggregator`, with state persisted to `portfolio_state.json`. The Streamlit dashboard monitors all layers.

**Sources**: [requirements.txt](), high-level diagrams provided

## Key System Components

### Data Pipeline

The data pipeline abstracts multiple external APIs through a unified provider interface defined in `data_pipeline/providers/base.py`. Implementations include:

| Provider | Source API | Data Provided |
|----------|-----------|---------------|
| `BirdeyeProvider` | Birdeye API | Trending tokens, OHLCV history, token metrics |
| `DexScreenerProvider` | DexScreener API | Token pair details, liquidity data |

Data is stored in PostgreSQL with two primary tables:
- `ohlcv`: Time-series market data (open, high, low, close, volume)
- `tokens`: Token metadata (address, symbol, name, FDV)

**Sources**: [requirements.txt:20-21](), [requirements.txt:24](), high-level diagrams

### Model Core (Research & Training)

The `model_core/` directory contains the reinforcement learning system:

**Component Breakdown**:

```mermaid
graph LR
    RAW["Raw OHLCV Data"] --> FE["factors.py<br/>FeatureEngineer"]
    FE --> FEATURES["6D or 12D<br/>Feature Tensors"]
    FEATURES --> MODEL["alphagpt.py<br/>AlphaGPT Model"]
    MODEL --> FORMULA["Polish Notation<br/>Formula Tokens"]
    FORMULA --> VM["engine.py<br/>StackVM"]
    VM --> BACKTEST["engine.py<br/>MemeBacktest"]
    BACKTEST --> REWARD["Sortino Ratio"]
    REWARD --> OPT["AdamW + LoRD<br/>Optimizers"]
    OPT --> MODEL
    BACKTEST --> OUTPUT["best_meme_strategy.json"]
```

| Component | File | Purpose |
|-----------|------|---------|
| Feature Engineering | `model_core/factors.py` | Transforms raw OHLCV into normalized features using robust statistics |
| AlphaGPT Model | `model_core/alphagpt.py` | Transformer with `LoopedTransformer`, `MTPHead`, and LoRD regularization |
| Training Engine | `model_core/engine.py` | Orchestrates training loop with `AlphaEngine`, `StackVM`, and `MemeBacktest` |
| Formula Execution | `model_core/engine.py` | `StackVM` interprets Polish notation formulas using `OPS_CONFIG` vocabulary |

The output artifact `best_meme_strategy.json` contains the optimized trading formula discovered during training.

**Sources**: [requirements.txt:14-16](), high-level diagrams

### Production Execution

The production system consumes the trained strategy and executes trades:

| Component | File | Purpose |
|-----------|------|---------|
| Strategy Configuration | `strategy_manager/config.py` | `StrategyConfig` defines position limits, stop-loss, take-profit |
| DEX Integration | `execution/jupiter.py` | `JupiterAggregator` routes trades through Jupiter API |
| Portfolio State | `portfolio_state.json` | Persists open positions, PnL, transaction history |

The execution flow: Load formula → Compute signals via `StackVM` → Apply risk checks from `StrategyConfig` → Execute via `JupiterAggregator` → Submit to Solana RPC → Update `portfolio_state.json`.

**Sources**: [requirements.txt:33-37](), high-level diagrams

### Monitoring & Dashboard

The Streamlit dashboard (`dashboard/app.py`) provides:
- Real-time portfolio metrics and PnL visualization
- Market scanner showing trending tokens
- Strategy performance monitoring
- Emergency stop button for immediate trading halt
- Log viewer for `strategy.log`

**Sources**: [requirements.txt:39-41](), high-level diagrams

## Technology Stack Overview

```mermaid
graph TB
    subgraph DL["Deep Learning"]
        TORCH["PyTorch 2.0+"]
        NUMPY["NumPy"]
    end
    
    subgraph Blockchain["Blockchain"]
        SOLANA["solana-py"]
        SOLDERS["solders"]
        BASE58["base58"]
    end
    
    subgraph Data["Data Storage"]
        POSTGRES["PostgreSQL"]
        ASYNCPG["asyncpg"]
        SQLALCHEMY["SQLAlchemy"]
        PANDAS["Pandas"]
    end
    
    subgraph Network["Networking"]
        AIOHTTP["aiohttp"]
    end
    
    subgraph UI["User Interface"]
        STREAMLIT["Streamlit"]
        PLOTLY["Plotly"]
    end
    
    subgraph Utils["Utilities"]
        DOTENV["python-dotenv"]
        LOGURU["loguru"]
        TQDM["tqdm"]
    end
    
    TORCH --> NUMPY
    SOLANA --> SOLDERS
    ASYNCPG --> POSTGRES
    SQLALCHEMY --> POSTGRES
    PANDAS --> POSTGRES
    AIOHTTP --> Network
    STREAMLIT --> PLOTLY
```

**Core Dependencies by Category**:

| Category | Libraries | Version Requirements |
|----------|-----------|---------------------|
| Deep Learning | PyTorch, NumPy | torch>=2.0.0, numpy>=1.24.0 |
| Blockchain | solana, solders, base58 | solana>=0.30.0, solders>=0.18.0 |
| Database | PostgreSQL, asyncpg, SQLAlchemy, Pandas | asyncpg>=0.28.0, sqlalchemy>=2.0.0 |
| Networking | aiohttp | aiohttp>=3.9.0 |
| Dashboard | Streamlit, Plotly | streamlit>=1.28.0, plotly>=5.17.0 |
| Configuration | python-dotenv, loguru | dotenv>=1.0.0, loguru>=0.7.0 |

**Python Version**: Requires Python 3.10+, recommended 3.11.

**Sources**: [requirements.txt:1-45]()

## Repository Structure

The repository is organized into distinct functional layers:

```
AlphaGPT/
├── data_pipeline/          # Data ingestion and storage
│   └── providers/          # API abstractions (Birdeye, DexScreener)
├── model_core/             # Training system
│   ├── alphagpt.py        # Transformer model
│   ├── engine.py          # Training engine, StackVM, backtest
│   └── factors.py         # Feature engineering
├── execution/              # Production trading
│   └── jupiter.py         # Jupiter DEX integration
├── strategy_manager/       # Risk management
│   └── config.py          # StrategyConfig parameters
├── dashboard/              # Monitoring interface
│   ├── app.py             # Streamlit application
│   └── visualizer.py      # Chart generation
├── lord/                   # Experimental: LoRD regularization research
│   └── experiment.py
├── times.py                # Experimental: Chinese stock market validation
├── best_meme_strategy.json # Trained strategy artifact
├── portfolio_state.json    # Current portfolio state
└── requirements.txt        # Python dependencies
```

**Primary Entry Points**:

| Script | Purpose |
|--------|---------|
| `model_core/alphagpt.py` | Training mode: Discover trading strategies |
| `execution/jupiter.py` | Production mode: Execute live trades |
| `dashboard/app.py` | Monitoring mode: Launch Streamlit dashboard |
| `times.py` | Research mode: Validate on Chinese stocks |
| `lord/experiment.py` | Research mode: Study LoRD regularization |

**Sources**: [README.md](), [requirements.txt](), [requirements-optional.txt](), [.gitignore]()

## Research vs Production Separation

AlphaGPT maintains a clear separation between experimental research and production trading:

```mermaid
graph LR
    subgraph Research["Research Components"]
        TIMES["times.py<br/>Chinese Stock Validation"]
        LORD["lord/experiment.py<br/>LoRD Grokking Research"]
        CORE["model_core/<br/>Strategy Training"]
    end
    
    subgraph Bridge["Artifact"]
        JSON["best_meme_strategy.json"]
    end
    
    subgraph Production["Production Components"]
        STRAT["strategy_manager/<br/>Risk Management"]
        EXEC["execution/<br/>Live Trading"]
        DASH["dashboard/<br/>Monitoring"]
    end
    
    TIMES -.->|"Validation Insights"| CORE
    LORD -.->|"Regularization Method"| CORE
    CORE --> JSON
    JSON --> STRAT
    STRAT --> EXEC
    EXEC --> DASH
```

**Research Components** (dotted lines indicate influence, not direct data flow):
- `times.py`: Validates the core algorithm using Tushare API and Chinese stock market data
- `lord/experiment.py`: Explores grokking phenomena and develops `NewtonSchulzLowRankDecay` regularization
- Dependencies: `requirements-optional.txt` (matplotlib, seaborn, tushare)

**Production Components**:
- `strategy_manager/`: Consumes `best_meme_strategy.json` and applies risk parameters
- `execution/`: Executes trades via Jupiter and Solana
- `dashboard/`: Monitors live system state
- Dependencies: `requirements.txt` (core dependencies only)

This architecture allows rapid iteration on research questions without risking production capital.

**Sources**: [requirements.txt](), [requirements-optional.txt:1-12](), high-level diagrams

## Environment Configuration

The system uses `python-dotenv` to load configuration from `.env` files (excluded from version control via `.gitignore`):

**Required Environment Variables** (typical setup):

| Variable | Purpose | Example |
|----------|---------|---------|
| `BIRDEYE_API_KEY` | Birdeye API authentication | `your_api_key_here` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@localhost/alphagpt` |
| `SOLANA_RPC_URL` | Solana RPC endpoint | `https://api.mainnet-beta.solana.com` |
| `PAYER_KEYPAIR` | Wallet private key (base58) | `your_private_key_here` |
| `JUPITER_API_URL` | Jupiter Aggregator endpoint | `https://quote-api.jup.ag/v6` |

**Security Note**: The `.gitignore` explicitly excludes `.env` and `.env.local` to prevent credential leakage.

**Sources**: [requirements.txt:26-27](), [.gitignore:43-45]()

## Getting Started

**Installation**:
```bash
pip3 install -r requirements.txt
# For experimental scripts:
pip3 install -r requirements-optional.txt
```

**Typical Workflow**:

1. **Setup Database**: Initialize PostgreSQL with required tables
2. **Train Strategy**: Run `model_core/alphagpt.py` to generate `best_meme_strategy.json`
3. **Configure Risk**: Edit `strategy_manager/config.py` to set position limits
4. **Launch Dashboard**: Run `streamlit run dashboard/app.py` for monitoring
5. **Execute Trades**: Run production execution with the trained strategy

For detailed component documentation, see the subsystem pages linked at the top of this document.

**Sources**: [requirements.txt:3-10](), high-level diagrams

---


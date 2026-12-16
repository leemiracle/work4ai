<!-- source: DeepWiki mcp.deepwiki.com · repo nkaz001/hftbacktest · page 6 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [collector/Cargo.toml](collector/Cargo.toml)
- [connector/Cargo.toml](connector/Cargo.toml)
- [hftbacktest-derive/Cargo.toml](hftbacktest-derive/Cargo.toml)
- [hftbacktest/Cargo.toml](hftbacktest/Cargo.toml)

</details>



This document provides guidance for developers who want to contribute to or extend HftBacktest. It covers the project structure, build system, extension points, and development workflows. For information about using HftBacktest to develop trading strategies, see [Overview](#1). For details on implementing specific extensions like custom queue models or exchange connectors, see sections [Extending the Core](#6.4) and [Adding Exchange Connectors](#6.5) respectively.

## Overview of the Codebase

HftBacktest is implemented as a Rust workspace consisting of multiple crates:

- **hftbacktest**: Core library containing backtesting engine, market depth implementations, queue models, and live trading infrastructure [hftbacktest/Cargo.toml:2-10]().
- **hftbacktest-derive**: Procedural macro crate providing the `build_asset!` macro for generating model combinations [hftbacktest-derive/Cargo.toml:2-7]().
- **connector**: Exchange connector implementations for live trading (Binance, Bybit) [connector/Cargo.toml:2-10]().
- **collector**: WebSocket-based data collection tools for recording market data [collector/Cargo.toml:2-4]().

The Python bindings are generated from the Rust core using Maturin and ctypes FFI, exposing high-level functions while maintaining performance-critical code in Rust. The backtesting engine supports conditional compilation through feature flags, allowing users to build minimal binaries when certain functionality is not required.

## Workspace Structure

The following diagram shows the crate organization and their dependencies:

**Workspace Dependency Graph**

```mermaid
graph TB
    subgraph "Python Layer"
        PY_INIT["py-hftbacktest/__init__.py<br/>Public API"]
        PY_BINDING["py-hftbacktest/binding.py<br/>ctypes FFI"]
        PY_DATA["py-hftbacktest/data/<br/>Conversion Utilities"]
    end
    
    subgraph "Workspace Root"
        WORKSPACE["Cargo.toml<br/>Workspace Definition"]
    end
    
    subgraph "hftbacktest Crate"
        HFT_LIB["hftbacktest/lib.rs"]
        HFT_BACKTEST["hftbacktest/backtest/<br/>Backtesting Engine"]
        HFT_LIVE["hftbacktest/live/<br/>Live Trading"]
        HFT_DEPTH["hftbacktest/depth/<br/>Market Depth"]
        HFT_TYPES["hftbacktest/types/<br/>Data Types"]
        HFT_CARGO["hftbacktest/Cargo.toml<br/>Features: backtest, live, s3"]
    end
    
    subgraph "hftbacktest-derive Crate"
        DERIVE_LIB["hftbacktest-derive/lib.rs"]
        DERIVE_MACRO["build_asset! macro"]
        DERIVE_CARGO["hftbacktest-derive/Cargo.toml<br/>proc-macro = true"]
    end
    
    subgraph "connector Crate"
        CONN_LIB["connector/main.rs"]
        CONN_BINANCE["connector/binance/<br/>Binance Connector"]
        CONN_BYBIT["connector/bybit/<br/>Bybit Connector"]
        CONN_CARGO["connector/Cargo.toml<br/>Features: binancefutures, binancespot, bybit"]
    end
    
    subgraph "collector Crate"
        COLL_LIB["collector/main.rs"]
        COLL_BINANCE["collector/binance/<br/>Binance Collector"]
        COLL_BYBIT["collector/bybit/<br/>Bybit Collector"]
        COLL_CARGO["collector/Cargo.toml"]
    end
    
    WORKSPACE --> HFT_CARGO
    WORKSPACE --> DERIVE_CARGO
    WORKSPACE --> CONN_CARGO
    WORKSPACE --> COLL_CARGO
    
    HFT_LIB --> HFT_BACKTEST
    HFT_LIB --> HFT_LIVE
    HFT_LIB --> HFT_DEPTH
    HFT_LIB --> HFT_TYPES
    
    HFT_BACKTEST -.depends on.-> DERIVE_MACRO
    
    DERIVE_LIB --> DERIVE_MACRO
    
    CONN_LIB --> CONN_BINANCE
    CONN_LIB --> CONN_BYBIT
    CONN_LIB -.depends on.-> HFT_LIVE
    
    COLL_LIB --> COLL_BINANCE
    COLL_LIB --> COLL_BYBIT
    
    PY_INIT --> PY_BINDING
    PY_BINDING -.ctypes FFI.-> HFT_LIB
    PY_DATA -.uses.-> HFT_TYPES
```

Sources: [hftbacktest/Cargo.toml:1-59](), [connector/Cargo.toml:1-43](), [collector/Cargo.toml:1-24](), [hftbacktest-derive/Cargo.toml:1-17]()

## Feature Flags

The `hftbacktest` crate uses Cargo feature flags to support conditional compilation of different subsystems:

| Feature | Default | Dependencies | Purpose |
|---------|---------|--------------|---------|
| `backtest` | ✓ | zip, uuid, nom, hftbacktest-derive | Enables backtesting engine and data loading [hftbacktest/Cargo.toml:25]() |
| `live` | ✓ | chrono, tokio, futures-util, iceoryx2, rand, toml, serde | Enables live trading infrastructure [hftbacktest/Cargo.toml:26]() |
| `s3` | ✗ | aws-config, aws-sdk-s3, tokio | Enables S3 data source support [hftbacktest/Cargo.toml:27]() |

The `connector` crate uses feature flags to control which exchange implementations are compiled:

| Feature | Default | Purpose |
|---------|---------|---------|
| `binancefutures` | ✓ | Binance Futures connector [connector/Cargo.toml:8]() |
| `binancespot` | ✓ | Binance Spot connector [connector/Cargo.toml:9]() |
| `bybit` | ✓ | Bybit connector [connector/Cargo.toml:10]() |

This design allows building minimal binaries when only specific functionality is required. For example, a live trading deployment might disable the `backtest` feature to reduce binary size.

Sources: [hftbacktest/Cargo.toml:23-27](), [connector/Cargo.toml:6-10]()

## Build System

HftBacktest uses two different build systems depending on the target:

### Rust-only Build

Standard Cargo workflow for developing and testing Rust code:

```bash
# Build all crates
cargo build --release

# Run tests
cargo test

# Build specific features
cargo build --release --no-default-features --features backtest

# Build connector
cd connector
cargo build --release
```

### Python Package Build

Maturin is used to build Python wheels with Rust extensions. The CI/CD process is automated via GitHub Actions [.github/workflows/release-python.yml:6-198]().

```bash
# Install maturin
pip install maturin

# Build and install in development mode
maturin develop --release

# Build wheel
maturin build --release

# Build with specific features
maturin build --release --features s3
```

Maturin automatically handles:
- Compiling Rust code to a shared library
- Generating Python metadata
- Creating platform-specific wheels
- Installing into the Python environment

See [Project Structure](#6.1) for detailed information about module organization and [Build System](#6.2) for advanced build configuration.

Sources: [.github/workflows/release-python.yml:45-51](), [.readthedocs.yml:13-23](), [hftbacktest/Cargo.toml:1-59]()

## Core Extension Points

The following diagram maps the primary extension points in the codebase to the traits and types that developers can implement:

**Extension Points and Core Traits**

```mermaid
graph TB
    subgraph "Market Depth Extension"
        MD_TRAIT["MarketDepth trait<br/>hftbacktest/depth/mod.rs"]
        L2_TRAIT["L2MarketDepth trait<br/>hftbacktest/depth/mod.rs"]
        L3_TRAIT["L3MarketDepth trait<br/>hftbacktest/depth/mod.rs"]
        CUSTOM_DEPTH["Custom Implementation<br/>e.g., YourMarketDepth"]
    end
    
    subgraph "Queue Model Extension"
        QUEUE_TRAIT["QueueModel trait<br/>hftbacktest/backtest/models/queue.rs"]
        PROB_QUEUE["ProbQueueModel<br/>probability-based"]
        L3_QUEUE["L3QueueModel<br/>order-level"]
        CUSTOM_QUEUE["Custom Implementation<br/>e.g., YourQueueModel"]
    end
    
    subgraph "Exchange Processor Extension"
        PROC_TRAIT["Processor trait<br/>hftbacktest/backtest/proc/mod.rs"]
        LOCAL_PROC["LocalProcessor<br/>Trader state"]
        EXCH_PROC["Exchange Processor<br/>NoPartialFillExchange, PartialFillExchange"]
        CUSTOM_EXCH["Custom Implementation<br/>e.g., YourExchange"]
    end
    
    subgraph "Connector Extension"
        CONN_TRAIT["Connector trait<br/>hftbacktest/live/ipc.rs"]
        BINANCE_CONN["BinanceFuturesConnector<br/>connector/binance/futures.rs"]
        BYBIT_CONN["BybitConnector<br/>connector/bybit/mod.rs"]
        CUSTOM_CONN["Custom Implementation<br/>e.g., YourExchangeConnector"]
    end
    
    subgraph "Latency Model Extension"
        LATENCY_TRAIT["LatencyModel trait<br/>hftbacktest/backtest/models/latency.rs"]
        CONST_LAT["ConstantLatency"]
        INTERP_LAT["InterpOrderLatency"]
        CUSTOM_LAT["Custom Implementation<br/>e.g., YourLatencyModel"]
    end
    
    subgraph "Asset Type Extension"
        ASSET_TRAIT["AssetType trait<br/>hftbacktest/backtest/assettype.rs"]
        LINEAR_ASSET["LinearAsset"]
        INVERSE_ASSET["InverseAsset"]
        CUSTOM_ASSET["Custom Implementation<br/>e.g., YourAssetType"]
    end
    
    MD_TRAIT --> CUSTOM_DEPTH
    L2_TRAIT --> CUSTOM_DEPTH
    L3_TRAIT --> CUSTOM_DEPTH
    
    QUEUE_TRAIT --> CUSTOM_QUEUE
    QUEUE_TRAIT --> PROB_QUEUE
    QUEUE_TRAIT --> L3_QUEUE
    
    PROC_TRAIT --> CUSTOM_EXCH
    PROC_TRAIT --> LOCAL_PROC
    PROC_TRAIT --> EXCH_PROC
    
    CONN_TRAIT --> CUSTOM_CONN
    CONN_TRAIT --> BINANCE_CONN
    CONN_TRAIT --> BYBIT_CONN
    
    LATENCY_TRAIT --> CUSTOM_LAT
    LATENCY_TRAIT --> CONST_LAT
    LATENCY_TRAIT --> INTERP_LAT
    
    ASSET_TRAIT --> CUSTOM_ASSET
    ASSET_TRAIT --> LINEAR_ASSET
    ASSET_TRAIT --> INVERSE_ASSET
```

Sources: Based on trait definitions throughout the hftbacktest crate.

### Key Traits for Extension

The following traits define the primary interfaces for extending HftBacktest:

1. **MarketDepth**: Defines the interface for order book data structures. Implement this to create custom depth representations optimized for specific use cases.

2. **QueueModel**: Models queue position dynamics for fill simulation. Implement this to create custom queue behavior models based on market microstructure research.

3. **Processor**: Represents event processors (local or exchange). Implement this to create custom exchange behaviors or add new event types.

4. **Connector**: Defines the interface for live trading exchange connectors. Implement this to support new cryptocurrency exchanges or traditional markets.

5. **LatencyModel**: Models order transmission latency. Implement this to create sophisticated latency models based on network characteristics or exchange colocation.

6. **AssetType**: Defines position value and fee calculations. Implement this to support new asset types (e.g., options, bonds, forex).

See [Extending the Core](#6.4) for detailed implementation guides for each extension point.

## Development Workflow

The typical development workflow for contributing to or extending HftBacktest follows this pattern:

**Development and Testing Flow**

```mermaid
graph LR
    subgraph "Development"
        EDIT["Edit Rust Code<br/>hftbacktest/src/"]
        TEST["Run Tests<br/>cargo test"]
        BENCH["Run Benchmarks<br/>cargo bench"]
    end
    
    subgraph "Python Integration"
        BUILD["Build Python Package<br/>maturin develop"]
        PY_TEST["Run Python Tests<br/>pytest"]
        EXAMPLE["Test Examples<br/>examples/*.py"]
    end
    
    subgraph "Live Testing"
        CONNECTOR["Build Connector<br/>cargo build --bin connector"]
        COLLECTOR["Build Collector<br/>cargo build --bin collector"]
        PAPER["Paper Trading Test"]
    end
    
    subgraph "Release"
        DOCS["Generate Docs<br/>cargo doc"]
        WHEEL["Build Wheel<br/>maturin build"]
        PUBLISH["Publish to PyPI<br/>maturin publish"]
    end
    
    EDIT --> TEST
    TEST --> BENCH
    BENCH --> BUILD
    BUILD --> PY_TEST
    PY_TEST --> EXAMPLE
    EXAMPLE --> CONNECTOR
    CONNECTOR --> COLLECTOR
    COLLECTOR --> PAPER
    PAPER --> DOCS
    DOCS --> WHEEL
    WHEEL --> PUBLISH
```

Sources: Based on standard Rust and Python development practices and CI configuration [.github/workflows/release-python.yml:6-198]().

### Local Development Steps

1. **Clone and setup**:
   ```bash
   git clone https://github.com/nkaz001/hftbacktest.git
   cd hftbacktest
   ```

2. **Build Rust crates**:
   ```bash
   cargo build --release
   cargo test
   ```

3. **Install Python package in development mode**:
   ```bash
   cd py-hftbacktest
   maturin develop --release
   ```

4. **Run examples**:
   ```bash
   python examples/gridtrading_backtest.py
   ```

5. **Make changes and iterate**:
   - Edit Rust code in `hftbacktest/src/`
   - Run `cargo test` to verify correctness
   - Run `maturin develop` to rebuild Python bindings
   - Test changes using Python examples or custom scripts

## Code Organization Patterns

HftBacktest follows several organizational patterns that developers should understand:

### Trait-Based Polymorphism

The codebase extensively uses Rust traits to define interfaces and enable polymorphism. Key examples:

- `MarketDepth` trait with implementations: `HashMapMarketDepth`, `ROIVectorMarketDepth`, `BTreeMarketDepth`
- `Processor` trait with implementations: `LocalProcessor`, `NoPartialFillExchange`, `PartialFillExchange`
- `Bot` trait consumed by user strategies via the Python API

This pattern allows compile-time polymorphism for performance while maintaining flexibility.

### Procedural Macro Generation

The `build_asset!` macro in `hftbacktest-derive` generates all valid combinations of:
- Asset types (Linear, Inverse)
- Queue models (RiskAverse, Probability-based, L3FIFO)
- Exchange types (NoPartialFill, PartialFill, L3NoPartialFill)
- Latency models (Constant, Interpolated)

This approach provides type safety and performance while avoiding manual implementation of hundreds of combinations. See [Procedural Macros](#6.3) for details.

Sources: [hftbacktest-derive/Cargo.toml:11-16](), [hftbacktest/Cargo.toml:45]()

### Module Structure

The `hftbacktest` crate follows this module hierarchy:

```
hftbacktest/src/
├── backtest/           # Backtesting engine
│   ├── assettype.rs   # LinearAsset, InverseAsset traits
│   ├── data/          # Data readers (NpzReader, S3Reader)
│   ├── models/        # QueueModel, LatencyModel implementations
│   ├── proc/          # Processor implementations
│   ├── state.rs       # State management
│   └── mod.rs         # Asset, Backtest types
├── depth/             # Market depth implementations
│   ├── hashmapmarketdepth.rs
│   ├── btreemarketdepth.rs
│   ├── roivecmarketdepth.rs
│   └── mod.rs         # MarketDepth trait
├── live/              # Live trading infrastructure
│   ├── ipc.rs         # Iceoryx2 IPC, LiveRequest/LiveEvent
│   ├── bot.rs         # LiveBot implementation
│   └── mod.rs
├── types/             # Core data types
│   ├── event.rs       # Event structs
│   ├── order.rs       # Order, OrderRequest, OrderResponse
│   └── mod.rs
└── lib.rs             # Public API
```

This structure separates concerns and makes it clear where different functionality resides. When extending the system, new implementations should be added to the appropriate module.

## Testing Strategy

HftBacktest uses multiple testing approaches:

### Unit Tests

Located alongside implementation code using Rust's `#[cfg(test)]` pattern. These test individual functions and types in isolation.

### Integration Tests

The `examples/` directory contains integration tests that exercise the full system, including:
- Data loading and validation
- Backtesting with different configurations
- Order execution and fills
- Performance analysis

### Property-Based Testing

Critical components use property-based testing to verify invariants across many inputs. Examples include market depth consistency checks and order book integrity validation.

### Live Trading Tests

The connector implementations include tests that verify correct interaction with exchange APIs, though these typically run against testnet environments to avoid real trading.

See [Testing and CI/CD](#6.6) for detailed information about the continuous integration pipeline and release process.

## Contributing Guidelines

When contributing to HftBacktest:

1. **Preserve Performance**: Changes to hot paths should be benchmarked. The backtesting engine is performance-critical.

2. **Maintain Type Safety**: Leverage Rust's type system. Avoid `unsafe` unless absolutely necessary and thoroughly documented.

3. **Follow Conventions**: Use `rustfmt` for formatting and `clippy` for linting. Run `cargo fmt` and `cargo clippy` before committing.

4. **Document Public APIs**: All public functions, traits, and types should have documentation comments following the Rust doc comment conventions.

5. **Test Thoroughly**: Add unit tests for new functionality and ensure existing tests pass. For bug fixes, add regression tests.

6. **Consider Backward Compatibility**: Changes to the Python API should maintain backward compatibility when possible, or clearly document breaking changes.

For more detailed information on specific extension tasks, see:
- [Project Structure](#6.1) for detailed module organization
- [Procedural Macros](#6.3) for understanding the macro system
- [Extending the Core](#6.4) for implementing custom models
- [Adding Exchange Connectors](#6.5) for new exchange support

---


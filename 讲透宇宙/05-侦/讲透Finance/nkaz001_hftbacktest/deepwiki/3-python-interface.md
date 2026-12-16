<!-- source: DeepWiki mcp.deepwiki.com · repo nkaz001/hftbacktest · page 3 Python Interface · fetched 2026-11-12 -->

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-hftbacktest/hftbacktest/__init__.py](py-hftbacktest/hftbacktest/__init__.py)
- [py-hftbacktest/hftbacktest/binding.py](py-hftbacktest/hftbacktest/binding.py)
- [py-hftbacktest/pyproject.toml](py-hftbacktest/pyproject.toml)
- [py-hftbacktest/src/depth.rs](py-hftbacktest/src/depth.rs)
- [py-hftbacktest/src/fuse.rs](py-hftbacktest/src/fuse.rs)

</details>



## Purpose and Scope

This page provides an overview of the Python interface to HftBacktest, explaining how Python code interacts with the Rust core engine, the module structure, configuration objects, and builder functions. The Python interface is designed to provide a user-friendly configuration layer while enabling high-performance strategy execution through Numba JIT compilation.

For detailed information on specific topics, see:
- Getting started with example strategies: [Getting Started](#3.1)
- FFI implementation and ctypes bindings: [Python-Rust Integration](#3.2)
- Complete strategy API method reference: [Bot API Reference](#3.3)
- Market depth access patterns: [Market Depth API](#3.4)
- Data conversion and preprocessing: [Data Utilities](#3.5)

For general backtesting concepts and engine architecture, see [Backtesting](#2). For live trading deployment, see [Live Trading](#4).

## Module Structure

The `hftbacktest` Python package is organized into several modules that provide different aspects of functionality. The main entry point is `hftbacktest.__init__`, which re-exports key components from submodules and the Rust extension.

### Core Modules

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `hftbacktest` | Main entry point and public API | `BacktestAsset`, `HashMapMarketDepthBacktest`, `ROIVectorMarketDepthBacktest` |
| `hftbacktest._hftbacktest` | Rust extension module (PyO3) | `build_hashmap_backtest`, `build_roivec_backtest`, `BacktestAsset_`, `LiveInstrument` |
| `hftbacktest.binding` | Numba-compatible wrapper classes | `HashMapMarketDepthBacktest_`, `ROIVectorMarketDepthBacktest_`, `event_dtype` |
| `hftbacktest.order` | Order-related constants | `BUY`, `SELL`, `GTC`, `GTX`, `LIMIT`, `MARKET`, `NEW`, `FILLED`, `CANCELED` |
| `hftbacktest.types` | Event type bit flags | `DEPTH_EVENT`, `TRADE_EVENT`, `EXCH_EVENT`, `LOCAL_EVENT`, `ALL_ASSETS` |
| `hftbacktest.recorder` | Performance tracking utilities | `Recorder` class |

The package conditionally imports live trading features when the `live` feature flag is enabled during compilation [py-hftbacktest/hftbacktest/__init__.py:51-64]().

### Python-Rust Module Hierarchy

```mermaid
graph TB
    subgraph "User_Code"
        NOTEBOOKS["Jupyter_Notebooks"]
        SCRIPTS["Python_Scripts"]
        STRATEGY["@njit_Strategy_Functions"]
    end
    
    subgraph "hftbacktest_Package"
        INIT["__init__.py<br/>Public_API"]
        BINDING["binding.py<br/>Numba_Wrappers"]
        ORDER["order.py<br/>Constants"]
        TYPES["types.py<br/>Event_Flags"]
        RECORDER["recorder.py<br/>Analytics"]
    end
    
    subgraph "Rust_Extension_(_hftbacktest)"
        BUILD_HM["build_hashmap_backtest"]
        BUILD_ROI["build_roivec_backtest"]
        BUILD_HM_LIVE["build_hashmap_livebot"]
        BUILD_ROI_LIVE["build_roivec_livebot"]
        BA_RUST["BacktestAsset_"]
        LI_RUST["LiveInstrument"]
    end
    
    subgraph "Rust_Core_(hftbacktest_crate)"
        BACKTEST["Backtest<Asset>"]
        LIVEBOT["LiveBot<Instrument>"]
    end
    
    NOTEBOOKS --> INIT
    SCRIPTS --> INIT
    STRATEGY --> BINDING
    
    INIT --> BA_RUST
    INIT --> LI_RUST
    INIT --> BUILD_HM
    INIT --> BUILD_ROI
    INIT --> BINDING
    INIT --> ORDER
    INIT --> TYPES
    
    BA_RUST --> BUILD_HM
    BA_RUST --> BUILD_ROI
    LI_RUST --> BUILD_HM_LIVE
    LI_RUST --> BUILD_ROI_LIVE
    
    BUILD_HM --> BACKTEST
    BUILD_ROI --> BACKTEST
    BUILD_HM_LIVE --> LIVEBOT
    BUILD_ROI_LIVE --> LIVEBOT
    
    BINDING --> BACKTEST
    BINDING --> LIVEBOT
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:1-236](), [py-hftbacktest/hftbacktest/binding.py:1-31]()

## Configuration Objects

### BacktestAsset

The `BacktestAsset` class is the primary configuration object for backtesting. It extends the Rust `BacktestAsset_` class with Python-friendly methods for data handling [py-hftbacktest/hftbacktest/__init__.py:118-187]().

#### Key Configuration Methods

| Method | Arguments | Purpose |
|--------|-----------|---------|
| `data()` | `str | List[str] | EVENT_ARRAY | List[EVENT_ARRAY]` | Sets feed data from `.npz` files or NumPy arrays |
| `add_data()` | `EVENT_ARRAY` | Adds a NumPy array to data sources |
| `add_file()` | `str` | Adds a file path to data sources |
| `intp_order_latency()` | `str | NDArray | List[str], latency_offset: int` | Configures interpolated order latency model |
| `initial_snapshot()` | `str | np.ndarray` | Sets initial market depth snapshot |

The class supports method chaining for fluent configuration:

```python
asset = BacktestAsset() \
    .data(['file1.npz', 'file2.npz']) \
    .intp_order_latency('latency.npz', latency_offset=1000) \
    .initial_snapshot('snapshot.npz')
```

#### Data Handling Implementation

The `data()` method accepts multiple input types and delegates to appropriate internal methods [py-hftbacktest/hftbacktest/__init__.py:123-145]():

- **String**: Calls `add_file()` to load from `.npz` file.
- **NumPy array**: Calls `add_data()` which uses `_add_data_ndarray()` to pass the array's ctypes data pointer and length to Rust [py-hftbacktest/hftbacktest/__init__.py:119-121]().
- **List**: Iterates and handles each element based on its type.

The `intp_order_latency()` method similarly handles both file paths and NumPy arrays, passing raw pointers to the Rust core when arrays are provided [py-hftbacktest/hftbacktest/__init__.py:147-171]().

### LiveInstrument

The `LiveInstrument` class (imported from `_hftbacktest`) is the live trading equivalent of `BacktestAsset`. It configures instruments for real-time trading without requiring historical data files [py-hftbacktest/hftbacktest/__init__.py:10](). For complete details, see [Live Trading](#4).

Sources: [py-hftbacktest/hftbacktest/__init__.py:118-187](), [py-hftbacktest/hftbacktest/__init__.py:6-11]()

## Builder Functions

Builder functions construct backtest or live bot instances from configuration objects. They return Numba-compatible wrappers that can be used inside `@njit`-decorated strategy functions.

### Builder Function Workflow

```mermaid
graph LR
    subgraph "Configuration_(Normal_Python)"
        BA1["BacktestAsset<br/>asset1"]
        BA2["BacktestAsset<br/>asset2"]
        LIST["assets_=_&#91;asset1,_asset2&#93;"]
    end
    
    subgraph "Builder_Functions"
        HM_FUNC["HashMapMarketDepthBacktest(assets)"]
        ROI_FUNC["ROIVectorMarketDepthBacktest(assets)"]
    end
    
    subgraph "Rust_Extension_FFI"
        BUILD_HM["build_hashmap_backtest()"]
        BUILD_ROI["build_roivec_backtest()"]
        PTR["ptr:_usize<br/>(opaque_pointer)"]
    end
    
    subgraph "Numba_Wrapper"
        HM_WRAP["HashMapMarketDepthBacktest_<br/>(ptr)"]
        ROI_WRAP["ROIVectorMarketDepthBacktest_<br/>(ptr)"]
    end
    
    subgraph "Strategy_Execution"
        NJIT["@njit<br/>def_strategy(hbt)"]
        METHODS["hbt.elapse()<br/>hbt.submit_order()<br/>hbt.depth()"]
    end
    
    BA1 --> LIST
    BA2 --> LIST
    LIST --> HM_FUNC
    LIST --> ROI_FUNC
    
    HM_FUNC --> BUILD_HM
    ROI_FUNC --> BUILD_ROI
    
    BUILD_HM --> PTR
    BUILD_ROI --> PTR
    
    PTR --> HM_WRAP
    PTR --> ROI_WRAP
    
    HM_WRAP --> NJIT
    ROI_WRAP --> NJIT
    
    NJIT --> METHODS
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:189-218]()

### Backtesting Builders

**`HashMapMarketDepthBacktest(assets: List[BacktestAsset])`** [py-hftbacktest/hftbacktest/__init__.py:189-202]()

Constructs a backtest instance using `HashMapMarketDepth` for all assets. This depth implementation provides general-purpose storage suitable for most use cases.

**`ROIVectorMarketDepthBacktest(assets: List[BacktestAsset])`** [py-hftbacktest/hftbacktest/__init__.py:205-218]()

Constructs a backtest instance using `ROIVectorMarketDepth` for all assets. This depth implementation is optimized for strategies operating within a specific price range of interest (ROI), providing O(1) access within the configured bounds.

### Live Trading Builders

When the `live` feature is enabled during compilation, additional builder functions are available [py-hftbacktest/hftbacktest/__init__.py:51-64]():

**`ROIVectorMarketDepthLiveBot(assets: List[LiveInstrument])`** [py-hftbacktest/hftbacktest/__init__.py:222-235]()

Constructs a live bot instance using `ROIVectorMarketDepth`. The bot communicates with a connector process via Iceoryx2 IPC.

Sources: [py-hftbacktest/hftbacktest/__init__.py:51-64](), [py-hftbacktest/hftbacktest/__init__.py:189-235]()

## Constants and Types

### Order Constants

The package exports constants for order configuration imported from `hftbacktest.order` [py-hftbacktest/hftbacktest/__init__.py:20-32]():

| Category | Constants | Description |
|----------|-----------|-------------|
| **Side** | `BUY`, `SELL` | Order side (1, 2) |
| **Status** | `NONE`, `NEW`, `EXPIRED`, `FILLED`, `CANCELED` | Order status codes |
| **Time-In-Force** | `GTC`, `GTX` | Good-Till-Cancel, Good-Till-Crossing |
| **Order Type** | `LIMIT`, `MARKET` | Limit order vs market order |

### Event Type Flags

The `hftbacktest.types` module exports bit flags for identifying event types [py-hftbacktest/hftbacktest/__init__.py:34-50]():

| Event Flag | Purpose |
|------------|---------|
| `DEPTH_EVENT` | Market depth update (L2) |
| `TRADE_EVENT` | Trade execution occurred |
| `DEPTH_CLEAR_EVENT` | Clear all depth levels |
| `DEPTH_SNAPSHOT_EVENT` | Full order book snapshot |
| `DEPTH_BBO_EVENT` | Best bid/offer update (L1) |
| `ADD_ORDER_EVENT` | Add order to book (L3) |
| `CANCEL_ORDER_EVENT` | Cancel order from book (L3) |
| `MODIFY_ORDER_EVENT` | Modify existing order (L3) |
| `FILL_EVENT` | Order fill notification |
| `EXCH_EVENT` | Event at exchange |
| `LOCAL_EVENT` | Event at local processor |
| `BUY_EVENT` | Buy side event |
| `SELL_EVENT` | Sell side event |

### Event Data Type

The `event_dtype` NumPy structured data type defines the standardized format for all market events [py-hftbacktest/hftbacktest/binding.py:30]().

```python
event_dtype = np.dtype([
    ('ev', 'u8'),        # Event flags (64-bit unsigned)
    ('exch_ts', 'i8'),   # Exchange timestamp (nanoseconds)
    ('local_ts', 'i8'),  # Local receipt timestamp (nanoseconds)
    ('px', 'f8'),        # Price (float64)
    ('qty', 'f8')        # Quantity (float64)
])
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:20-50](), [py-hftbacktest/hftbacktest/binding.py:30]()

## Python-Rust Wrapper Pattern

The Python interface employs a three-layer wrapper pattern to bridge Python configuration code and Numba-compiled strategies with the Rust core engine.

### Three-Layer Architecture

```mermaid
graph TB
    subgraph "Layer_1:_Configuration_(Normal_Python)"
        PY_CONFIG["BacktestAsset"]
        PY_METHODS["Method_Chaining:<br/>.data()<br/>.tick_size()<br/>.lot_size()"]
    end
    
    subgraph "Layer_2:_FFI_Boundary_(PyO3)"
        BUILDER["build_hashmap_backtest(assets)"]
        RUST_CONFIG["BacktestAsset_struct<br/>(Rust_side)"]
        RUST_ENGINE["Backtest&lt;Asset&gt;_struct"]
        PTR["usize_pointer"]
    end
    
    subgraph "Layer_3:_Execution_(Numba_+_ctypes)"
        NUMBA_WRAPPER["HashMapMarketDepthBacktest_"]
        NUMBA_METHODS["Bot_trait_methods_via_ctypes:<br/>hashmapdepth_best_bid<br/>hashmapdepth_snapshot"]
    end
    
    subgraph "Strategy_Code_(@njit)"
        STRATEGY["def_strategy(hbt)"]
        CALLS["hbt.elapse(10_000_000)<br/>hbt.submit_order()<br/>hbt.best_bid"]
    end
    
    PY_CONFIG --> PY_METHODS
    PY_METHODS --> BUILDER
    
    BUILDER --> RUST_CONFIG
    RUST_CONFIG --> RUST_ENGINE
    RUST_ENGINE --> PTR
    
    PTR --> NUMBA_WRAPPER
    NUMBA_WRAPPER --> NUMBA_METHODS
    
    NUMBA_METHODS --> STRATEGY
    STRATEGY --> CALLS
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:118-218](), [py-hftbacktest/hftbacktest/binding.py:85-185]()

### Layer Responsibilities

**Layer 1 - Configuration**: Python classes like `BacktestAsset` extend Rust structs with Python-friendly methods. They handle multiple input types and convert them to formats the FFI layer can consume [py-hftbacktest/hftbacktest/__init__.py:118-187]().

**Layer 2 - FFI Boundary**: Builder functions are Rust functions exposed via PyO3. They consume Python configuration objects, construct the Rust engine on the heap, and return an opaque pointer [py-hftbacktest/hftbacktest/__init__.py:201]().

**Layer 3 - Execution**: Numba-compatible wrapper classes (e.g., `HashMapMarketDepth_`) store the opaque pointer and expose Bot trait methods via `ctypes` function pointers [py-hftbacktest/hftbacktest/binding.py:85-185](). These wrappers can be used inside `@njit` functions because they only contain primitive types and pointers.

### Type Hints vs Runtime Classes

The package uses separate type hint classes for IDE support [py-hftbacktest/hftbacktest/__init__.py:12-19]():
- `HashMapMarketDepthBacktest_`: The actual `jitclass` used at runtime [py-hftbacktest/hftbacktest/binding.py:185]().
- `HashMapMarketDepthBacktest`: The type hint exported for user code [py-hftbacktest/hftbacktest/__init__.py:191]().

Sources: [py-hftbacktest/hftbacktest/__init__.py:12-19](), [py-hftbacktest/hftbacktest/binding.py:85-185]()

## Numba Integration

The entire bot interface is designed for use within Numba's `@njit` (no-python mode) compilation.

### Numba Compatibility Requirements

```mermaid
graph TB
    subgraph "Normal_Python_(Configuration)"
        NORMAL["BacktestAsset_configuration<br/>List_creation<br/>File_I/O"]
    end
    
    subgraph "Numba_@njit_Boundary"
        TRANSITION["Builder_function_call<br/>Returns_pointer-based_wrapper"]
    end
    
    subgraph "Numba-Compiled_Code"
        TYPES["Allowed_Types:<br/>-Primitives<br/>-NumPy_arrays<br/>-ctypes_pointers"]
        NO_PYTHON["Restrictions:<br/>-No_Python_objects<br/>-Static_typing_only"]
        FPTR["FFI_via_ctypes:<br/>-Function_pointers<br/>-Primitive_returns"]
    end
    
    subgraph "Rust_Core_(Native_Code)"
        RUST["Bot_trait_implementation<br/>Direct_memory_access"]
    end
    
    NORMAL --> TRANSITION
    TRANSITION --> TYPES
    TYPES --> FPTR
    NO_PYTHON --> FPTR
    FPTR --> RUST
```

### Design Principles

1. **No Python Objects in @njit**: Wrapper classes contain only primitive types (pointer) and `ctypes` function pointers.
2. **Static Function Signatures**: Bot methods have fixed signatures with primitive types or NumPy arrays.
3. **Zero-Copy Data Transfer**: NumPy arrays are passed by pointer to Rust. Market depth snapshots are returned as `numba.carray` views into Rust-managed memory [py-hftbacktest/hftbacktest/binding.py:171-179]().
4. **GIL-Free Execution**: Numba-compiled code calling Rust functions can release the Python GIL for parallel execution.

For detailed information on the FFI implementation and ctypes bindings, see [Python-Rust Integration](#3.2).

Sources: [py-hftbacktest/hftbacktest/binding.py:1-185](), [py-hftbacktest/hftbacktest/__init__.py:189-218]()

## Package Metadata and Dependencies

### Python Dependencies

The package dependencies are specified in [py-hftbacktest/pyproject.toml:13-19]():

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `numpy` | >=2.0, <2.3 | Array operations, `event_dtype` definition |
| `numba` | ~= 0.61 | JIT compilation of strategy functions |
| `polars` | Latest | Data manipulation in utility functions |
| `matplotlib` | Latest | Plotting backtest results |
| `holoviews` | Latest | Interactive visualization |

### Build System Configuration

The package uses Maturin for building the Python extension [py-hftbacktest/pyproject.toml:1-3](). The module name for the Rust extension is `hftbacktest._hftbacktest` [py-hftbacktest/pyproject.toml:49]().

### Version Management

The package version is maintained in multiple locations:
- [py-hftbacktest/pyproject.toml:11](): `version = "2.4.4"`
- [py-hftbacktest/hftbacktest/__init__.py:115](): `__version__ = '2.4.4'`

Current version: **2.4.4**

Sources: [py-hftbacktest/pyproject.toml:1-50](), [py-hftbacktest/hftbacktest/__init__.py:115]()

---


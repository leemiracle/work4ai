<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 8 Data Management and Utilities · fetched 2026-11-12 -->

# Data Management and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [czsc/__init__.py](czsc/__init__.py)
- [czsc/traders/rwc.py](czsc/traders/rwc.py)
- [czsc/traders/weight_backtest.py](czsc/traders/weight_backtest.py)
- [czsc/utils/__init__.py](czsc/utils/__init__.py)
- [czsc/utils/cross.py](czsc/utils/cross.py)
- [czsc/utils/weights_convert.py](czsc/utils/weights_convert.py)
- [examples/use_backtest_report.py](examples/use_backtest_report.py)
- [pyproject.toml](pyproject.toml)
- [test/test_utils.py](test/test_utils.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the core utility infrastructure of CZSC, providing cross-cutting support for data persistence, caching, serialization, and data transformation. These utilities enable efficient data management throughout the analysis pipeline, from raw data ingestion to final results storage.

For real-time strategy weight persistence in production environments, see [Production Weight Management](#7). For data analysis and factor engineering tools, see [Factor Analysis and Research Tools](#9).

## System Overview

The utilities subsystem provides four primary categories of functionality:

1. **Caching Architecture**: Disk-based caching with TTL management for expensive computations
2. **Data Processing**: K-line resampling, time handling, and data transformations
3. **I/O and Serialization**: Multiple serialization formats with compression support
4. **Cloud Storage**: Integration with Alibaba Cloud OSS for distributed storage

```mermaid
graph TB
    subgraph "czsc.utils Package"
        subgraph "czsc.utils.data"
            DiskCache["DiskCache<br/>diskcache library wrapper"]
            DataClient["DataClient<br/>HTTP data fetching"]
            HomeUtils["home_path<br/>get_dir_size<br/>empty_cache_path"]
        end
        
        subgraph "czsc.utils.io"
            Dill["dill_dump/dill_load<br/>Python object serialization"]
            JSON["read_json/save_json<br/>JSON persistence"]
            Arrow["to_arrow<br/>PyArrow conversion"]
        end
        
        subgraph "czsc.utils.trade"
            Resample["resample_bars<br/>K-line resampling"]
            TimeUtils["update_bbars<br/>update_tbars<br/>update_nxb"]
            RiskFree["risk_free_returns<br/>resample_to_daily"]
        end
        
        subgraph "czsc.utils.oss"
            OSS["AliyunOSS<br/>Cloud storage client"]
        end
        
        subgraph "czsc.utils.crypto"
            Fernet["generate_fernet_key<br/>fernet_encrypt<br/>fernet_decrypt"]
        end
        
        subgraph "czsc.utils Module Root"
            Helpers["x_round<br/>freqs_sorted<br/>overlap<br/>timeout_decorator"]
            Dynamic["import_by_name<br/>get_py_namespace<br/>code_namespace"]
            Grid["create_grid_params<br/>print_df_sample"]
        end
    end
    
    subgraph "External Dependencies"
        DiskcacheLib["diskcache library"]
        DillLib["dill library"]
        OSSLib["oss2 library"]
        PyArrow["pyarrow library"]
        Cryptography["cryptography library"]
    end
    
    DiskCache --> DiskcacheLib
    Dill --> DillLib
    OSS --> OSSLib
    Arrow --> PyArrow
    Fernet --> Cryptography
```

**Diagram: CZSC Utilities Module Structure**

Sources: [czsc/utils/__init__.py:1-322](), [czsc/__init__.py:37-78]()

## Caching Architecture

### DiskCache System

The `DiskCache` class provides persistent disk-based caching with automatic expiration management using the `diskcache` library. The cache directory defaults to `~/.czsc/cache` and can be monitored with size-tracking utilities.

```mermaid
graph LR
    subgraph "Cache Lifecycle"
        Write["disk_cache decorator<br/>or DiskCache.set()"]
        Check["Cache lookup<br/>by key hash"]
        Read["Return cached value<br/>if not expired"]
        Execute["Execute function<br/>if cache miss"]
        Store["Store result<br/>with TTL"]
    end
    
    subgraph "Management"
        Monitor["get_dir_size()<br/>Check cache size"]
        Clear["clear_cache()<br/>Remove specific key"]
        ClearExp["clear_expired_cache()<br/>Prune old entries"]
        Empty["empty_cache_path()<br/>Delete all cache"]
    end
    
    Write --> Check
    Check -->|Hit| Read
    Check -->|Miss| Execute
    Execute --> Store
    
    Monitor -.->|Monitor| Check
    Clear -.->|Cleanup| Check
    ClearExp -.->|Prune| Check
    Empty -.->|Reset| Check
```

**Diagram: Disk Cache System Workflow**

#### Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `home_path` | [czsc/utils/data.py]() | Returns `~/.czsc` base directory path |
| `DiskCache` | [czsc/utils/data.py]() | Cache object wrapping `diskcache.Cache` |
| `disk_cache` | [czsc/utils/data.py]() | Decorator for automatic function result caching |
| `clear_cache` | [czsc/utils/data.py]() | Remove specific cached entry by key |
| `clear_expired_cache` | [czsc/utils/data.py]() | Prune expired entries from cache |
| `get_dir_size` | [czsc/utils/data.py]() | Calculate cache directory size in bytes |
| `empty_cache_path` | [czsc/utils/data.py]() | Delete entire cache directory |

#### Usage Pattern

The `disk_cache` decorator automatically caches expensive function results:

```python
from czsc.utils import disk_cache

@disk_cache(ttl=3600)  # Cache for 1 hour
def expensive_computation(param1, param2):
    # Heavy computation here
    return result
```

The decorator generates cache keys from function name and arguments, storing results in `~/.czsc/cache/`. Subsequent calls with identical arguments return cached results until TTL expires.

#### Cache Monitoring

The system tracks cache size and warns users when it exceeds thresholds:

[czsc/__init__.py:188-189]() checks cache size on module import:
```python
if get_dir_size(home_path) > pow(1024, 3):
    print(f"{home_path} 目录缓存超过1GB，请适当清理。调用 czsc.empty_cache_path() 可以直接清空缓存")
```

Sources: [czsc/utils/__init__.py:30-34](), [czsc/__init__.py:62-68](), [czsc/__init__.py:188-189]()

## Data Resampling and Processing

### K-line Resampling

The resampling subsystem converts K-line data between different time frequencies while preserving OHLCV integrity. This is critical for multi-timeframe Chan Theory analysis.

```mermaid
graph TB
    subgraph "Input Processing"
        RawBars["Raw bars<br/>list of RawBar objects"]
        Validate["format_standard_kline<br/>Standardize OHLCV format"]
    end
    
    subgraph "Frequency Conversion"
        ResampleBars["resample_bars()<br/>Aggregate to target freq"]
        FreqSort["freqs_sorted()<br/>Sort by time hierarchy"]
        FreqEnd["freq_end_time()<br/>Calculate end time"]
    end
    
    subgraph "Time Adjustments"
        UpdateBBars["update_bbars()<br/>Add n1b price changes"]
        UpdateTBars["update_tbars()<br/>Add n1t time deltas"]
        UpdateNxB["update_nxb()<br/>Add nxb lookahead"]
    end
    
    subgraph "Market Awareness"
        CheckFreq["check_freq_and_market()<br/>Validate freq-market pairs"]
        IntradayTimes["get_intraday_times()<br/>Trading session times"]
    end
    
    RawBars --> Validate
    Validate --> ResampleBars
    ResampleBars --> FreqEnd
    FreqSort -.->|Define order| ResampleBars
    
    ResampleBars --> UpdateBBars
    UpdateBBars --> UpdateTBars
    UpdateTBars --> UpdateNxB
    
    CheckFreq -.->|Validate| ResampleBars
    IntradayTimes -.->|Session info| ResampleBars
```

**Diagram: K-line Resampling Pipeline**

#### Frequency Management

| Function | Purpose | Example |
|----------|---------|---------|
| `freqs_sorted` | Sort frequencies by time hierarchy | `['1分钟', '5分钟', '日线']` |
| `resample_bars` | Aggregate bars to target frequency | 1-min → 5-min conversion |
| `freq_end_time` | Calculate bar end time for frequency | `'5分钟'` → 5-minute intervals |
| `check_freq_and_market` | Validate freq-market compatibility | Check if '1分钟' valid for 'A股' |
| `get_intraday_times` | Get trading session times | Returns [(9:30, 11:30), (13:00, 15:00)] |

The frequency hierarchy defined in [czsc/utils/__init__.py:38-58]():
```python
sorted_freqs = [
    "Tick", "1分钟", "2分钟", "3分钟", "4分钟", "5分钟", 
    "6分钟", "10分钟", "12分钟", "15分钟", "20分钟", 
    "30分钟", "60分钟", "120分钟", "日线", "周线", 
    "月线", "季线", "年线"
]
```

#### Data Enhancement Functions

**Price Change Features (`update_bbars`)**:
Adds `n1b` field representing next bar price change ratio:
```
n1b = (next_bar.close / current_bar.close) - 1
```

**Time Delta Features (`update_tbars`)**:
Adds `n1t` field representing time difference to next bar in seconds.

**N-bar Lookahead (`update_nxb`)**:
Adds `nxb` field containing next N bars for pattern analysis.

#### Numeric Precision

The `x_round` function [czsc/utils/__init__.py:61-76]() provides truncation-based rounding (not standard rounding):

```python
x_round(1.000342, 3)  # Returns 1.0
x_round(1.000342, 4)  # Returns 1.0003
```

This ensures consistent decimal truncation across price and weight calculations.

Sources: [czsc/utils/__init__.py:38-58](), [czsc/utils/__init__.py:61-76](), [czsc/utils/__init__.py:20](), [czsc/py/bar_generator.py]()

## I/O and Serialization

### Multi-Format Persistence

CZSC supports multiple serialization formats optimized for different use cases:

```mermaid
graph LR
    subgraph "Python Objects"
        PyObj["Complex objects<br/>Classes, functions<br/>Closures"]
    end
    
    subgraph "Structured Data"
        DF["DataFrames<br/>Time series"]
        Dict["Dicts<br/>JSON-like data"]
    end
    
    subgraph "Serialization Formats"
        Dill["dill format<br/>.pkl files<br/>Full Python support"]
        JSON["JSON format<br/>.json files<br/>Human-readable"]
        Arrow["Arrow format<br/>Binary columnar<br/>Zero-copy"]
    end
    
    PyObj -->|"dill_dump<br/>dill_load"| Dill
    Dict -->|"save_json<br/>read_json"| JSON
    DF -->|"to_arrow"| Arrow
    
    Dill -.->|"gzip compression"| Storage[("File System")]
    JSON -.-> Storage
    Arrow -.-> Storage
```

**Diagram: Serialization Format Selection**

#### Dill Serialization

The `dill` library extends Python's `pickle` to handle complex objects including lambdas, nested functions, and closures.

| Function | Signature | Use Case |
|----------|-----------|----------|
| `dill_dump` | `(obj, file_path)` | Serialize Python object to file with gzip compression |
| `dill_load` | `(file_path)` | Deserialize object from compressed file |

Implementation at [czsc/utils/io.py]():
- Automatically applies gzip compression to reduce storage size
- Handles file path creation if parent directories don't exist
- Used for caching complex CZSC objects (traders, analyzers)

#### JSON Persistence

| Function | Signature | Use Case |
|----------|-----------|----------|
| `save_json` | `(obj, file_path, indent=4)` | Save JSON-serializable object with pretty formatting |
| `read_json` | `(file_path)` | Load JSON object from file |

Commonly used for:
- Strategy configuration files
- Signal definitions
- Metadata storage

#### Arrow Conversion

The `to_arrow` function [czsc/utils/__init__.py:215-224]() converts pandas DataFrames to Apache Arrow IPC format:

```python
def to_arrow(df: pd.DataFrame):
    """将 pandas.DataFrame 转换为 pyarrow.Table"""
    import io
    import pyarrow as pa
    
    table = pa.Table.from_pandas(df)
    with io.BytesIO() as sink:
        with pa.ipc.new_file(sink, table.schema) as writer:
            writer.write_table(table)
        return sink.getvalue()
```

Benefits:
- Zero-copy reads for efficient data sharing
- Language-agnostic binary format
- Optimized for columnar data

#### Display Utilities

The `print_df_sample` function [czsc/utils/__init__.py:192-195]() provides formatted DataFrame display using `tabulate`:

```python
print_df_sample(df, n=5)
# Outputs first 5 rows in RST table format
```

Useful for logging and debugging in production environments where standard DataFrame display is too verbose.

Sources: [czsc/utils/__init__.py:16](), [czsc/utils/__init__.py:192-195](), [czsc/utils/__init__.py:215-224](), [czsc/utils/io.py]()

## Cloud Storage Integration

### AliyunOSS Client

The `AliyunOSS` class provides a high-level interface to Alibaba Cloud Object Storage Service (OSS), enabling distributed storage for large datasets and backtest results.

```mermaid
graph TB
    subgraph "Client Configuration"
        Init["AliyunOSS()<br/>access_key_id<br/>access_key_secret<br/>endpoint<br/>bucket_name"]
    end
    
    subgraph "Upload Operations"
        Upload["upload_file()<br/>Single file upload"]
        BatchUp["batch_upload()<br/>Multi-threaded batch"]
        Progress["Progress callback<br/>Upload monitoring"]
    end
    
    subgraph "Download Operations"
        Download["download_file()<br/>Single file download"]
        BatchDown["batch_download()<br/>Parallel download"]
        List["list_objects()<br/>List bucket contents"]
    end
    
    subgraph "Object Management"
        Delete["delete_object()<br/>Remove single object"]
        BatchDel["batch_delete()<br/>Bulk deletion"]
        Exists["exists()<br/>Check object existence"]
    end
    
    Init --> Upload
    Init --> Download
    Init --> Delete
    
    Upload --> Progress
    Upload --> BatchUp
    
    Download --> List
    Download --> BatchDown
    
    Delete --> BatchDel
    List --> Exists
```

**Diagram: AliyunOSS Client Operations**

#### Key Methods

| Method | Purpose | Threading Support |
|--------|---------|-------------------|
| `upload_file` | Upload single file to OSS | Single-threaded |
| `batch_upload` | Upload multiple files | Multi-threaded pool |
| `download_file` | Download single object | Single-threaded |
| `batch_download` | Download multiple objects | Multi-threaded pool |
| `delete_object` | Delete single object | Single-threaded |
| `batch_delete` | Delete multiple objects | Batch API call |
| `list_objects` | List objects with prefix filter | Paginated results |
| `exists` | Check if object exists | HEAD request |

#### Connection Management

The client initialization [czsc/utils/oss.py]():
- Accepts credentials directly or reads from environment variables
- Validates endpoint and bucket accessibility
- Maintains persistent connection for multiple operations

#### Threading for Batch Operations

Batch upload/download operations use Python's `ThreadPoolExecutor` for parallelism:
- Default thread pool size: 4 workers
- Configurable via `max_workers` parameter
- Progress callbacks executed for each completed file

#### Use Cases

1. **Backtest Results Storage**: Upload large HTML/PDF reports to OSS for team sharing
2. **Historical Data Archives**: Store multi-year K-line datasets
3. **Model Persistence**: Save trained models and configuration files
4. **Distributed Computation**: Share intermediate results between compute nodes

Sources: [czsc/utils/__init__.py:23](), [czsc/utils/oss.py](), [czsc/__init__.py:71]()

## Additional Utilities

### DataClient and Token Management

The `DataClient` class provides authenticated HTTP data fetching with token encryption:

| Component | Purpose |
|-----------|---------|
| `DataClient` | HTTP client with retry logic and rate limiting |
| `set_url_token` | Store encrypted URL-token pairs using Fernet |
| `get_url_token` | Retrieve decrypted tokens for URLs |

Token storage uses Fernet symmetric encryption [czsc/utils/crypto]() to protect API credentials.

### Dynamic Code Execution

| Function | Purpose | Example Use Case |
|----------|---------|------------------|
| `import_by_name` | Import module/class/function by string path | `import_by_name('czsc.signals.bar_end_V230101')` |
| `get_py_namespace` | Execute Python file and extract namespace | Load signal functions from external files |
| `code_namespace` | Execute code string and extract namespace | Dynamic strategy compilation |

Implementation at [czsc/utils/__init__.py:79-132]():
- `import_by_name` uses `__import__` with dynamic module resolution
- `get_py_namespace` uses `compile()` and `exec()` for file execution
- Both support selective key extraction for namespace isolation

### Grid Parameter Generation

The `create_grid_params` function [czsc/utils/__init__.py:145-189]() generates parameter combinations for strategy optimization:

```python
params = create_grid_params(
    prefix="strategy",
    x=(1, 2, 3),
    y=('a', 'b'),
    multiply=3
)
# Returns: {
#     'strategy@001': {'x': 1, 'y': 'a', 'version': 'strategy001'},
#     'strategy@002': {'x': 1, 'y': 'b', 'version': 'strategy002'},
#     ...
# }
```

Uses scikit-learn's `ParameterGrid` internally for Cartesian product generation.

### Overlap Detection

The `overlap` function [czsc/utils/analysis.py]() identifies consecutive duplicates in time series:

```python
df = pd.DataFrame({
    'dt': pd.date_range('2022-01-01', periods=5),
    'symbol': ['AAPL'] * 5,
    'col': [1, 1, 2, 2, 1]
})
result = overlap(df, 'col')
# result['col_overlap'] = [1, 2, 1, 2, 1]
```

Used for detecting signal regime changes and position holding periods.

### Timeout Decorator

The `timeout_decorator` [czsc/utils/__init__.py:227-261]() provides thread-based timeout enforcement:

```python
@timeout_decorator(10)  # 10 second timeout
def slow_function():
    # Long-running computation
    pass

result = slow_function()  # Returns None if timeout exceeded
```

Implementation uses `threading.Thread` with `join(timeout)` rather than signal-based approaches for cross-platform compatibility.

### System Utilities

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `mac_address` | Get machine MAC address | String (e.g., '00-B0-D0-63-C2-26') |
| `index_composition` | Load index constituent data | DataFrame |

The MAC address function [czsc/utils/__init__.py:198-212]() uses `uuid.getnode()` for unique machine identification in distributed systems.

Sources: [czsc/utils/__init__.py:79-261](), [czsc/utils/data.py](), [czsc/utils/crypto](), [czsc/utils/analysis.py]()

## Polars-Optimized Weight Conversion

### T+1 Rule Enforcement

The `weights_convert` function [czsc/utils/weights_convert.py]() implements Chinese market T+1 trading rules using Polars for performance:

**T+1 Rule**: Securities bought on day T can only be sold starting from T+1 (next trading day).

```mermaid
graph LR
    subgraph "Input"
        WeightDF["DataFrame<br/>dt, symbol, weight"]
    end
    
    subgraph "Validation"
        Check["_validate_input<br/>Check columns & types"]
    end
    
    subgraph "Polars Processing"
        Convert["to_polars<br/>Zero-copy conversion"]
        Group["group_by symbol<br/>Maintain order"]
        Process["_process_symbol_group<br/>Vectorized date boundaries"]
        Lock["Track locked_position<br/>per trading day"]
    end
    
    subgraph "T+1 Logic"
        Buy["Buy increases locked_position"]
        Sell["Sell limited by<br/>current - locked"]
        Day["New day resets<br/>previous_close"]
    end
    
    subgraph "Output"
        Pandas["to_pandas<br/>Return converted weights"]
    end
    
    WeightDF --> Check
    Check --> Convert
    Convert --> Group
    Group --> Process
    Process --> Lock
    Lock --> Buy
    Lock --> Sell
    Buy --> Day
    Sell --> Day
    Day --> Pandas
```

**Diagram: T+1 Weight Conversion Pipeline**

#### Implementation Details

The conversion uses Polars [czsc/utils/weights_convert.py:1-135]():

1. **Date Boundary Detection**: Vectorized `date_changes` array marks new trading days
2. **Position Tracking**: Three state variables per symbol:
   - `previous_close`: Position at previous day's close
   - `current_position`: Current intraday position
   - `locked_position`: Accumulated buys during current day (cannot be sold)

3. **Conversion Rules**:
   - **Buy (target > current)**: Increase `locked_position`, update `current_position`
   - **Sell (target < current)**: Can only reduce to `max(target, locked_position)`
   - **New Day**: Reset `locked_position = 0`, `previous_close = yesterday's close`

#### Performance Optimization

| Aspect | Implementation | Benefit |
|--------|----------------|---------|
| Memory layout | Polars columnar format | Cache-friendly access patterns |
| Date comparison | NumPy vectorized `!=` | Avoids Python loops for date checks |
| Grouping | `group_by(..., maintain_order=True)` | Preserves time ordering within symbols |
| Type system | Arrow-backed dtypes | Fast datetime operations |

The Polars implementation provides ~10-100x speedup over pandas for large weight datasets (>1M rows).

#### Usage Example

```python
from czsc.utils.weights_convert import weights_convert

df = pd.DataFrame({
    'dt': pd.date_range('2024-01-01', periods=1000, freq='5min'),
    'symbol': 'AAPL',
    'weight': np.random.uniform(-1, 1, 1000)
})

df_converted = weights_convert(df, rule='t+1')
# df_converted weights adjusted for T+1 constraints
```

Sources: [czsc/utils/weights_convert.py:1-135]()

## Integration with Other Systems

### Cache Integration Points

```mermaid
graph TB
    subgraph "Signal Generation"
        SigCache["update_ma_cache<br/>update_macd_cache<br/>update_boll_cache"]
    end
    
    subgraph "Backtest System"
        WBCache["WeightBacktest<br/>Cached performance metrics"]
    end
    
    subgraph "Strategy Research"
        FactorCache["Factor calculations<br/>Cross-sectional analysis"]
    end
    
    DiskCache[("DiskCache<br/>~/.czsc/cache")]
    
    SigCache -.->|"Cache TA results"| DiskCache
    WBCache -.->|"Cache backtest runs"| DiskCache
    FactorCache -.->|"Cache factor values"| DiskCache
```

**Diagram: Caching Integration Across Systems**

The disk cache is accessed by:
- **Signal Functions** (Section 3.2): Cache technical indicators to avoid recalculation
- **WeightBacktest** (Section 6.1): Cache backtest results for parameter optimization
- **Factor Analysis** (Section 9): Cache expensive factor computations

### Data Flow to Production

```mermaid
graph LR
    subgraph "Development"
        Local["Local storage<br/>dill/json files"]
        Cache["DiskCache<br/>Development cache"]
    end
    
    subgraph "Staging"
        OSS["AliyunOSS<br/>Shared storage"]
        DataClient["DataClient<br/>API fetching"]
    end
    
    subgraph "Production"
        Redis["Redis<br/>Real-time weights"]
        ClickHouse["ClickHouse<br/>Historical storage"]
    end
    
    Local -->|"upload_file"| OSS
    OSS -->|"download_file"| DataClient
    DataClient -->|"Serialize"| Redis
    Redis -->|"Archive"| ClickHouse
```

**Diagram: Data Movement Across Environments**

Data progresses through stages:
1. **Development**: Local files with dill/json serialization
2. **Staging**: OSS for team sharing and validation
3. **Production**: Redis for real-time, ClickHouse for historical (Section 7)

Sources: [czsc/utils/__init__.py:1-322](), [czsc/traders/rwc.py](), [czsc/traders/cwc.py]()

---


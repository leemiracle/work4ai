<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 8 Testing & Benchmarking · fetched 2026-11-12 -->

# Testing & Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/.asv/results/benchmarks.json](python/.asv/results/benchmarks.json)
- [python/arcticdb/storage_fixtures/s3.py](python/arcticdb/storage_fixtures/s3.py)
- [python/arcticdb/version_store/helper.py](python/arcticdb/version_store/helper.py)
- [python/benchmarks/basic_functions.py](python/benchmarks/basic_functions.py)
- [python/benchmarks/common.py](python/benchmarks/common.py)
- [python/benchmarks/real_modification_functions.py](python/benchmarks/real_modification_functions.py)
- [python/benchmarks/version_chain.py](python/benchmarks/version_chain.py)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/integration/arcticdb/test_s3.py](python/tests/integration/arcticdb/test_s3.py)
- [python/tests/integration/toolbox/test_query_stats.py](python/tests/integration/toolbox/test_query_stats.py)

</details>



This document provides an overview of the testing and benchmarking systems used in ArcticDB to ensure quality and performance. It covers the testing framework including storage fixtures and test organization, as well as the benchmarking system used to track performance metrics over time.

## Testing Framework Overview

ArcticDB employs a comprehensive testing framework that enables testing across various storage backends and configurations. The framework is centered around `conftest.py` which defines fixtures and test infrastructure, and supports testing against multiple storage technologies to ensure consistent behavior.

```mermaid
flowchart TB
    subgraph "Test Infrastructure"
        ConftestPy["conftest.py"]
        StorageFixtures["Storage Fixtures"]
        TestMarkers["pytest Markers"]
    end
    
    subgraph "Storage Backend Fixtures"
        LmdbStorageFixture["LmdbStorageFixture"]
        S3Bucket["S3Bucket"]
        AzureContainer["AzureContainer"] 
        MongoStorage["MongoDB Storage"]
        InMemoryStorageFixture["InMemoryStorageFixture"]
        GcpS3Bucket["GcpS3Bucket"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        StorageTests["Storage Tests"]
        QueryStatsTests["Query Stats Tests"]
    end
    
    ConftestPy --> StorageFixtures
    ConftestPy --> TestMarkers
    
    StorageFixtures --> LmdbStorageFixture
    StorageFixtures --> S3Bucket
    StorageFixtures --> AzureContainer
    StorageFixtures --> MongoStorage
    StorageFixtures --> InMemoryStorageFixture
    StorageFixtures --> GcpS3Bucket
    
    TestMarkers --> UnitTests
    TestMarkers --> IntegrationTests
    TestMarkers --> StorageTests
    TestMarkers --> QueryStatsTests
```

Sources: 
- [python/tests/conftest.py:1-1070]()
- [python/arcticdb/storage_fixtures/s3.py:60-360]()
- [python/tests/integration/toolbox/test_query_stats.py:1-50]()

### Storage Fixtures

ArcticDB tests utilize storage fixtures to create isolated test environments for different storage backends. The `conftest.py` file defines comprehensive fixture infrastructure that supports multiple storage technologies through a consistent interface.

```mermaid
classDiagram
    class StorageFixture {
        +create_arctic()
        +create_version_store_factory()
        +slow_cleanup()
        +libs_from_factory
    }
    
    class S3Bucket {
        +factory: BaseS3StorageFixtureFactory
        +bucket: str
        +arctic_uri: str
        +key: Key
        +create_test_cfg()
        +set_permission()
        +get_boto_bucket()
        +iter_underlying_object_names()
        +copy_underlying_objects_to()
    }
    
    class LmdbStorageFixture {
        +tmp_path: Path
        +arctic_uri: str
        +create_test_cfg()
    }
    
    class InMemoryStorageFixture {
        +arctic_uri: str
        +create_test_cfg()
    }
    
    class AzureContainer {
        +factory: AzuriteStorageFixtureFactory
        +container: str
        +arctic_uri: str
        +create_test_cfg()
    }
    
    class GcpS3Bucket {
        +factory: BaseGCPStorageFixtureFactory
        +bucket: str
        +arctic_uri: str
        +create_test_cfg()
    }
    
    StorageFixture <|-- S3Bucket
    StorageFixture <|-- LmdbStorageFixture
    StorageFixture <|-- InMemoryStorageFixture
    StorageFixture <|-- AzureContainer
    StorageFixture <|-- GcpS3Bucket
    
    class MotoS3StorageFixtureFactory {
        +endpoint: str
        +region: str
        +default_key: Key
        +create_fixture()
        +cleanup_bucket()
        +_boto()
    }
    
    class BaseS3StorageFixtureFactory {
        +endpoint: str
        +region: str
        +default_bucket: str
        +ssl: bool
        +aws_auth: AWSAuthMethod
    }
    
    MotoS3StorageFixtureFactory --|> BaseS3StorageFixtureFactory
    MotoS3StorageFixtureFactory --> S3Bucket : creates
```

Key storage fixture implementations:

| Storage Type | Fixture Class | Key Features |
|-------------|---------------|--------------|
| LMDB | `LmdbStorageFixture` | Local file-based storage, configurable map size |
| S3 (Simulated) | `MotoS3StorageFixtureFactory` | Moto-based S3 simulation with SSL support |
| S3 (Real) | `BaseS3StorageFixtureFactory` | Real AWS S3 with authentication and permissions |
| Azure | `AzuriteStorageFixtureFactory` | Azurite-based Azure Blob simulation |
| GCP | `BaseGCPStorageFixtureFactory` | Google Cloud Storage XML API |
| MongoDB | Auto-detected MongoDB server | Document-based storage |
| In-Memory | `InMemoryStorageFixture` | Fast memory-only storage |

Each fixture provides:
- `create_arctic()` - Creates Arctic client instances
- `create_version_store_factory()` - Creates NativeVersionStore factories  
- `create_test_cfg()` - Generates storage configuration
- `slow_cleanup()` - Handles test data cleanup

Sources:
- [python/tests/conftest.py:155-505]()
- [python/arcticdb/storage_fixtures/s3.py:60-360]()

### Test Organization and Parameterization

Tests in ArcticDB are organized using pytest markers and parameterized fixtures to enable comprehensive testing across different storage backends. The `conftest.py` file defines markers that control which storage backends are tested.

| Test Marker | Description | Implementation |
|-------------|-------------|----------------|
| `LMDB_TESTS_MARK` | Local LMDB storage tests | Memory-mapped file storage |
| `MEM_TESTS_MARK` | In-memory storage tests | Fast temporary storage |
| `SIM_S3_TESTS_MARK` | Simulated S3 storage tests | Moto-based S3 simulation |
| `SIM_NFS_TESTS_MARK` | NFS-backed S3 tests | S3 with NFS-style path layout |
| `REAL_S3_TESTS_MARK` | Real AWS S3 tests | Actual S3 service integration |
| `REAL_GCP_TESTS_MARK` | Real Google Cloud tests | GCP XML API integration |
| `AZURE_TESTS_MARK` | Azure Blob Storage tests | Azurite simulation |
| `MONGO_TESTS_MARK` | MongoDB storage tests | Document database storage |

The core `arctic_client` fixture demonstrates the parameterization approach:

```python
@pytest.fixture(
    scope="function", 
    params=[
        pytest.param("mem", marks=MEM_TESTS_MARK),
        pytest.param("lmdb", marks=LMDB_TESTS_MARK), 
        pytest.param("s3", marks=SIM_S3_TESTS_MARK),
        pytest.param("nfs_backed_s3", marks=SIM_NFS_TESTS_MARK),
        pytest.param("gcp", marks=SIM_GCP_TESTS_MARK),
        pytest.param("azurite", marks=AZURE_TESTS_MARK),
        pytest.param("mongo", marks=MONGO_TESTS_MARK),
        pytest.param("real_s3", marks=REAL_S3_TESTS_MARK),
        pytest.param("real_gcp", marks=REAL_GCP_TESTS_MARK),
    ],
)
def arctic_client(request, encoding_version) -> Arctic:
    filter_out_unwanted_mark(request, request.param)
    storage_fixture: StorageFixture = request.getfixturevalue(request.param + "_storage")
    ac = storage_fixture.create_arctic(encoding_version=encoding_version)
    return ac
```

The `filter_out_unwanted_mark()` function enables selective test execution:
- `@pytest.mark.only_fixture_params([...])` - Include only specified backends
- `@pytest.mark.skip_fixture_params([...])` - Exclude specified backends

Sources:
- [python/tests/conftest.py:536-576]()
- [python/tests/conftest.py:511-534]()
- [python/tests/conftest.py:56-73]()

### Error Simulation and Fault Injection

ArcticDB implements comprehensive error simulation to test resilience and error handling. The system includes multiple mechanisms for injecting faults and testing error recovery scenarios.

```mermaid
flowchart TB
    subgraph "Error Simulation Systems"
        MockS3Storage["mock_s3_with_error_simulation"]
        S3ClientWrapper["S3ClientTestWrapper"]
        RateLimitSimulation["Rate Limit Simulation"] 
    end
    
    subgraph "Error Types"
        NetworkErrors["Network Errors (S3Error#99)"]
        StorageExceptions["Storage Exceptions (S3Error#17)"]
        RateLimiting["HTTP 503 Slow Down"]
        PermissionErrors["Permission Errors"]
    end
    
    subgraph "Test Integration"
        TestS3StorageFailures["test_s3_storage_failures"]
        TestWrappedS3Storage["test_wrapped_s3_storage"]
        TestRacingConditions["test_racing_list_and_delete_nfs"]
    end
    
    MockS3Storage --> NetworkErrors
    MockS3Storage --> StorageExceptions
    S3ClientWrapper --> NetworkErrors
    RateLimitSimulation --> RateLimiting
    
    NetworkErrors --> TestS3StorageFailures
    StorageExceptions --> TestS3StorageFailures
    NetworkErrors --> TestWrappedS3Storage
    RateLimiting --> TestRacingConditions
```

#### Mock S3 Error Simulation

The `mock_s3_with_error_simulation` fixture provides symbol-name-based error injection:

```python
def test_s3_storage_failures(mock_s3_store_with_error_simulation):
    lib = mock_s3_store_with_error_simulation
    symbol_success = "symbol"
    symbol_fail_write = "symbol#Failure_Write_99_0"  # Triggers S3Error#99
    symbol_fail_read = "symbol#Failure_Read_17_0"    # Triggers S3Error#17
```

#### S3 Client Wrapper Testing  

The `S3ClientTestWrapper` enables runtime fault injection through configuration:

```python
with config_context("S3ClientTestWrapper.EnableFailures", 1):
    with config_context_string("S3ClientTestWrapper.FailureBucket", test_bucket_name):
        # This will trigger simulated failures for the specified bucket
        lib.write("symbol", data)
```

#### Rate Limiting Simulation

The test infrastructure includes HTTP 503 "Slow Down" response simulation for testing rate limit handling:

```python
# Enable rate limiting - next N requests will receive HTTP 503
requests.post(endpoint + "/rate_limit", b"0", verify=False)
# Disable rate limiting  
requests.post(endpoint + "/rate_limit", b"-1", verify=False)
```

Sources:
- [python/tests/integration/arcticdb/test_s3.py:34-50]()
- [python/tests/integration/arcticdb/test_s3.py:167-196]()
- [python/tests/conftest.py:668-678]()
- [python/arcticdb/storage_fixtures/s3.py:614-625]()

## Benchmarking System

ArcticDB uses Airspeed Velocity (ASV) to track performance metrics over time. The benchmarking system measures execution time and memory usage across different operation types and data sizes, providing comprehensive performance analysis.

```mermaid
flowchart TB
    subgraph "Benchmark Framework"
        ASV["Airspeed Velocity (ASV)"]
        BenchmarkClasses["Benchmark Classes"]
        EC2Runners["EC2 Benchmark Runners"]
    end
    
    subgraph "Core Benchmark Classes"
        BasicFunctions["BasicFunctions"]
        BatchBasicFunctions["BatchBasicFunctions"] 
        ModificationFunctions["ModificationFunctions"]
        IterateVersionChain["IterateVersionChain"]
        AWSLargeAppendTests["AWSLargeAppendTests"]
    end
    
    subgraph "Metrics Collected"
        TimeMetrics["time_* methods"]
        MemoryMetrics["peakmem_* methods"]
        QueryStatsMetrics["Query Statistics"]
    end
    
    subgraph "Storage Backends"
        LMDB["LMDB (20GB map_size)"]
        RealS3["Real S3 Storage"]
        AzureStorage["Azure Storage"]
    end
    
    ASV --> BenchmarkClasses
    BenchmarkClasses --> BasicFunctions
    BenchmarkClasses --> BatchBasicFunctions
    BenchmarkClasses --> ModificationFunctions
    BenchmarkClasses --> IterateVersionChain
    BenchmarkClasses --> AWSLargeAppendTests
    
    BasicFunctions --> TimeMetrics
    BasicFunctions --> MemoryMetrics
    ModificationFunctions --> QueryStatsMetrics
    
    BasicFunctions --> LMDB
    AWSLargeAppendTests --> RealS3
    ModificationFunctions --> AzureStorage
```

Sources:
- [python/benchmarks/basic_functions.py:32-156]()
- [python/benchmarks/real_modification_functions.py:45-325]()
- [python/benchmarks/version_chain.py:22-114]()
- [python/.asv/results/benchmarks.json:1-500]()

### Benchmark Framework Configuration

ArcticDB uses Airspeed Velocity (ASV) with specific configurations optimized for database performance testing. The framework provides consistent measurement across different hardware environments.

#### ASV Configuration Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `number` | Iterations per measurement | 5 (basic ops), 1 (modifications) |
| `repeat` | Number of measurement rounds | 0-3 |
| `rounds` | Statistical repetitions | 1-2 |
| `timeout` | Maximum test duration | 6000 seconds |
| `warmup_time` | Pre-measurement warmup | 0 (disabled for write tests) |
| `min_run_count` | Minimum measurements | 2 |

#### Storage Backend Configuration

Benchmarks use specific connection strings and configurations:

```python
class BasicFunctions:
    CONNECTION_STRING = "lmdb://basic_functions?map_size=20GB"
    
class ModificationFunctions: 
    CONNECTION_STRING = f"lmdb://{ARCTIC_DIR}?map_size=20GB"
    
class AWSLargeAppendTests:
    library_manager = TestLibraryManager(storage=Storage.AMAZON, name_benchmark="APPEND_LARGE")
```

#### Benchmark Discovery

ASV automatically discovers benchmark methods based on naming conventions:
- `time_*` methods measure execution time
- `peakmem_*` methods measure peak memory usage
- `setup()` and `teardown()` provide test isolation
- `setup_cache()` provides expensive initialization

Sources:
- [python/benchmarks/basic_functions.py:33-43]()
- [python/benchmarks/real_modification_functions.py:45-60]()
- [python/benchmarks/version_chain.py:22-32]()

### Basic Operations Benchmarks

The `BasicFunctions` and `BatchBasicFunctions` classes provide comprehensive benchmarking of core database operations. These benchmarks measure both single-symbol and batch operations across different data sizes.

#### BasicFunctions Class

```mermaid
classDiagram
    class BasicFunctions {
        +CONNECTION_STRING: str
        +params: [1_000_000, 1_500_000]
        +setup_cache()
        +setup(rows)
        +teardown(rows)
        +get_fresh_lib()
    }
    
    class TimeOperations {
        +time_read(rows)
        +time_write(rows) 
        +time_read_with_columns(rows)
        +time_read_with_date_ranges(rows)
        +time_read_with_date_ranges_query_builder(rows)
        +time_write_staged(rows)
    }
    
    class MemoryOperations {
        +peakmem_read(rows)
        +peakmem_write(rows)
        +peakmem_read_with_columns(rows)
        +peakmem_read_with_date_ranges(rows)
        +peakmem_write_staged(rows)
    }
    
    BasicFunctions --> TimeOperations
    BasicFunctions --> MemoryOperations
```

| Benchmark Method | Data Pattern | Purpose |
|------------------|--------------|---------|
| `time_read` / `peakmem_read` | Standard dataframes | Measure basic read performance |
| `time_write` / `peakmem_write` | Standard dataframes | Measure basic write performance |  
| `time_read_short_wide` | 5K rows × 30K columns | Test wide dataframe handling |
| `time_read_ultra_short_wide` | 1 row × 30K columns | Test extreme column counts |
| `time_read_with_columns` | Column projection | Test columnar read optimization |
| `time_read_with_date_ranges` | Time-based filtering | Test index-based filtering |
| `time_write_staged` | Staged writes | Test incomplete/staged write performance |

#### BatchBasicFunctions Class

Batch operations test multi-symbol performance:

```python
class BatchBasicFunctions:
    params = ([25_000, 50_000], [500, 1000])  # rows, num_symbols
    
    def time_write_batch(self, rows, num_symbols):
        payloads = [WritePayload(f"{sym}_sym", self.df) for sym in range(num_symbols)]
        self.fresh_lib.write_batch(payloads)
        
    def time_read_batch(self, rows, num_symbols):
        read_reqs = [ReadRequest(f"{sym}_sym") for sym in range(num_symbols)]
        self.lib.read_batch(read_reqs)
```

Sources:
- [python/benchmarks/basic_functions.py:32-156]()
- [python/benchmarks/basic_functions.py:158-248]()

### Query Statistics and Performance Monitoring

ArcticDB includes comprehensive query statistics tracking for performance analysis and optimization. The `query_stats` module provides detailed metrics about storage operations and their performance characteristics.

#### Query Statistics Collection

```mermaid
flowchart TB
    subgraph "Query Stats System"
        QueryStatsEnable["qs.enable()"]
        QueryStatsContext["qs.query_stats() context"]
        QueryStatsReset["qs.reset_stats()"]
        QueryStatsGet["qs.get_query_stats()"]
    end
    
    subgraph "Storage Operations Tracked"
        S3Operations["S3 Operations"]
        KeyTypes["Key Types"]
        Metrics["Performance Metrics"]
    end
    
    subgraph "S3 Operation Types"
        S3GetObject["S3_GetObject"]
        S3PutObject["S3_PutObject"] 
        S3ListObjectsV2["S3_ListObjectsV2"]
        S3DeleteObjects["S3_DeleteObjects"]
        S3HeadObject["S3_HeadObject"]
    end
    
    subgraph "Key Type Categories"  
        TABLEDATA["TABLE_DATA"]
        TABLEINDEX["TABLE_INDEX"]
        VERSION["VERSION"]
        VERSIONREF["VERSION_REF"]
        SYMBOLLIST["SYMBOL_LIST"]
        SNAPSHOTREF["SNAPSHOT_REF"]
    end
    
    QueryStatsEnable --> S3Operations
    S3Operations --> S3GetObject
    S3Operations --> S3PutObject
    S3Operations --> S3ListObjectsV2
    S3Operations --> S3DeleteObjects
    S3Operations --> S3HeadObject
    
    S3GetObject --> TABLEDATA
    S3GetObject --> TABLEINDEX
    S3PutObject --> VERSION
    S3PutObject --> VERSIONREF
    S3ListObjectsV2 --> SYMBOLLIST
    S3HeadObject --> SNAPSHOTREF
```

#### Statistics Output Format

Query statistics provide detailed breakdowns by operation type and key category:

```python
{
    "storage_operations": {
        "S3_GetObject": {
            "TABLE_DATA": {
                "count": 2,
                "size_bytes": 158,
                "total_time_ms": 31
            },
            "TABLE_INDEX": {
                "count": 2, 
                "size_bytes": 1990,
                "total_time_ms": 32
            }
        },
        "S3_PutObject": {
            "VERSION_REF": {
                "count": 2,
                "size_bytes": 1241,
                "total_time_ms": 31
            }
        }
    }
}
```

#### Performance Testing Integration

Query stats are extensively used in performance testing:

```python
def test_query_stats_read_write(s3_version_store_v1, clear_query_stats):
    qs.enable()
    s3_version_store_v1.write("a", 1)
    s3_version_store_v1.read("a") 
    stats = qs.get_query_stats()
    
    # Verify expected operation counts and performance
    assert stats["storage_operations"]["S3_GetObject"]["TABLE_DATA"]["count"] == 1
    assert stats["storage_operations"]["S3_PutObject"]["VERSION"]["size_bytes"] > 0
```

Sources:
- [python/tests/integration/toolbox/test_query_stats.py:7-85]()
- [python/tests/integration/toolbox/test_query_stats.py:234-320]()
- [python/tests/integration/toolbox/test_query_stats.py:415-506]()

### Modification Operations Benchmarks

ArcticDB includes specialized benchmarks for data modification operations that require careful setup and teardown to ensure valid measurements. These benchmarks test update, append, and delete operations under realistic conditions.

#### ModificationFunctions Class

```mermaid
flowchart TB
    subgraph "ModificationFunctions Setup"
        CopyOriginal["copytree(ARCTIC_DIR, ARCTIC_DIR_ORIGINAL)"]
        GenerateDataframes["LargeAppendDataModify cache generation"]
        SetupSymbols["Write initial dataframes"]
    end
    
    subgraph "Test Execution" 
        TimeUpdateSingle["time_update_single"]
        TimeUpdateHalf["time_update_half"]
        TimeUpdateUpsert["time_update_upsert"]
        TimeAppendLarge["time_append_large"] 
        TimeAppendSingle["time_append_single"]
        TimeDelete["time_delete"]
    end
    
    subgraph "Teardown Process"
        RestoreOriginal["rmtree(ARCTIC_DIR)"]
        CopyBack["copytree(ARCTIC_DIR_ORIGINAL, ARCTIC_DIR)"]
    end
    
    CopyOriginal --> GenerateDataframes
    GenerateDataframes --> SetupSymbols
    SetupSymbols --> TimeUpdateSingle
    SetupSymbols --> TimeUpdateHalf
    SetupSymbols --> TimeUpdateUpsert
    SetupSymbols --> TimeAppendLarge
    SetupSymbols --> TimeAppendSingle
    SetupSymbols --> TimeDelete
    
    TimeDelete --> RestoreOriginal
    RestoreOriginal --> CopyBack
```

Key characteristics of modification benchmarks:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `rounds` | 1 | Single measurement round |
| `number` | 1 | Single execution per setup/teardown |
| `repeat` | 3 | Three separate measurement cycles |
| `warmup_time` | 0 | No warmup (would invalidate write tests) |

#### Real Storage Modification Tests

The `AWSLargeAppendTests` class provides benchmarks against real AWS S3 storage:

```python
class AWSLargeAppendTests(AsvBase):
    params = [500_000, 1_000_000]  # num_rows
    library_manager = TestLibraryManager(storage=Storage.AMAZON, name_benchmark="APPEND_LARGE")
    
    def time_update_single(self, cache, num_rows):
        self.lib.update(self.symbol, self.cache.update_single_dict[num_rows])
        
    def time_append_large(self, cache, num_rows):
        large: pd.DataFrame = self.appends_list.pop(0)
        self.lib.append(self.symbol, large)
```

#### Data Generation Strategy

The `LargeAppendDataModify` class generates sequential, non-overlapping dataframes:

```python
def get_time_at_fraction_of_df(fraction, rows):
    end_time = pd.Timestamp("1/1/2023")
    time_delta = pd.tseries.offsets.DateOffset(seconds=round(rows * (fraction - 1)))
    return end_time + time_delta
```

This ensures that:
- Update operations target existing time ranges
- Append operations extend beyond existing data
- Upsert operations can create new time ranges
- No temporal overlap causes data conflicts

Sources:
- [python/benchmarks/basic_functions.py:259-411]()
- [python/benchmarks/real_modification_functions.py:45-189]()
- [python/benchmarks/basic_functions.py:250-254]()

### Version Chain Performance Benchmarks

The `IterateVersionChain` class specifically tests performance with long version histories, measuring how operations scale with version chain length and different caching strategies.

#### IterateVersionChain Configuration

```mermaid
classDiagram
    class IterateVersionChain {
        +CONNECTION_STRING: "lmdb://version_chain?map_size=20GB"
        +params: [25_000], ["forever", "default", "never"], [0.0, 0.99]
        +param_names: ["num_versions", "caching", "deleted"]
        +setup_cache()
        +setup(num_versions, caching, deleted)
    }
    
    class CachingStrategies {
        +forever: sys.maxsize reload interval
        +default: standard reload interval  
        +never: 0 reload interval
    }
    
    class VersionOperations {
        +time_load_all_versions()
        +time_list_undeleted_versions()
        +time_read_v0()
        +time_read_from_epoch()
        +time_read_alternating()
    }
    
    IterateVersionChain --> CachingStrategies
    IterateVersionChain --> VersionOperations
```

#### Version Chain Setup Strategy

The benchmark creates version chains with controlled deletion patterns:

```python
def setup_cache(self):
    for num_versions in num_versions_list:
        for deleted in deleted_list:  # [0.0, 0.99] - fraction deleted
            symbol = self.symbol(num_versions, deleted)
            for i in range(num_versions):
                lib.write(symbol, small_df)
                if (i == math.floor(deleted * num_versions)):
                    lib.delete(symbol)  # Delete at specified fraction
```

#### Caching Strategy Impact

The benchmark tests three different `VersionMap.ReloadInterval` configurations:

| Caching Mode | Configuration | Impact |
|-------------|---------------|---------|
| `"never"` | `ReloadInterval = 0` | Always reload from storage |
| `"default"` | Default interval | Standard caching behavior |
| `"forever"` | `ReloadInterval = sys.maxsize` | Cache indefinitely |

#### Version Access Patterns

Different access patterns test various performance characteristics:

```python
def time_read_v0(self, num_versions, caching, deleted):
    # Test reading first version (may be deleted)
    try:
        self.lib.read(symbol, as_of=0)
    except(NoSuchVersionException):
        pass

def time_read_from_epoch(self, num_versions, caching, deleted):
    # Test timestamp-based access
    self.lib.read(symbol, as_of=datetime.datetime.utcfromtimestamp(0))

def time_read_alternating(self, num_versions, caching, deleted):
    # Test mixed access patterns
    self.read_from_epoch(symbol)
    self.read_v0(symbol)
```

Sources:
- [python/benchmarks/version_chain.py:22-114]()
- [python/benchmarks/version_chain.py:35-53]()
- [python/benchmarks/version_chain.py:74-96]()

## 3. Continuous Integration Testing

ArcticDB integrates testing and benchmarking into its CI/CD pipeline using GitHub Actions. This ensures that new code changes maintain quality and performance standards.

```mermaid
flowchart TB
    PR["Pull Request"] --> CI["GitHub Actions CI"]
    
    subgraph "CI Process"
        BuildTests["Build Code"]
        RunUnitTests["Run Unit Tests"]
        RunIntegrationTests["Run Integration Tests"]
        RunBenchmarks["Run Selected Benchmarks"]
    end
    
    CI --> BuildTests
    BuildTests --> RunUnitTests
    RunUnitTests --> RunIntegrationTests
    RunIntegrationTests --> RunBenchmarks
    
    subgraph "Test Matrix"
        PythonVersions["Python Versions"]
        OperatingSystems["Operating Systems"]
        StorageBackends["Storage Backends"]
    end
    
    RunUnitTests --> PythonVersions
    RunUnitTests --> OperatingSystems
    RunIntegrationTests --> StorageBackends
```

The CI/CD pipeline includes:
- Building the C++ core with CMake
- Running tests across multiple Python versions
- Running tests across multiple operating systems
- Testing different storage backends
- Running selected benchmarks to detect performance regressions

Sources:
- [python/tests/conftest.py:7-69]()

This comprehensive testing and benchmarking system ensures that ArcticDB maintains high quality and performance standards as the codebase evolves.

---


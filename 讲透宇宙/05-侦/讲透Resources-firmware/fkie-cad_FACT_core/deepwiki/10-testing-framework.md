<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 10 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [src/config.py](src/config.py)
- [src/config/fact-core-config.toml](src/config/fact-core-config.toml)
- [src/conftest.py](src/conftest.py)
- [src/helperFunctions/tag.py](src/helperFunctions/tag.py)
- [src/test/common_helper.py](src/test/common_helper.py)
- [src/test/integration/common.py](src/test/integration/common.py)
- [src/test/integration/scheduler/test_cycle_with_tags.py](src/test/integration/scheduler/test_cycle_with_tags.py)
- [src/test/integration/scheduler/test_regression_virtual_file_path.py](src/test/integration/scheduler/test_regression_virtual_file_path.py)
- [src/test/integration/scheduler/test_unpack_analyse_and_compare.py](src/test/integration/scheduler/test_unpack_analyse_and_compare.py)
- [src/test/integration/scheduler/test_unpack_and_analyse.py](src/test/integration/scheduler/test_unpack_and_analyse.py)
- [src/test/integration/scheduler/test_unpack_only.py](src/test/integration/scheduler/test_unpack_only.py)
- [src/test/integration/statistic/test_update.py](src/test/integration/statistic/test_update.py)
- [src/test/integration/statistic/test_work_load.py](src/test/integration/statistic/test_work_load.py)
- [src/test/integration/web_interface/rest/base.py](src/test/integration/web_interface/rest/base.py)
- [src/test/unit/helperFunctions/test_tag.py](src/test/unit/helperFunctions/test_tag.py)
- [src/test/unit/test_config.py](src/test/unit/test_config.py)
- [src/test/unit/web_interface/test_app_show_analysis.py](src/test/unit/web_interface/test_app_show_analysis.py)
- [src/test/unit/web_interface/test_dependency_graph.py](src/test/unit/web_interface/test_dependency_graph.py)
- [src/web_interface/components/dependency_graph.py](src/web_interface/components/dependency_graph.py)
- [src/web_interface/templates/dependency_graph.html](src/web_interface/templates/dependency_graph.html)

</details>



The Testing Framework provides the infrastructure for testing FACT components through pytest fixtures, mock objects, test data factories, and integration test patterns. This system enables unit testing of individual components in isolation as well as integration testing of complete pipelines involving unpacking, analysis, and comparison workflows.

For information about specific test patterns for individual subsystems, see the relevant component documentation (e.g., [Backend Analysis System](#5) for analysis plugin testing, [Web Interface](#4) for frontend testing).

---

## Purpose and Scope

The testing framework consists of three main layers:

1. **Configuration Management**: Pytest fixtures that provide isolated test configurations and temporary directories
2. **Test Utilities and Mocks**: Helper functions for creating test objects and mock implementations of system components
3. **Integration Testing Infrastructure**: Support for testing complete workflows with event synchronization and queue management

---

## Configuration Fixture System

FACT uses pytest's fixture mechanism to provide isolated test configurations that prevent tests from interfering with the production environment or each other.

### Configuration Fixtures

```mermaid
graph TB
    subgraph "Fixture Hierarchy"
        docker["docker_mount_base_dir<br/>Temporary docker mount"]
        fw_storage["firmware_file_storage_directory<br/>Temporary firmware storage"]
        
        common["common_config<br/>Common configuration"]
        backend["backend_config<br/>Backend configuration"]
        frontend["frontend_config<br/>Frontend configuration"]
        
        patch["_patch_config<br/>Auto-applied patch"]
        plugin["analysis_plugin<br/>Plugin instance"]
    end
    
    docker --> common
    fw_storage --> backend
    common --> backend
    common --> frontend
    
    common --> patch
    backend --> patch
    frontend --> patch
    
    patch --> plugin
    
    style patch fill:#f9f9f9
    style plugin fill:#f9f9f9
```

**Configuration Fixture Architecture**: The fixture hierarchy creates temporary directories and isolated configurations for each test.

Sources: [src/conftest.py:19-179]()

The configuration system is implemented through several key fixtures defined in [src/conftest.py]():

| Fixture | Purpose | Auto-applied |
|---------|---------|--------------|
| `docker_mount_base_dir` | Creates temporary directory for docker mounts with correct permissions | No |
| `firmware_file_storage_directory` | Creates temporary directory for firmware binaries | No |
| `common_config` | Provides test-specific common configuration | No |
| `backend_config` | Provides test-specific backend configuration | No |
| `frontend_config` | Provides test-specific frontend configuration | No |
| `_patch_config` | Patches `config` module with test configurations | Yes (autouse=True) |
| `analysis_plugin` | Creates configured analysis plugin instance | No |

### Configuration Overrides

Tests can override configuration values using pytest markers:

```python
@pytest.mark.common_config_overwrite({'logging': {'level': 'DEBUG'}})
@pytest.mark.backend_config_overwrite({'throw_exceptions': False})
@pytest.mark.frontend_config_overwrite({'results_per_page': 5})
def test_with_custom_config(common_config, backend_config, frontend_config):
    assert backend_config.throw_exceptions is False
```

The marker values are merged with the default test configuration using `deep_update` [src/conftest.py:93-94]().

### Test Database Configuration

The configuration system automatically redirects database connections to test-specific databases:

- PostgreSQL: Uses `test_database` instead of `database` [src/conftest.py:70]()
- Redis: Uses `test_db` instead of `fact_db` [src/conftest.py:48]()
- Test-specific log files to prevent writing to production logs [src/conftest.py:61-64]()

Sources: [src/conftest.py:36-156]()

---

## Test Data Factories

The `common_helper` module provides factory functions for creating test objects with consistent, predictable data.

### Test Object Creation

```mermaid
graph LR
    subgraph "Factory Functions"
        get_dir["get_test_data_dir()<br/>Returns test data path"]
        create_fw["create_test_firmware()<br/>Creates Firmware object"]
        create_fo["create_test_file_object()<br/>Creates FileObject"]
        gen_analysis["generate_analysis_entry()<br/>Creates analysis result"]
    end
    
    subgraph "Pre-built Objects"
        TEST_FW["TEST_FW<br/>Standard test firmware"]
        TEST_FW_2["TEST_FW_2<br/>Second test firmware"]
        TEST_TEXT_FILE["TEST_TEXT_FILE<br/>Test file object"]
    end
    
    get_dir --> create_fw
    get_dir --> create_fo
    create_fw --> TEST_FW
    create_fw --> TEST_FW_2
    create_fo --> TEST_TEXT_FILE
    gen_analysis -.-> create_fw
    gen_analysis -.-> create_fo
```

**Test Data Factory Structure**: Factory functions and pre-built test objects for common testing scenarios.

Sources: [src/test/common_helper.py:20-128]()

### Factory Function Reference

**`get_test_data_dir() -> Path`** [src/test/common_helper.py:20-24]()
- Returns the absolute path to `src/test/data` directory
- Used as base path for loading test firmware files

**`create_test_firmware(...) -> Firmware`** [src/test/common_helper.py:27-74]()
- Creates a `Firmware` object with pre-populated analysis results
- Parameters include `device_class`, `device_name`, `vendor`, `bin_path`, `version`
- Includes dummy analysis results for `dummy`, `unpacker`, and `file_type` plugins
- Default binary: `container/test.zip`

**`create_test_file_object(...) -> FileObject`** [src/test/common_helper.py:77-110]()
- Creates a `FileObject` with pre-populated analysis results
- Parameters include `bin_path`, `uid`, `analyses`
- Default binary: `get_files_test/testfile1`

**`generate_analysis_entry(...) -> dict`** [src/test/common_helper.py:306-319]()
- Creates a properly structured analysis result dictionary
- Parameters: `plugin_version`, `analysis_date`, `summary`, `tags`, `analysis_result`
- Returns dict with `plugin_version`, `analysis_date`, `summary`, `tags`, `result` keys

### Pre-built Test Objects

The module provides several pre-instantiated test objects [src/test/common_helper.py:113-127]():

```python
TEST_FW = create_test_firmware(device_class='test class', ...)
TEST_FW_2 = create_test_firmware(device_name='test_firmware_2', bin_path='container/test.7z')
TEST_TEXT_FILE = create_test_file_object()
COMPARISON_ID = f'{TEST_FW.uid};{TEST_FW_2.uid}'
```

These objects are used throughout the test suite for consistency.

Sources: [src/test/common_helper.py:113-133]()

---

## Mock Components

The testing framework provides mock implementations of major system components to enable isolated unit testing.

### Mock Class Hierarchy

```mermaid
graph TB
    subgraph "Database Mocks"
        CommonDB["CommonDatabaseMock<br/>Simulates database operations"]
        MockDB["MockDbInterface<br/>Minimal DB interface"]
    end
    
    subgraph "Storage Mocks"
        MockFS["MockFSOrganizer<br/>Simulates file storage"]
    end
    
    subgraph "Component Mocks"
        MockFO["MockFileObject<br/>Simple file object"]
    end
    
    subgraph "Intercom Mocks"
        IntercomMock["CommonIntercomMock<br/>Simulates IPC"]
    end
    
    CommonDB -.provides.-> TEST_FW
    CommonDB -.provides.-> TEST_FW_2
    CommonDB -.provides.-> TEST_TEXT_FILE
    
    MockFS -.uses.-> TemporaryDirectory
```

**Mock Component Structure**: Mock classes simulate system components for isolated testing.

Sources: [src/test/common_helper.py:136-267](), [src/test/integration/common.py:5-47]()

### CommonDatabaseMock

The `CommonDatabaseMock` class [src/test/common_helper.py:143-267]() simulates database operations without requiring an actual database connection:

**Key Methods**:
- `get_object(uid, analysis_filter=None)`: Returns pre-built test objects based on UID
- `get_hid(uid, root_uid=None)`: Returns `'TEST_FW_HID'`
- `exists(uid)`: Checks if UID is one of the test objects
- `get_comparison_result(comparison_id)`: Returns mock comparison data
- `comparison_exists(comparison_id)`: Checks if comparison ID matches test data

**Usage Pattern**:
```python
@pytest.mark.WebInterfaceUnitTestConfig(database_mock_class=CommonDatabaseMock)
class TestMyComponent:
    def test_something(self, test_client):
        # Database operations will use CommonDatabaseMock
        result = test_client.get(f'/analysis/{TEST_FW.uid}')
```

Sources: [src/test/common_helper.py:143-267]()

### MockFSOrganizer

The `MockFSOrganizer` class [src/test/integration/common.py:5-30]() provides a temporary file storage system for integration tests:

**Key Methods**:
- `store_file(file_object)`: Stores binary in temporary directory
- `delete_file(uid)`: Removes file by UID
- `generate_path_from_uid(uid)`: Returns path for given UID
- `shutdown()`: Cleans up temporary directory

This mock uses Python's `TemporaryDirectory` to create isolated storage that is automatically cleaned up after tests complete [src/test/integration/common.py:7]().

Sources: [src/test/integration/common.py:5-30]()

### MockDbInterface

A minimal database interface mock [src/test/integration/common.py:32-47]() for integration tests that don't require full database functionality:

```python
class MockDbInterface:
    def __init__(self, *_, **__):
        self._objects = {}
    
    def add_object(self, fo_fw):
        self._objects[fo_fw.uid] = fo_fw
```

This is used when tests only need to verify that objects are being stored but don't need to query them back [src/test/integration/scheduler/test_unpack_and_analyse.py:11]().

Sources: [src/test/integration/common.py:32-47]()

---

## Test Utilities

The framework provides various utility functions to simplify common testing tasks.

### Assertion Helpers

**`assert_search_result(response, included, excluded)`** [src/test/common_helper.py:322-331]()
- Validates search results contain expected files
- Checks for proper page rendering and absence of error messages
- Used in web interface search tests

**`wait_for_event(expression, timeout, check_interval, inverted)`** [src/test/common_helper.py:333-342]()
- Polls for a condition to become true
- Supports timeout and configurable check intervals
- Can be inverted to wait for condition to become false
- Used extensively in integration tests for synchronization

### Setup and Teardown Helpers

**`setup_test_tables(db_setup)`** [src/test/common_helper.py:297-299]()
- Creates database tables for testing
- Sets appropriate privileges

**`clear_test_tables(db_setup)`** [src/test/common_helper.py:302-303]()
- Drops all tables from test database
- Ensures clean state between tests

**`store_binary_on_file_system(tmp_dir, test_object)`** [src/test/common_helper.py:291-294]()
- Stores test object binary in temporary directory
- Creates necessary subdirectories based on UID

Sources: [src/test/common_helper.py:291-342]()

---

## Integration Testing Architecture

Integration tests verify complete workflows involving multiple components working together. The framework provides special support for scheduler-based integration tests.

### Scheduler Test Configuration

Integration tests use a custom marker to configure the test environment:

```python
@pytest.mark.SchedulerTestConfig(
    items_to_analyze=15,        # Expected number of analysis operations
    items_to_unpack=4,          # Expected number of unpacking operations
    start_processes=True,       # Start worker processes
    pipeline=True,              # Test full pipeline
    backend_db_class=BackendDbInterface,  # Database class to use
)
def test_full_pipeline(
    unpacking_scheduler,
    analysis_scheduler,
    comparison_scheduler,
    analysis_finished_event,
    backend_db,
):
    # Test code here
```

The `SchedulerTestConfig` marker configures:
- Expected workload for synchronization
- Whether to start actual worker processes
- Whether to test the full pipeline or isolated components
- Which database interface implementation to use

Sources: [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:15-21](), [src/test/integration/scheduler/test_cycle_with_tags.py:10-14]()

### Integration Test Fixtures

```mermaid
graph TB
    subgraph "Scheduler Fixtures"
        unpack_sched["unpacking_scheduler<br/>UnpackingScheduler instance"]
        analysis_sched["analysis_scheduler<br/>AnalysisScheduler instance"]
        compare_sched["comparison_scheduler<br/>ComparisonScheduler instance"]
    end
    
    subgraph "Database Fixtures"
        backend_db["backend_db<br/>BackendDbInterface"]
        frontend_db["frontend_db<br/>FrontEndDbInterface"]
        comparison_db["comparison_db<br/>ComparisonDbInterface"]
        stats_db["stats_update_db<br/>StatsUpdateDbInterface"]
    end
    
    subgraph "Synchronization Fixtures"
        analysis_event["analysis_finished_event<br/>Event for analysis completion"]
        compare_event["comparison_finished_event<br/>Event for comparison completion"]
        unpack_event["unpacking_finished_event<br/>Event for unpacking completion"]
        unpack_counter["unpacking_finished_counter<br/>Counter for unpacked items"]
    end
    
    subgraph "Queue Fixtures"
        post_analysis["post_analysis_queue<br/>Analyzed objects"]
        post_unpack["post_unpack_queue<br/>Unpacked objects"]
    end
    
    unpack_sched --> unpack_event
    unpack_sched --> post_unpack
    analysis_sched --> analysis_event
    analysis_sched --> post_analysis
    compare_sched --> compare_event
    
    unpack_sched -.uses.-> backend_db
    analysis_sched -.uses.-> backend_db
    compare_sched -.uses.-> comparison_db
```

**Integration Test Fixture Structure**: Fixtures provide schedulers, databases, synchronization primitives, and queues.

Sources: Inferred from integration test usage patterns

### Event Synchronization Pattern

Integration tests use threading events to synchronize with asynchronous operations:

```python
def test_unpack_analyse_and_compare(
    unpacking_scheduler,
    analysis_scheduler,
    analysis_finished_event,
    comparison_finished_event,
):
    # Add firmware for processing
    unpacking_scheduler.add_task(test_fw_1)
    unpacking_scheduler.add_task(test_fw_2)
    
    # Wait for analysis to complete
    assert analysis_finished_event.wait(timeout=20)
    
    # Add comparison task
    comparison_scheduler.add_task((compare_id, False))
    
    # Wait for comparison to complete
    assert comparison_finished_event.wait(timeout=10)
    
    # Verify results
    result = comparison_db.get_comparison_result(compare_id)
    assert result is not None
```

The events are set by the schedulers when the expected workload (configured via `SchedulerTestConfig.items_to_analyze`) is completed.

Sources: [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:33-56]()

### Pipeline Testing Pattern

Full pipeline tests verify the complete flow from firmware upload through unpacking, analysis, and comparison:

```mermaid
graph LR
    subgraph "Test Setup"
        create["Create test firmware"]
        config["Configure via marker"]
    end
    
    subgraph "Execution Flow"
        submit["Submit to unpacking"]
        wait_unpack["Wait for unpacking"]
        wait_analysis["Wait for analysis"]
        submit_compare["Submit comparison"]
        wait_compare["Wait for comparison"]
    end
    
    subgraph "Verification"
        check_db["Check database"]
        check_results["Verify analysis results"]
        check_comparison["Verify comparison"]
    end
    
    create --> config
    config --> submit
    submit --> wait_unpack
    wait_unpack --> wait_analysis
    wait_analysis --> submit_compare
    submit_compare --> wait_compare
    wait_compare --> check_db
    check_db --> check_results
    check_results --> check_comparison
```

**Pipeline Test Flow**: Complete workflow testing from submission through verification.

Sources: [src/test/integration/scheduler/test_unpack_analyse_and_compare.py:14-56]()

### Queue-Based Verification

For tests that need to verify intermediate results, queues provide access to processed objects:

```python
def test_unpack_and_analyse(
    unpacking_scheduler,
    post_analysis_queue,
):
    unpacking_scheduler.add_task(test_fw)
    
    processed_container = {}
    for _ in range(4 * 2):  # 4 files * 2 plugins
        uid, plugin, analysis_result = post_analysis_queue.get(timeout=3)
        processed_container.setdefault(uid, {})[plugin] = analysis_result
    
    assert len(processed_container) == 4
    assert all(
        sorted(analyses) == ['file_hashes', 'file_type']
        for analyses in processed_container.values()
    )
```

The `post_analysis_queue` contains tuples of `(uid, plugin_name, analysis_result)` for each completed analysis [src/test/integration/scheduler/test_unpack_and_analyse.py:21-22]().

Sources: [src/test/integration/scheduler/test_unpack_and_analyse.py:8-30]()

---

## Testing Patterns by Component

### Analysis Plugin Testing

Analysis plugins are tested using the `analysis_plugin` fixture with the `AnalysisPluginTestConfig` marker:

```python
@pytest.mark.AnalysisPluginTestConfig(
    plugin_class=MyPlugin,
    start_processes=False,  # Not supported for AnalysisPluginV0
)
def test_my_plugin(analysis_plugin):
    test_file = create_test_file_object()
    result = analysis_plugin.analyze(test_file, {}, {})
    assert result['some_key'] == 'expected_value'
```

The fixture handles plugin instantiation and configuration patching [src/conftest.py:196-248]().

Sources: [src/conftest.py:181-248]()

### Web Interface Testing

Web interface tests use custom markers to configure mocks:

```python
@pytest.mark.WebInterfaceUnitTestConfig(
    intercom_mock_class=CustomIntercomMock,
    database_mock_class=CustomDbMock,
)
class TestWebComponent:
    def test_endpoint(self, test_client):
        response = test_client.get('/some/endpoint')
        assert response.status_code == 200
```

The `test_client` fixture provides a Flask test client configured with the specified mocks [src/test/unit/web_interface/test_app_show_analysis.py:50]().

Sources: [src/test/unit/web_interface/test_app_show_analysis.py:50-104]()

### Virtual File Path Testing

VFP regression tests verify correct handling of file collisions across multiple firmware images:

```python
@pytest.mark.flaky(reruns=3)  # May fail on busy CI
@pytest.mark.SchedulerTestConfig(items_to_unpack=4)
def test_check_collision(
    frontend_db,
    unpacking_scheduler,
    unpacking_finished_event,
):
    # Add first firmware
    add_test_file(unpacking_scheduler, 'regression_one')
    assert unpacking_finished_event.wait(timeout=25)
    
    # Add second firmware with same file
    add_test_file(unpacking_scheduler, 'regression_two')
    assert unpacking_finished_event.wait(timeout=25)
    
    # Verify file has VFPs from both parents
    fo = frontend_db.get_object(TARGET_UID)
    assert len(fo.virtual_file_path) == 2
```

These tests ensure files appearing in multiple firmware images are properly tracked [src/test/integration/scheduler/test_regression_virtual_file_path.py:32-52]().

Sources: [src/test/integration/scheduler/test_regression_virtual_file_path.py:1-84]()

### Statistics Testing

Statistics tests verify aggregation and filtering functionality:

```python
def test_get_mitigation_stats(stats_updater, backend_db):
    # Add test data
    _add_objects_with_summary('exploit_mitigations', summaries, backend_db)
    
    # Get statistics
    stats = stats_updater.get_exploit_mitigations_stats()
    
    # Verify aggregation
    assert stats['exploit_mitigations'] == [
        ('NX enabled', 1, 0.5),
        ('NX disabled', 1, 0.5),
        ...
    ]
```

The `stats_updater` fixture provides a `StatsUpdater` instance configured for testing [src/test/integration/statistic/test_update.py:10-13]().

Sources: [src/test/integration/statistic/test_update.py:10-50]()

---

## Configuration Testing

The configuration system itself is tested to ensure proper validation and loading:

```python
def test_load(monkeypatch):
    # Undo test config patching
    monkeypatch.undo()
    
    # Load actual config file
    load(path=CONFIG_PATH)
    
    # Verify all components loaded
    assert config.common is not None
    assert config.backend is not None
    assert config.frontend is not None
    
    # Verify defaults applied
    assert config.common.temp_dir_path == '/tmp'
```

Configuration validation is tested by creating invalid configs and verifying proper error handling [src/test/unit/test_config.py:29-38]().

Sources: [src/test/unit/test_config.py:17-38]()

---

## Test Data Directory Structure

Test data files are organized in `src/test/data/`:

- `container/` - Various container formats (ZIP, 7z) for unpacking tests
- `get_files_test/` - Simple test files for file operations
- `regression_one`, `regression_two` - Firmware images for VFP collision tests
- Various individual test files for specific plugin tests

The `get_test_data_dir()` function provides the base path for accessing these files [src/test/common_helper.py:20-24]().

Sources: [src/test/common_helper.py:20-24]()

---


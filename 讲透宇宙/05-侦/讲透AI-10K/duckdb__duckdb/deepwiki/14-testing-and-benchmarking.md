<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 14 Testing and Benchmarking · fetched 2026-11-19 -->

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/ci/run_tests.py](scripts/ci/run_tests.py)
- [scripts/ci/test_run_tests.py](scripts/ci/test_run_tests.py)
- [scripts/ci/test_runner_wrapper.bat.in](scripts/ci/test_runner_wrapper.bat.in)
- [scripts/ci/test_runner_wrapper.py](scripts/ci/test_runner_wrapper.py)
- [scripts/test_zero_initialize.py](scripts/test_zero_initialize.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/README.md](test/README.md)
- [test/helpers/CMakeLists.txt](test/helpers/CMakeLists.txt)
- [test/helpers/test_config.cpp](test/helpers/test_config.cpp)
- [test/helpers/test_helpers.cpp](test/helpers/test_helpers.cpp)
- [test/include/test_config.hpp](test/include/test_config.hpp)
- [test/include/test_helpers.hpp](test/include/test_helpers.hpp)
- [test/py/test_temp_dir_contract.py](test/py/test_temp_dir_contract.py)
- [test/sql/storage/nested/struct_of_lists_unaligned.test](test/sql/storage/nested/struct_of_lists_unaligned.test)
- [test/sqlite/CMakeLists.txt](test/sqlite/CMakeLists.txt)
- [test/sqlite/result_helper.cpp](test/sqlite/result_helper.cpp)
- [test/sqlite/result_helper.hpp](test/sqlite/result_helper.hpp)
- [test/sqlite/sqllogic_command.cpp](test/sqlite/sqllogic_command.cpp)
- [test/sqlite/sqllogic_command.hpp](test/sqlite/sqllogic_command.hpp)
- [test/sqlite/sqllogic_parser.cpp](test/sqlite/sqllogic_parser.cpp)
- [test/sqlite/sqllogic_parser.hpp](test/sqlite/sqllogic_parser.hpp)
- [test/sqlite/sqllogic_test_logger.cpp](test/sqlite/sqllogic_test_logger.cpp)
- [test/sqlite/sqllogic_test_logger.hpp](test/sqlite/sqllogic_test_logger.hpp)
- [test/sqlite/sqllogic_test_runner.cpp](test/sqlite/sqllogic_test_runner.cpp)
- [test/sqlite/sqllogic_test_runner.hpp](test/sqlite/sqllogic_test_runner.hpp)
- [test/sqlite/test_sqllogictest.cpp](test/sqlite/test_sqllogictest.cpp)
- [test/unittest.cpp](test/unittest.cpp)
- [third_party/catch/catch.hpp](third_party/catch/catch.hpp)
- [tools/sqllogic/tests/test_require_env.py](tools/sqllogic/tests/test_require_env.py)

</details>



DuckDB’s test infrastructure combines SQLLogicTest scripts with C++ unit tests and configurable test execution. The SQLLogicTest runner executes test files and checks query results; the CMake test setup assembles the `unittest` executable and its test components. Test configuration and temporary-directory helpers support controlled, isolated runs. [test/sqlite/test_sqllogictest.cpp:18-46](), [test/sqlite/result_helper.cpp:63-110](), [test/CMakeLists.txt:45-73](), [test/helpers/test_config.cpp:23-75]()

This page summarizes the system and links to child pages for details:
- [SQLLogicTest Framework](#14.1)
- [Test Configurations and Data](#14.2)
- [Benchmark Framework](#14.3)

Sources: [test/sqlite/test_sqllogictest.cpp:18-46](), [test/sqlite/result_helper.cpp:63-110](), [test/CMakeLists.txt:45-73](), [test/helpers/test_config.cpp:23-75]()

---

## Core Testing Components

The test setup connects test discovery and configuration to execution and result checking. The `unittest` executable includes SQLLogicTest registration, while the CMake configuration adds C++ test areas when enabled. [test/unittest.cpp:22-30](), [test/CMakeLists.txt:45-73]()

### System Architecture Overview

**Test Infrastructure: concepts mapped to code entities**

```mermaid
graph TD
    TestFiles["SQLLogicTest files"] --> IsSQLLogicTestFile["IsSQLLogicTestFile"]
    IsSQLLogicTestFile --> RegisterSQLLogicTest["register_sqllogic_test_case"]
    RegisterSQLLogicTest --> RunSQLLogicTest["RunSQLLogicTest"]
    RunSQLLogicTest --> Runner["SQLLogicTestRunner"]
    Runner --> Execute["ExecuteFile / ExecuteStream"]
    Execute --> ResultCheck["TestResultHelper::CheckQueryResult"]
    TestConfig["TestConfiguration"] --> Runner
    Catch["Catch test runner"] --> UnitTests["C++ unit test targets"]
    CMake["test/CMakeLists.txt"] --> UnitTests
```

Sources: [test/sqlite/test_sqllogictest.cpp:18-50](), [test/sqlite/test_sqllogictest.cpp:80-138](), [test/sqlite/sqllogic_test_runner.cpp:28-42](), [test/sqlite/result_helper.cpp:63-110](), [test/CMakeLists.txt:45-73]()

### Test Configuration

`TestConfiguration` defines options for test behavior, including thread limits, storage version, test selection and skipping, initialization scripts, and extension autoloading. The SQLLogicTest runner obtains a test configuration, creates a `DBConfig`, and applies configured settings before running tests. Temporary-directory options provide run- and test-level isolation, with configurable cleanup behavior. [test/helpers/test_config.cpp:23-75](), [test/sqlite/sqllogic_test_runner.cpp:28-35](), [test/sqlite/sqllogic_test_runner.cpp:63-78](), [test/include/test_helpers.hpp:89-146]()

For details on configuration matrices, fixtures, fuzzing corpora, and extension test harnesses, see [Test Configurations and Data](#14.2).

Sources: [test/helpers/test_config.cpp:23-75](), [test/sqlite/sqllogic_test_runner.cpp:28-35](), [test/sqlite/sqllogic_test_runner.cpp:63-78](), [test/include/test_helpers.hpp:89-146]()

---

## SQLLogicTest Framework

SQLLogicTest files are discovered by extension and registered as test cases. `RunSQLLogicTest` constructs a `SQLLogicTestRunner` and dispatches the test body to `ExecuteFile` or `ExecuteStream`. `TestResultHelper::CheckQueryResult` converts query results and compares them with expected values, with support for sorting and hash-based comparison. [test/sqlite/test_sqllogictest.cpp:18-46](), [test/sqlite/test_sqllogictest.cpp:80-138](), [test/sqlite/result_helper.cpp:63-110](), [test/sqlite/result_helper.cpp:130-160]()

For the runner, test format and commands, comparison behavior, helpers, Python runner, and statement verification modes, see [SQLLogicTest Framework](#14.1).

Sources: [test/sqlite/test_sqllogictest.cpp:18-46](), [test/sqlite/test_sqllogictest.cpp:80-138](), [test/sqlite/result_helper.cpp:63-110](), [test/sqlite/result_helper.cpp:130-160]()

---

## Test Configurations and Data

Test configuration options let runs vary test selection, database settings, extension loading, and other execution conditions. The shared helpers also manage per-run and per-test temporary directories, and can retain directories or database files according to the configured cleanup disposition. [test/helpers/test_config.cpp:23-75](), [test/include/test_helpers.hpp:89-146]()

For the configuration matrix, fixtures, fuzzer and OSS-Fuzz corpora, and extension test harnesses, see [Test Configurations and Data](#14.2).

Sources: [test/helpers/test_config.cpp:23-75](), [test/include/test_helpers.hpp:89-146]()

---

## C++ Unit Tests and Test Orchestration

The CMake test configuration conditionally adds C++ test areas, including API, catalog, common, optimizer, serialization, SQL, and persistence tests. It builds the `unittest` executable and links it with test helpers and the relevant DuckDB libraries. [test/CMakeLists.txt:45-73](), [test/CMakeLists.txt:137-152]()

For test data and configuration details, see [Test Configurations and Data](#14.2).

Sources: [test/CMakeLists.txt:45-73](), [test/CMakeLists.txt:137-152]()

---

## Benchmark Framework

Benchmarking is covered by a separate framework and child page. That page describes the benchmark runner, interpreted `.benchmark` format, regression testing tools, and benchmark suite organization.

For details, see [Benchmark Framework](#14.3).

Sources: [test/CMakeLists.txt:45-73]()

---

## Test Runner Flow

**Test execution: concepts mapped to code entities**

```mermaid
graph LR
    ConfigFile["Test configuration"] --> TestConfiguration["TestConfiguration"]
    TestConfiguration --> GetTestConfig["GetTestConfig"]
    GetTestConfig --> SQLLogicTestRunner["SQLLogicTestRunner"]
    SQLLogicTestRunner --> ExecuteFile["ExecuteFile"]
    SQLLogicTestRunner --> ExecuteStream["ExecuteStream"]
    ExecuteFile --> QueryResult["QueryResult"]
    ExecuteStream --> QueryResult
    QueryResult --> CheckQueryResult["TestResultHelper::CheckQueryResult"]
    CheckQueryResult --> Logger["SQLLogicTestLogger"]
```

Sources: [test/helpers/test_config.cpp:23-75](), [test/sqlite/sqllogic_test_runner.cpp:28-35](), [test/sqlite/test_sqllogictest.cpp:129-138](), [test/sqlite/result_helper.cpp:63-110](), [test/sqlite/sqllogic_test_logger.cpp:17-39]()

---


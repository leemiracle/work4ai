<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 8 Logging and Reporting · fetched 2026-11-17 -->

# Logging and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seleniumbase/core/create_db_tables.sql](seleniumbase/core/create_db_tables.sql)
- [seleniumbase/core/log_helper.py](seleniumbase/core/log_helper.py)
- [seleniumbase/core/mysql.py](seleniumbase/core/mysql.py)
- [seleniumbase/core/report_helper.py](seleniumbase/core/report_helper.py)
- [seleniumbase/core/s3_manager.py](seleniumbase/core/s3_manager.py)
- [seleniumbase/core/testcase_manager.py](seleniumbase/core/testcase_manager.py)
- [seleniumbase/fixtures/errors.py](seleniumbase/fixtures/errors.py)
- [seleniumbase/masterqa/__init__.py](seleniumbase/masterqa/__init__.py)
- [seleniumbase/masterqa/master_qa.py](seleniumbase/masterqa/master_qa.py)
- [seleniumbase/plugins/base_plugin.py](seleniumbase/plugins/base_plugin.py)
- [seleniumbase/plugins/basic_test_info.py](seleniumbase/plugins/basic_test_info.py)
- [seleniumbase/plugins/db_reporting_plugin.py](seleniumbase/plugins/db_reporting_plugin.py)
- [seleniumbase/plugins/page_source.py](seleniumbase/plugins/page_source.py)
- [seleniumbase/plugins/s3_logging_plugin.py](seleniumbase/plugins/s3_logging_plugin.py)

</details>



This page provides a high-level overview of SeleniumBase's built-in logging and reporting systems, artifact collection, HTML reporting, and external storage integrations. SeleniumBase automatically captures failure artifacts (screenshots, page source, and test info), generates customizable HTML reports and live dashboards, and supports syncing test results to external systems such as MySQL databases and Amazon S3 buckets.

For deep technical details on individual subsystems, see the child pages:
- For failure artifact capture, log structure, and `log_helper.py`, see [Test Logging and Failure Artifacts](#8.1).
- For HTML reports, `--dashboard`, `--junit-xml`, and `report_helper.py`, see [HTML Reports and Dashboard](#8.2).
- For MySQL-based test result reporting and `db_reporting_plugin.py`, see [Database Integration](#8.3).
- For Amazon S3 log uploads and `s3_manager.py`, see [S3 Cloud Logging](#8.4).
- For the full `nose.plugins` and `pytest11` plugin architecture, see [Plugin System and Extension Points](#8.5).

---

## System Architecture

SeleniumBase's logging and reporting system operates across two test runner integrations — **pytest** and **nosetests (pynose)** — sharing a common core in `seleniumbase/core/log_helper.py` and `seleniumbase/core/report_helper.py`. The outer plugins intercept test lifecycle events and delegate to these core modules.

**Logging and Reporting Component Map**

```mermaid
graph TD
    subgraph "Test Runners"
        PT["pytest"]
        NT["nosetests / pynose"]
    end

    subgraph "Plugin Layer"
        PP["pytest_plugin.py\n(pytest11 entry point)"]
        BP["base_plugin.py\n(Base nose plugin)"]
        BTI["basic_test_info.py\n(nose plugin)"]
        PS["page_source.py\n(nose plugin)"]
        DBP["db_reporting_plugin.py\n(nose plugin)"]
        S3P["s3_logging_plugin.py\n(nose plugin)"]
    end

    subgraph "Core Layer"
        LH["log_helper.py"]
        RH["report_helper.py"]
        MySQL["mysql.py\nDatabaseManager"]
        S3["s3_manager.py\nS3LoggingBucket"]
    end

    subgraph "Output"
        LL["latest_logs/"]
        AL["archived_logs/"]
        LREP["latest_report/\n(HTML report)"]
        DB[("MySQL DB")]
        S3B[("Amazon S3 Bucket")]
        DASH["dashboard.html"]
    end

    PT --> PP
    NT --> BP
    NT --> BTI
    NT --> PS
    NT --> DBP
    NT --> S3P

    PP --> LH
    BP --> LH
    BP --> RH
    BTI --> LH
    PS --> LH
    DBP --> MySQL
    S3P --> S3

    LH --> LL
    LH --> AL
    RH --> LREP
    MySQL --> DB
    S3 --> S3B
    PP --> DASH
```

Sources: [seleniumbase/core/log_helper.py:1-10](), [seleniumbase/core/report_helper.py:1-13](), [seleniumbase/plugins/base_plugin.py:1-15](), [seleniumbase/plugins/db_reporting_plugin.py:1-10](), [seleniumbase/plugins/s3_logging_plugin.py:1-10]()

---

## Directory Layout

Log files from the most recent run are written to `latest_logs/` (defined by `constants.Logs.LATEST`). When archiving is enabled, the previous run's logs are moved into a timestamped subdirectory under `archived_logs/` (defined by `constants.Logs.SAVED`). For details, see [Test Logging and Failure Artifacts](#8.1).

**Log Directory Structure**

```mermaid
graph TD
    CWD["Current Working Directory"]
    CWD --> LL["latest_logs/\n(constants.Logs.LATEST)"]
    CWD --> AL["archived_logs/\n(constants.Logs.SAVED)"]
    CWD --> DF["downloaded_files/\n(constants.Files.DOWNLOADS_FOLDER)"]
    CWD --> LR["latest_report/\n(settings.LATEST_REPORT_DIR)"]

    LL --> T1["test_module.py::TestClass::test_name/"]
    T1 --> SS["screenshot.png\n(settings.SCREENSHOT_NAME)"]
    T1 --> PG["page_source.html\n(settings.PAGE_SOURCE_NAME)"]
    T1 --> BI["basic_test_info.txt\n(settings.BASIC_INFO_NAME)"]
    T1 --> SR["skip_reason.txt\n(skipped tests only)"]

    AL --> ARC["logs_<unix_timestamp>/"]
    ARC --> T2["(same structure as latest_logs)"]

    DF --> DASH["dashboard.json\n(constants.Dashboard.DASH_JSON)"]
    DF --> PIE["dash_pie.json\n(constants.Dashboard.DASH_PIE)"]
    DF --> LOCK["dashboard.lock\n(constants.Dashboard.LOCKFILE)"]
```

Sources: [seleniumbase/fixtures/constants.py:85-92](), [seleniumbase/core/log_helper.py:543-598]()

---

## Core Logging Functions

`seleniumbase/core/log_helper.py` provides the low-level functions called at test failure time.

| Function | Purpose |
|---|---|
| `log_screenshot(test_logpath, driver, screenshot, get)` | Saves a PNG screenshot to the log folder. Accepts a pre-captured base64 blob or captures from the driver. [seleniumbase/core/log_helper.py:22-52]() |
| `log_page_source(test_logpath, driver, source)` | Saves the current page HTML to the log folder. Injects a `<base href>` tag so the file renders correctly when opened locally. [seleniumbase/core/log_helper.py:465-492]() |
| `log_test_failure_data(test, test_logpath, driver, browser, url)` | Writes `basic_test_info.txt` with test ID, last URL, duration, browser/driver versions, timestamp, traceback, and exception message. [seleniumbase/core/log_helper.py:124-219]() |
| `log_skipped_test_data(test, test_logpath, driver, browser, reason)` | Writes `skip_reason.txt` for skipped tests. [seleniumbase/core/log_helper.py:222-261]() |
| `log_folder_setup(log_path, archive_logs)` | Clears or archives the `latest_logs/` folder before a new test run begins. [seleniumbase/core/log_helper.py:543-575]() |
| `archive_logs_if_set(log_path, archive_logs)` | Copies `latest_logs/` contents into `archived_logs/logs_<timestamp>/` if archiving is enabled. [seleniumbase/core/log_helper.py:578-589]() |
| `clear_empty_logs()` | Removes the `latest_logs/` and `archived_logs/` directories if they are empty. [seleniumbase/core/log_helper.py:592-598]() |
| `get_test_id(test)` | Resolves the canonical test identifier string (handles pytest, nosetests, Behave, and context-manager formats). [seleniumbase/core/log_helper.py:495-540]() |
| `get_last_page(driver)` | Returns the current URL from the driver, or a warning string if the browser is closed. [seleniumbase/core/log_helper.py:449-462]() |

Sources: [seleniumbase/core/log_helper.py:22-598]()

---

## Artifact Capture on Failure

**Failure artifact capture data flow**

```mermaid
sequenceDiagram
    participant "Test Runner" as TR
    participant "base_plugin / pytest_plugin" as PL
    participant "log_helper.py" as LH
    participant "latest_logs/<test_id>/" as FS

    TR->>PL: "test failure detected"
    PL->>LH: "log_test_failure_data(test, logpath, driver, browser)"
    LH->>FS: "write basic_test_info.txt"
    PL->>LH: "log_page_source(logpath, driver)"
    LH->>FS: "write page_source.html"
    PL->>LH: "log_screenshot(logpath, driver)"
    LH->>FS: "write screenshot.png"
```

Sources: [seleniumbase/core/log_helper.py:124-219](), [seleniumbase/plugins/base_plugin.py:297-334]()

The `basic_test_info.txt` file contains detailed metadata including the browser and driver versions retrieved via `get_browser_version` and `get_driver_name_and_version`. For further details, see [Test Logging and Failure Artifacts](#8.1).

Sources: [seleniumbase/core/log_helper.py:90-121](), [seleniumbase/core/log_helper.py:174-188]()

---

## Database Integration (MySQL)

The `DBReporting` nose plugin (`db_reporting_plugin.py`) records test results in a MySQL database. It utilizes `TestcaseManager` to perform insertions and updates into the `test_run_data` and `test_execution` tables. For configuration details, credentials, and schema files, see [Database Integration](#8.3).

**DB reporting entity map**

```mermaid
graph LR
    subgraph "Code Entity Space"
        DBP["db_reporting_plugin.py\nDBReporting"]
        TCM["testcase_manager.py\nTestcaseManager"]
        DM["mysql.py\nDatabaseManager"]
        Payload["TestcaseDataPayload"]
    end

    subgraph "Data Space"
        Table1["test_execution\n(MySQL Table)"]
        Table2["test_run_data\n(MySQL Table)"]
    end

    DBP --> TCM
    TCM --> DM
    TCM -- "insert_execution_data" --> Table1
    TCM -- "insert_testcase_data" --> Table2
    Payload -- "get_params" --> DM
```

Sources: [seleniumbase/plugins/db_reporting_plugin.py:8-110](), [seleniumbase/core/testcase_manager.py:4-77](), [seleniumbase/core/create_db_tables.sql:1-30]()

---

## S3 Cloud Logging

The `S3Logging` plugin uploads test logs to Amazon S3 via `S3LoggingBucket` in `s3_manager.py`. For complete configuration instructions, see [S3 Cloud Logging](#8.4).

**S3 logging entity map**

```mermaid
graph LR
    subgraph "Code Entity Space"
        S3P["s3_logging_plugin.py\nS3Logging"]
        S3M["s3_manager.py\nS3LoggingBucket"]
        Boto["boto3.Session"]
    end

    subgraph "Cloud Space"
        Bucket["Amazon S3 Bucket\n(S3_LOG_BUCKET)"]
        Index["index.html\n(Cloud Log Index)"]
    end

    S3P -- "afterTest" --> S3M
    S3M --> Boto
    Boto -- "upload_file" --> Bucket
    S3M -- "upload_index_file" --> Index
```

Sources: [seleniumbase/plugins/s3_logging_plugin.py:1-46](), [seleniumbase/core/s3_manager.py:6-89]()

---

## Configuration Reference

| Symbol | Location | Default / Value | Effect |
|---|---|---|---|
| `Logs.LATEST` | `constants.py` | `"latest_logs"` | Name of the current-run log directory. [seleniumbase/fixtures/constants.py:90]() |
| `Logs.SAVED` | `constants.py` | `"archived_logs"` | Name of the archive directory. [seleniumbase/fixtures/constants.py:91]() |
| `Files.DOWNLOADS_FOLDER` | `constants.py` | `"downloaded_files"` | Directory for downloaded files and lockfiles. [seleniumbase/fixtures/constants.py:81]() |
| `State.PASSED` | `constants.py` | `"Passed"` | DB state for passed tests. [seleniumbase/fixtures/constants.py:495]() |
| `State.FAILED` | `constants.py` | `"Failed"` | DB state for failed tests. [seleniumbase/fixtures/constants.py:495]() |

Sources: [seleniumbase/fixtures/constants.py:76-495]()

---


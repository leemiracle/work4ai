<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · page 4 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive details on the MobSF REST API, which enables programmatic interaction with the Mobile Security Framework's capabilities for mobile application security testing.

## Overview

MobSF provides a REST API that allows you to automate mobile app security testing workflows, integrate with CI/CD pipelines, and access all core functionality including static analysis, dynamic analysis, and report generation. This reference covers API authentication, available endpoints, required parameters, and response formats.

### API Authentication

All API requests are validated by `RestApiAuthMiddleware` ([mobsf/MobSF/views/api/api_middleware.py]()), registered as the first entry in the `MIDDLEWARE` tuple in `settings.py`. The middleware checks for the API key in either of two request headers:

| Header Name | Example |
|---|---|
| `Authorization` | `Authorization: <api_key>` |
| `X-Mobsf-Api-Key` | `X-Mobsf-Api-Key: <api_key>` |

The API key is resolved at startup by the `api_key()` function in [mobsf/MobSF/init.py:193-214](), which checks in order:

1. Docker secret file (`MOBSF_API_KEY_FILE` env var pointing to a file path)
2. Environment variable `MOBSF_API_KEY`
3. SHA-256 hash of the `secret` file in `MOBSF_HOME`

The current API key is displayed in the web UI at `/api_docs` (rendered by `api_docs()` in [mobsf/MobSF/views/home.py:195-211]()) and printed to stdout on startup via `print_version()`.

Sources:
- [mobsf/MobSF/init.py:193-214]()
- [mobsf/MobSF/views/home.py:195-211]()
- [mobsf/MobSF/settings.py:206-212]()

## API Architecture

**REST API routing and module structure**

```mermaid
flowchart TD
    Client["REST API Client"] --> |"Authorization or X-Mobsf-Api-Key header"| Middleware["RestApiAuthMiddleware\n(api_middleware.py)"]
    Middleware --> URLs["urls.py\n/api/v1/..."]

    URLs --> SA["api_static_analysis.py\n/api/v1/upload\n/api/v1/scan\n/api/v1/report_json\netc."]
    URLs --> ADZ["api_android_dynamic_analysis.py\n/api/v1/dynamic/...\n/api/v1/android/...\n/api/v1/frida/..."]
    URLs --> AIDZ["api_ios_dynamic_analysis.py\n/api/v1/ios/...\n/api/v1/frida/ios_instrument\n/api/v1/dynamic/ios_report_json"]

    SA --> StaticAnalyzer["StaticAnalyzer views\n(android / ios / windows)"]
    SA --> |"make_api_response()"| Resp1["JSON Response"]
    ADZ --> DynamicAnalyzer["DynamicAnalyzer views\n(android operations / frida)"]
    ADZ --> |"make_api_response()"| Resp2["JSON Response"]
    AIDZ --> CorelliumViews["Corellium views\n(corellium_instance.py\ntests_frida.py)"]
    AIDZ --> |"make_api_response()"| Resp3["JSON Response"]

    StaticAnalyzer --> DB["RecentScansDB\nStaticAnalyzerAndroid\nStaticAnalyzerIOS"]
    StaticAnalyzer --> FS["UPLD_DIR / DWD_DIR\n(uploads / downloads)"]
```

All API responses are constructed with `make_api_response()` from `api_middleware.py`, which wraps a Python dict as a JSON `HttpResponse` with the appropriate HTTP status code.

Sources:
- [mobsf/MobSF/urls.py:83-180]()
- [mobsf/MobSF/settings.py:206-212]()
- [mobsf/MobSF/views/api/api_static_analysis.py:1-45]()
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-45]()

## API Authentication Flow

**How `RestApiAuthMiddleware` validates requests**

```mermaid
sequenceDiagram
    participant C as "REST Client"
    participant M as "RestApiAuthMiddleware\n(api_middleware.py)"
    participant I as "api_key()\n(init.py)"
    participant E as "API Endpoint\n(api_static_analysis.py etc.)"

    C->>M: "HTTP Request\nAuthorization: <key>\nor X-Mobsf-Api-Key: <key>"
    M->>I: "Resolve expected API key\n(Docker secret / env var / secret file)"
    I->>M: "Expected key value"

    alt "Key matches"
        M->>E: "Forward request"
        E->>C: "JSON response via make_api_response()"
    else "Key missing or wrong"
        M->>C: "HTTP 401 Unauthorized"
    end
```

Sources:
- [mobsf/MobSF/settings.py:206-212]()
- [mobsf/MobSF/init.py:193-214]()

## API Endpoints

The API endpoints are organized into the following categories:

### Static Analysis Endpoints

Implemented in `mobsf/MobSF/views/api/api_static_analysis.py`. See page [4.1]() for full parameter and response documentation.

| Endpoint | Method | View Function | Description |
|---|---|---|---|
| `/api/v1/upload` | POST | `api_upload` | Upload a file for analysis |
| `/api/v1/scan` | POST | `api_scan` | Trigger scan on an uploaded file |
| `/api/v1/scan_logs` | POST | `api_scan_logs` | Stream live scan log output |
| `/api/v1/search` | GET/POST | `api_search` | Search scans by hash, name, or package |
| `/api/v1/scans` | GET | `api_recent_scans` | List recent scans |
| `/api/v1/tasks` | GET | `api_tasks` | List async scan task queue |
| `/api/v1/delete_scan` | POST | `api_delete_scan` | Delete a scan and its files |
| `/api/v1/scorecard` | POST | `api_scorecard` | Get AppSec scorecard for a scan |
| `/api/v1/download_pdf` | POST | `api_pdf_report` | Download PDF report |
| `/api/v1/report_json` | POST | `api_json_report` | Get full JSON report |
| `/api/v1/view_source` | POST | `api_view_source` | View a decompiled source file |
| `/api/v1/compare` | POST | `api_compare` | Compare two scans |
| `/api/v1/suppress_by_rule` | POST | `api_suppress_by_rule_id` | Suppress findings by rule ID |
| `/api/v1/suppress_by_files` | POST | `api_suppress_by_files` | Suppress findings by file path |
| `/api/v1/list_suppressions` | POST | `api_list_suppressions` | List active suppressions |
| `/api/v1/delete_suppression` | POST | `api_delete_suppression` | Delete a suppression |

Sources:
- [mobsf/MobSF/urls.py:85-102]()
- [mobsf/MobSF/views/api/api_static_analysis.py:39-250]()
- [mobsf/templates/general/apidocs.html:28-46]()

### Android Dynamic Analysis Endpoints

Implemented in `mobsf/MobSF/views/api/api_android_dynamic_analysis.py`. See page [4.2]() for full parameter and response documentation.

| Endpoint | Method | View Function | Description |
|---|---|---|---|
| `/api/v1/dynamic/get_apps` | POST | `api_get_apps` | List installed apps available for dynamic analysis |
| `/api/v1/dynamic/start_analysis` | POST | `api_start_analysis` | Start dynamic analysis session |
| `/api/v1/dynamic/stop_analysis` | POST | `api_stop_analysis` | Stop dynamic analysis session |
| `/api/v1/dynamic/report_json` | POST | `api_dynamic_report` | Get Android dynamic analysis JSON report |
| `/api/v1/android/logcat` | POST | `api_logcat` | Stream logcat output |
| `/api/v1/android/mobsfy` | POST | `api_mobsfy` | MobSFy the connected VM/emulator/device |
| `/api/v1/android/adb_command` | POST | `api_adb_execute` | Execute an ADB shell command |
| `/api/v1/android/root_ca` | POST | `api_root_ca` | Install or remove MobSF Root CA |
| `/api/v1/android/global_proxy` | POST | `api_global_proxy` | Set or unset global HTTP(S) proxy |
| `/api/v1/android/activity` | POST | `api_act_tester` | Trigger exported activity tester |
| `/api/v1/android/start_activity` | POST | `api_start_activity` | Start a specific activity |
| `/api/v1/android/tls_tests` | POST | `api_tls_tester` | Run TLS/SSL security tests |
| `/api/v1/frida/instrument` | POST | `api_instrument` | Instrument app with Frida scripts |
| `/api/v1/frida/api_monitor` | POST | `api_api_monitor` | Start Frida API monitor |
| `/api/v1/frida/get_dependencies` | POST | `api_get_dependencies` | Get Frida script dependencies |
| `/api/v1/frida/logs` | POST | `api_frida_logs` | Get Frida instrumentation logs |
| `/api/v1/frida/list_scripts` | POST | `api_list_frida_scripts` | List available Frida scripts |
| `/api/v1/frida/get_script` | POST | `api_get_script_content` | Retrieve content of a Frida script |
| `/api/v1/dynamic/view_source` | POST | `api_dynamic_view_file` | View a file from a dynamic analysis session |

Sources:
- [mobsf/MobSF/urls.py:104-125]()
- [mobsf/templates/general/apidocs.html:49-69]()

### iOS Dynamic Analysis Endpoints

Implemented in `mobsf/MobSF/views/api/api_ios_dynamic_analysis.py`. These endpoints wrap Corellium instance operations via `CorelliumAPI`, `CorelliumInstanceAPI`, and `CorelliumAgentAPI` (see [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py]()). See page [4.2]() for full parameter and response documentation.

| Endpoint | Method | View Function | Description |
|---|---|---|---|
| `/api/v1/ios/corellium_supported_models` | POST | `api_corellium_get_supported_models` | List supported Corellium device models |
| `/api/v1/ios/corellium_ios_versions` | POST | `api_corellium_get_supported_ios_versions` | List supported iOS versions for a model |
| `/api/v1/ios/corellium_create_ios_instance` | POST | `api_corellium_create_ios_instance` | Create a jailbroken iOS VM in Corellium |
| `/api/v1/ios/dynamic_analysis` | POST | `api_ios_dynamic_analysis` | Run iOS dynamic analysis |
| `/api/v1/ios/corellium_start_instance` | POST | `api_corellium_start_instance` | Start a Corellium iOS VM |
| `/api/v1/ios/corellium_stop_instance` | POST | `api_corellium_stop_instance` | Stop a Corellium iOS VM |
| `/api/v1/ios/corellium_unpause_instance` | POST | `api_corellium_unpause_instance` | Unpause a Corellium iOS VM |
| `/api/v1/ios/corellium_reboot_instance` | POST | `api_corellium_reboot_instance` | Reboot a Corellium iOS VM |
| `/api/v1/ios/corellium_destroy_instance` | POST | `api_corellium_destroy_instance` | Destroy a Corellium iOS VM |
| `/api/v1/ios/corellium_list_apps` | POST | `api_corellium_instance_list_apps` | List apps installed on a Corellium instance |
| `/api/v1/ios/setup_environment` | POST | `api_setup_environment` | Setup Frida/SSH environment for dynamic analysis |
| `/api/v1/ios/dynamic_analyzer` | POST | `api_ios_dynamic_analyzer` | Render iOS dynamic analyzer state |
| `/api/v1/ios/run_app` | POST | `api_run_app` | Run an app on the Corellium instance |
| `/api/v1/ios/stop_app` | POST | `api_stop_app` | Stop a running app |
| `/api/v1/ios/remove_app` | POST | `api_remove_app` | Uninstall an app |
| `/api/v1/ios/take_screenshot` | POST | `api_take_screenshot` | Capture a screenshot of the device |
| `/api/v1/ios/get_app_container_path` | POST | `api_get_app_container_path` | Get the on-device container path for an app |
| `/api/v1/ios/network_capture` | POST | `api_network_capture` | Start or stop network capture (PCAP) |
| `/api/v1/ios/live_pcap_download` | POST | `api_live_pcap_download` | Download a live PCAP file |
| `/api/v1/ios/ssh_execute` | POST | `api_ssh_execute` | Execute a command over SSH |
| `/api/v1/ios/download_app_data` | POST | `api_download_app_data` | Download app data directory |
| `/api/v1/ios/instance_input` | POST | `api_instance_input` | Send touch/input events to the instance |
| `/api/v1/ios/system_logs` | POST | `api_system_logs` | Get device system logs |
| `/api/v1/ios/file_upload` | POST | `api_device_file_upload` | Upload a file to the device |
| `/api/v1/ios/file_download` | POST | `api_device_file_download` | Download a file from the device |
| `/api/v1/frida/ios_instrument` | POST | `api_ios_instrument` | Instrument iOS app with Frida |
| `/api/v1/dynamic/ios_report_json` | POST | `api_ios_view_report` | Get iOS dynamic analysis JSON report |

Sources:
- [mobsf/MobSF/urls.py:127-180]()
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:21-100]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:64-89]()
- [mobsf/templates/general/apidocs.html:73-93]()

## API Request/Response Flow

**Static analysis scan lifecycle via the REST API**

```mermaid
sequenceDiagram
    participant C as "REST Client"
    participant U as "api_upload()\n(api_static_analysis.py)"
    participant S as "api_scan()\n(api_static_analysis.py)"
    participant SA as "static_analyzer() or\nstatic_analyzer_ios()\nor staticanalyzer_windows()"
    participant DB as "RecentScansDB\nStaticAnalyzerAndroid\nStaticAnalyzerIOS"
    participant R as "api_json_report() or\napi_pdf_report()"

    C->>U: "POST /api/v1/upload\nfile=<binary>"
    U->>DB: "add_to_recent_scan()\nhandle_uploaded_file()"
    U->>C: "{hash, scan_type, file_name, analyzer}"

    C->>S: "POST /api/v1/scan\nhash=<md5>"
    S->>SA: "Dispatch to platform analyzer"
    SA->>DB: "Store analysis results"
    SA->>C: "Full analysis JSON via make_api_response()"

    C->>R: "POST /api/v1/report_json\nhash=<md5>"
    R->>DB: "Read stored results"
    R->>C: "JSON report"
```

Sources:
- [mobsf/MobSF/views/api/api_static_analysis.py:39-100]()
- [mobsf/MobSF/views/scanning.py:16-60]()

## Key API Request Examples

### 1. Upload a File

**Endpoint:** `POST /api/v1/upload` — handled by `api_upload()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `file`: binary file content (APK, IPA, XAPK, AAB, APPX, etc.)

**Response:**
```json
{
  "hash": "<md5_of_file>",
  "scan_type": "apk",
  "file_name": "example.apk",
  "analyzer": "static_analyzer"
}
```

### 2. Scan a File

**Endpoint:** `POST /api/v1/scan` — handled by `api_scan()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `hash`: MD5 hash returned from `/api/v1/upload`

**Response:** Full JSON analysis report (same structure as `api_json_report()`).

### 3. Download PDF Report

**Endpoint:** `POST /api/v1/download_pdf` — handled by `api_pdf_report()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `hash`: MD5 hash of a completed scan

**Response:** `application/pdf` binary content.

### 4. Start Android Dynamic Analysis

**Endpoint:** `POST /api/v1/dynamic/start_analysis` — handled by `api_start_analysis()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `hash`: MD5 hash of the APK to analyze

**Response:**
```json
{
  "status": "ok",
  "message": "Dynamic Analysis Started"
}
```

### 5. Get JSON Report

**Endpoint:** `POST /api/v1/report_json` — handled by `api_json_report()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `hash`: MD5 hash of a completed scan

**Response:** Complete JSON report object from the database model (`StaticAnalyzerAndroid` or `StaticAnalyzerIOS`).

## Error Handling

API errors are returned with appropriate HTTP status codes:

- `400 Bad Request`: Invalid parameters
- `401 Unauthorized`: Invalid or missing API key
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Missing required parameters
- `500 Internal Server Error`: Server-side error

Error responses include a JSON body with an error message:

```json
{
  "error": "Error message description"
}
```

Sources:
- [mobsf/MobSF/views/api/api_static_analysis.py:64-73]()
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:36-44]()

## Async Analysis

When `MOBSF_ASYNC_ANALYSIS=1` is set, scans are queued via Django Q rather than executed synchronously. The API workflow in async mode:

1. `POST /api/v1/upload` — stores the file, returns `hash`
2. `POST /api/v1/scan` — enqueues a task via `async_analysis()`, returns immediately
3. `GET /api/v1/tasks` — handled by `api_tasks()`, polls `EnqueuedTask` model for status
4. `POST /api/v1/report_json` — retrieve results once the task reaches `Success` state

**Async scan task lifecycle**

```mermaid
flowchart TD
    Upload["POST /api/v1/upload\napi_upload()"] --> |"handle_uploaded_file()\nadd_to_recent_scan()"| UploadDir["UPLD_DIR/<hash>/"]
    Scan["POST /api/v1/scan\napi_scan()"] --> |"async_analysis()\ndjango_q task"| Queue["Q_CLUSTER\n(scan_queue)"]
    Queue --> Worker["DjangoQ Worker\nasync_task.py"]
    Worker --> |"static_analyzer()\nor static_analyzer_ios()"| Analyzer["Platform Analyzer"]
    Analyzer --> DB["StaticAnalyzerAndroid\nor StaticAnalyzerIOS"]
    Worker --> |"Scan Queued -> Started ->\nSuccess or Failed"| TaskDB["EnqueuedTask model"]

    Client["REST Client"] --> |"GET /api/v1/tasks\napi_tasks()"| TaskDB
    Client --> |"POST /api/v1/report_json\napi_json_report()"| DB
```

Sources:
- [mobsf/MobSF/settings.py:349-363]()

## API Usage Notes

| Topic | Detail |
|---|---|
| **Rate limiting** | Default `RATELIMIT = '7/m'` (7 requests/minute), configured via `MOBSF_RATELIMIT` env var |
| **Upload size limit** | `DATA_UPLOAD_MAX_MEMORY_SIZE = 256 MB` (configurable in `settings.py`) |
| **API-only mode** | Set `MOBSF_API_ONLY=1` to disable the web UI and serve only `/api/v1/` routes |
| **Async analysis** | `MOBSF_ASYNC_ANALYSIS=1` enables task queuing; `MOBSF_ASYNC_ANALYSIS_TIMEOUT` (default 60 min) controls worker timeout |
| **HTTPS** | In production deployments behind Nginx, the API is served over HTTPS. The `SECURE_PROXY_SSL_HEADER` setting is pre-configured for reverse proxy use. |

Sources:
- [mobsf/MobSF/settings.py:124-127]()
- [mobsf/MobSF/settings.py:246-246]()
- [mobsf/MobSF/settings.py:349-363]()
- [mobsf/MobSF/settings.py:370-370]()

## Integration with CI/CD Pipelines

MobSF's REST API is designed to integrate with continuous integration and continuous deployment pipelines. You can:

1. Upload and scan apps automatically as part of your build process
2. Fail builds based on security findings
3. Generate reports for security reviews
4. Compare new versions with previous ones for security regression

The API can be used with popular CI/CD tools like Jenkins, GitHub Actions, GitLab CI, etc.

For complete API documentation with examples, you can access the `/api_docs` endpoint in your MobSF installation.

Sources:
- [mobsf/templates/general/apidocs.html:15-26]()
- [mobsf/MobSF/views/home.py:195-211]()

---


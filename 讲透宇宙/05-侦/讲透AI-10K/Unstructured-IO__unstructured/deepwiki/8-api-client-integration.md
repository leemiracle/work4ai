<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 8 API Client Integration · fetched 2026-11-19 -->

# API Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [test_unstructured/partition/html/test_parser.py](test_unstructured/partition/html/test_parser.py)
- [test_unstructured/partition/html/test_partition.py](test_unstructured/partition/html/test_partition.py)
- [test_unstructured/partition/test_api.py](test_unstructured/partition/test_api.py)
- [test_unstructured/partition/test_md.py](test_unstructured/partition/test_md.py)
- [test_unstructured/staging/test_weaviate.py](test_unstructured/staging/test_weaviate.py)
- [test_unstructured/test_safe_http.py](test_unstructured/test_safe_http.py)
- [unstructured/partition/api.py](unstructured/partition/api.py)
- [unstructured/partition/html/parser.py](unstructured/partition/html/parser.py)
- [unstructured/partition/html/partition.py](unstructured/partition/html/partition.py)
- [unstructured/partition/md.py](unstructured/partition/md.py)
- [unstructured/safe_http.py](unstructured/safe_http.py)

</details>



## Purpose and Scope

This page documents the API client integration layer that enables remote document partitioning via the Unstructured REST API. The system provides Python functions for calling hosted or self-hosted API instances, including retry configuration, batch processing, and response deserialization. It also includes safe HTTP fetching mechanisms with SSRF protection for partitioning content directly from URLs.

For information about local partitioning (running partitioners directly within your Python process), see [Core Partitioning System](). For details about specific document format processors, see [Document Format Processors]().

---

## System Overview

The API client integration provides two primary access patterns:

1.  **Python SDK Integration** - `partition_via_api()` and `partition_multiple_via_api()` functions that wrap the `UnstructuredClient` SDK.
2.  **Safe HTTP Fetching** - The `safe_get()` utility used by format-specific partitioners (like `partition_html` and `partition_md`) to securely retrieve remote content while protecting against Server-Side Request Forgery (SSRF).

Both partitioning methods submit documents to the Unstructured API endpoint, which internally runs the same partitioning logic as the local library. The API returns structured JSON that is deserialized into `Element` objects using `elements_from_json()` or `elements_from_dicts()`.

**Sources:** [unstructured/partition/api.py:1-342](), [unstructured/partition/api.py:14-15](), [unstructured/safe_http.py:1-5]()

---

## API Client Architecture

```mermaid
graph TB
    subgraph "User Code"
        USER_CALL["partition_via_api()<br/>or partition_multiple_via_api()"]
    end
    
    subgraph "unstructured/partition/api.py"
        PARAM_VAL["Parameter Validation<br/>exactly_one(filename, file)"]
        FILE_PREP["File Preparation<br/>shared.Files construction"]
        RETRY_CONFIG["get_retries_config()<br/>Retry configuration cascade"]
        SDK_INIT["UnstructuredClient<br/>SDK initialization"]
    end
    
    subgraph "unstructured_client SDK"
        SDK_CLIENT["UnstructuredClient"]
        GENERAL["General.partition()"]
        OPERATIONS["operations.PartitionRequest"]
        SHARED["shared.PartitionParameters"]
        RETRIES["retries.RetryConfig"]
    end
    
    subgraph "API Endpoint"
        API["Unstructured API<br/>https://api.unstructured.io/<br/>or self-hosted"]
        AUTO_PARTITION["partition() orchestrator<br/>(same as local)"]
    end
    
    subgraph "Response Processing"
        RAW_RESP["response.raw_response.text<br/>(JSON string)"]
        DESERIAL["elements_from_json()<br/>or elements_from_dicts()"]
        ELEMENTS["List[Element]<br/>Return to user"]
    end
    
    USER_CALL --> PARAM_VAL
    PARAM_VAL --> FILE_PREP
    FILE_PREP --> RETRY_CONFIG
    RETRY_CONFIG --> SDK_INIT
    SDK_INIT --> SDK_CLIENT
    
    SDK_CLIENT --> OPERATIONS
    SDK_CLIENT --> SHARED
    SDK_CLIENT --> RETRIES
    
    OPERATIONS --> GENERAL
    SHARED --> GENERAL
    RETRIES --> GENERAL
    
    GENERAL --> API
    API --> AUTO_PARTITION
    
    AUTO_PARTITION --> RAW_RESP
    RAW_RESP --> DESERIAL
    DESERIAL --> ELEMENTS
    ELEMENTS --> USER_CALL
```

**API Client Request Flow**

The diagram shows how user calls flow through validation, SDK construction, API invocation, and response deserialization. The SDK handles HTTP transport, authentication, and retry logic, while the API endpoint runs the full partitioning pipeline remotely.

**Sources:** [unstructured/partition/api.py:24-138](), [unstructured/partition/api.py:232-341]()

---

## Single-Document Processing

### partition_via_api Function

The `partition_via_api()` function provides a drop-in replacement for local `partition()` calls, routing the request to a remote API instance:

```python
def partition_via_api(
    filename: Optional[str] = None,
    content_type: Optional[str] = None,
    file: Optional[IO[bytes]] = None,
    file_filename: Optional[str] = None,
    api_url: str = "https://api.unstructured.io/general/v0/general",
    api_key: str = "",
    metadata_filename: Optional[str] = None,
    # ... retry params ...
    **request_kwargs: Any,
) -> list[Element]
```

### Input Modes

The function accepts documents in two mutually exclusive modes:

| Mode | Parameters | Use Case |
|------|-----------|----------|
| **File Path** | `filename: str` | Document on local filesystem |
| **File Object** | `file: IO[bytes]`<br/>`metadata_filename: str` | Pre-opened file or in-memory bytes |

The `exactly_one()` validation ensures only one input mode is provided [unstructured/partition/api.py:79]().

### Response Handling

The API returns JSON that is deserialized into `Element` objects:

```python
if response.status_code == 200:
    return elements_from_json(text=response.raw_response.text)
else:
    raise ValueError(f"Receive unexpected status code {response.status_code} from the API.")
```

The `elements_from_json()` function (from `unstructured.staging.base`) reconstructs the full element hierarchy with metadata [unstructured/partition/api.py:132-137]().

**Sources:** [unstructured/partition/api.py:24-138](), [test_unstructured/partition/test_api.py:37-80]()

---

## Batch Processing

### partition_multiple_via_api Function

The `partition_multiple_via_api()` function processes multiple documents in a single HTTP request:

```python
def partition_multiple_via_api(
    filenames: Optional[list[str]] = None,
    content_types: Optional[list[str]] = None,
    files: Optional[Sequence[IO[bytes]]] = None,
    file_filenames: Optional[list[str]] = None,
    api_url: str = "https://api.unstructured.io/general/v0/general",
    api_key: str = "",
    metadata_filenames: Optional[list[str]] = None,
    **request_kwargs: Any,
) -> list[list[Element]]
```

### Batch Request Construction

The batch function uses `requests.post()` directly (rather than the SDK) to support multipart file uploads. The API returns a list of lists, where each inner list contains elements for one document [unstructured/partition/api.py:327-337]().

### Response Structure Normalization

The API has special handling for single-file batch requests to ensure consistent return types:

```python
# NOTE(robinson) - this check is because if only one filename is passed, the return
# type from the API is a list of objects instead of a list of lists
if not isinstance(response_list[0], list):
    response_list = [response_list]
```

**Sources:** [unstructured/partition/api.py:232-341](), [test_unstructured/partition/test_api.py:324-362]()

---

## Safe HTTP and SSRF Protection

When partitioning content from a URL (e.g., in `partition_html` or `partition_md`), the library uses `safe_get()` to prevent Server-Side Request Forgery (SSRF) attacks.

### Validation Pipeline

```mermaid
graph TD
    subgraph "unstructured/safe_http.py"
        SAFE_GET["safe_get(url)"]
        VAL_URL["_validate_url()"]
        CHECK_SCHEME["Check Scheme<br/>(http/https only)"]
        CHECK_HOST["Check Hostname<br/>(Blocked list/localhost)"]
        DNS_RESOLVE["Fast-fail DNS Check<br/>(socket.getaddrinfo)"]
        CHECK_IP["_is_ip_blocked()<br/>(Private/Internal ranges)"]
        
        subgraph "Connect-Time Protection"
            ADAPTER["_SafeHTTPAdapter"]
            CONN["_SafeHTTPConnection"]
            ATOMIC_CONN["_safe_create_connection()"]
        end
    end

    SAFE_GET --> VAL_URL
    VAL_URL --> CHECK_SCHEME
    CHECK_SCHEME --> CHECK_HOST
    CHECK_HOST --> DNS_RESOLVE
    DNS_RESOLVE --> CHECK_IP
    CHECK_IP --> ADAPTER
    ADAPTER --> CONN
    CONN --> ATOMIC_CONN
    ATOMIC_CONN -->|"Validated IP"| REMOTE_SERVER["Remote Server"]
```

**SSRF Protection Flow**

The system employs multiple layers of defense:
1.  **URL Parsing**: Rejects non-HTTP schemes and out-of-range ports [unstructured/safe_http.py:144-152]().
2.  **Hostname Denylist**: Blocks specific hostnames like `localhost`, `metadata.google.internal`, and `metadata.azure.com` [unstructured/safe_http.py:41-51]().
3.  **IP Range Validation**: `_is_ip_blocked()` checks for private, loopback, link-local, and CGNAT ranges (e.g., `10.0.0.0/8`, `192.168.0.0/16`) [unstructured/safe_http.py:80-111]().
4.  **Atomic Connection**: `_safe_create_connection()` resolves the hostname and validates the IP immediately before connecting to prevent DNS-rebinding attacks [unstructured/safe_http.py:190-201]().

**Sources:** [unstructured/safe_http.py:1-201](), [unstructured/partition/html/partition.py:161-170](), [unstructured/partition/md.py:97-108]()

---

## Retry Configuration

### Retry Configuration Cascade

The `get_retries_config()` function implements a configuration cascade, prioritizing explicit user parameters over SDK defaults or module constants.

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `retries_initial_interval` | 3000 ms | Initial delay before first retry |
| `retries_max_interval` | 720000 ms | Maximum delay between retries |
| `retries_exponent` | 1.5 | Exponential backoff multiplier |
| `retries_max_elapsed_time` | 1800000 ms | Total time budget (30 min) |

If all parameters are `None`, the function returns `None`, allowing the SDK to use its internal defaults [unstructured/partition/api.py:148-152]().

**Sources:** [unstructured/partition/api.py:16-21](), [unstructured/partition/api.py:140-229](), [test_unstructured/partition/test_api.py:227-322]()

---

## Parameter Deprecation Handling

The API client manages the transition from `file_filename` to `metadata_filename` with validation logic that prevents providing both and warns when the legacy parameter is used [unstructured/partition/api.py:81-92]().

```python
if metadata_filename and file_filename:
    raise ValueError(
        "Only one of metadata_filename and file_filename is specified. "
        "metadata_filename is preferred. file_filename is marked for deprecation.",
    )
```

**Sources:** [unstructured/partition/api.py:81-92](), [test_unstructured/partition/test_api.py:82-103]()

---


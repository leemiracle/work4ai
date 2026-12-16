<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · extra page Network Recording and Shadow DOM · fetched 2026-11-19 -->

# Network Recording and Shadow DOM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/_browsers/_network.py](scrapling/engines/_browsers/_network.py)
- [tests/ai/test_browser_network.py](tests/ai/test_browser_network.py)
- [tests/fetchers/test_network_browser.py](tests/fetchers/test_network_browser.py)
- [tests/fetchers/test_network_cleanup.py](tests/fetchers/test_network_cleanup.py)
- [tests/fetchers/test_network_config.py](tests/fetchers/test_network_config.py)
- [tests/fetchers/test_network_history.py](tests/fetchers/test_network_history.py)
- [tests/fetchers/test_response_handling.py](tests/fetchers/test_response_handling.py)
- [tests/fetchers/test_shadow_browser.py](tests/fetchers/test_shadow_browser.py)
- [tests/fetchers/test_shadow_hidden_slots.py](tests/fetchers/test_shadow_hidden_slots.py)
- [tests/fetchers/test_shadow_order.py](tests/fetchers/test_shadow_order.py)
- [tests/fetchers/test_shadow_roundtrip.py](tests/fetchers/test_shadow_roundtrip.py)
- [tests/fetchers/test_shadow_snapshot.py](tests/fetchers/test_shadow_snapshot.py)
- [tests/fetchers/test_utils.py](tests/fetchers/test_utils.py)

</details>



## Purpose and Scope

This page documents advanced browser instrumentation features in Scrapling: **Network Recording** via `record_requests` and the `NetworkRecorder` class (`session.network`), and **Shadow DOM snapshotting and piercing** via `pierce_shadow`. These features allow automated sessions to capture background XHR/fetch traffic, inspect stored responses, and traverse shadow DOM boundaries during parsing.

Sources: `scrapling/engines/_browsers/_network.py:13-132`, `tests/fetchers/test_network_browser.py:1-41`

---

## Network Recording Subsystem (`record_requests` & `NetworkRecorder`)

Scrapling browser sessions (`StealthySession`, `AsyncStealthySession`) can record all network traffic occurring within a browser context by setting `record_requests=True`. The underlying component managing this history is `NetworkRecorder` [scrapling/engines/_browsers._network.py:13-16] exposed on sessions via `session.network`.

### Configuration and Activation

Network recording is configured via configuration models passed during session initialization [tests/fetchers/test_network_config.py:8-32]:
* `record_requests`: Boolean flag enabling event listeners (`requestfinished`) on the browser context [scrapling/engines/_browsers/_network.py:29-44].
* `max_recorded_requests`: Integer bounding the maximum number of retained network responses (default: `1000`) [tests/fetchers/test_network_config.py:9-13].

### Architecture & Data Flow

When a page completes loading resources or executing scripts, the browser context emits events captured by `NetworkRecorder._attach()` [scrapling/engines/_browsers._network.py:29-44].

Title: Network Recording Architecture and Flow
```mermaid
graph TD
    subgraph NaturalSpace["Natural Language Space"]
        BrowserEvent["Background Network Activity"]
    end
    subgraph CodeSpace["Code Entity Space"]
        BrowserContext["BrowserContext"] -->|"requestfinished"| NetworkRecorder["scrapling.engines._browsers._network.NetworkRecorder._attach()"]
        NetworkRecorder -->|"ResponseFactory.from_playwright_response()"| ResponseObj["scrapling.engines.toolbelt.custom.Response"]
        ResponseObj -->|"Store with network_id"| OrderedDict["NetworkRecorder._records"]
        OrderedDict -->|"Enforce bounds"| BoundedHistory["MAX_BODY_BYTES / MAX_TOTAL_BODY_BYTES"]
    end
    BrowserEvent --> BrowserContext
```
Sources: `scrapling/engines/_browsers/_network.py:29-81`, `tests/fetchers/test_network_history.py:64-92`

### Querying and Managing History (`session.network`)

`NetworkRecorder` maintains an `OrderedDict` of recorded `Response` objects mapped to incrementing integer IDs (`network_id`) [scrapling/engines/_browsers._network.py:16-28]. 

Key methods provided by `NetworkRecorder`:
* `get(request_id: int)`: Returns a specific saved `Response` object or `None` if not found [scrapling/engines/_browsers._network.py:82-84].
* `search(url_pattern=None, method=None, resource_type=None, status=None, after_id=0, limit=100, include_static=True)`: Filters recorded responses using regular expression matching on URLs and metadata filters [scrapling/engines/_browsers._network.py:86-117].
* `clear()`: Wipes recorded history and increments the internal generation counter [scrapling/engines/_browsers._network.py:119-125].

Sources: `scrapling/engines/_browsers._network.py:82-125`, `tests/fetchers/test_network_history.py:96-128`

---

## Shadow DOM Snapshotting and Piercing (`pierce_shadow`)

Web components often encapsulate structure inside Shadow DOM roots, which standard CSS selectors cannot traverse by default. Scrapling provides the `pierce_shadow=True` configuration option to flatten and snapshot shadow trees into standard HTML document streams.

### Piercing Mechanics

When `pierce_shadow=True` is enabled on browser sessions, shadow roots (both open and closed elements where accessible) are rendered and structured into the DOM tree parsed by Scrapling's selector engine [tests/fetchers/test_shadow_browser.py:53-75], utilizing snapshot scripts such as `SHADOW_SNAPSHOT_JS` [tests/fetchers/test_shadow_snapshot.py:6].

Title: Shadow DOM Piercing Flow
```mermaid
graph TD
    subgraph NaturalSpace["Natural Language Space"]
        WebComponentsPage["Encapsulated Web Component Page"]
    end
    subgraph CodeSpace["Code Entity Space"]
        StealthySession["scrapling.fetchers.StealthySession"] -->|"pierce_shadow=True"| ResponseFactoryAsync["ResponseFactory.from_async_playwright_response()"]
        ResponseFactoryAsync -->|"executes"| ShadowJS["scrapling.engines.toolbelt.convertor.SHADOW_SNAPSHOT_JS"]
        ShadowJS -->|"flattens roots"| FlattenedHTML["Response.body"]
        FlattenedHTML -->|"Parsed by Selector"| Traversal["Selector.css / XPath Traversal"]
    end
    WebComponentsPage --> StealthySession
```
Sources: `tests/fetchers/test_shadow_browser.py:22-41`, `tests/fetchers/test_shadow_hidden_slots.py:31-68`, `tests/fetchers/test_shadow_snapshot.py:6`

### Handling Slots and Hidden Attributes

Shadow DOM slots (`<slot>`) and fallback nodes are accurately preserved during transformation. Elements assigned to slots retain attributes, text content, and hierarchy while filtering hidden slots according to specifications [tests/fetchers/test_shadow_hidden_slots.py:18-67].

Sources: `tests/fetchers/test_shadow_hidden_slots.py:10-67`, `tests/fetchers/test_shadow_browser.py:22-41`

---

## Configuration Validation and Limits

Both subsystems enforce validation rules through `PlaywrightConfig` and `StealthConfig` models [tests/fetchers/test_network_config.py:4-13].

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `record_requests` | `bool` | `False` | Enables background network request recording [tests/fetchers/test_network_config.py:10-11] |
| `max_recorded_requests` | `int` | `1000` | Maximum cap on stored network responses [tests/fetchers/test_network_config.py:11-12] |
| `pierce_shadow` | `bool` | `False` | Flattens shadow DOM trees into parser responses [tests/fetchers/test_shadow_browser.py:53-75] |

Sources: `tests/fetchers/test_network_config.py:4-13`, `tests/fetchers/test_shadow_browser.py:53-75`

---


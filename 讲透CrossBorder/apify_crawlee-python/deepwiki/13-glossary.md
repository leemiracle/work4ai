<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 13 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [src/crawlee/__init__.py](src/crawlee/__init__.py)
- [src/crawlee/_types.py](src/crawlee/_types.py)
- [src/crawlee/browsers/_browser_pool.py](src/crawlee/browsers/_browser_pool.py)
- [src/crawlee/browsers/_playwright_browser_controller.py](src/crawlee/browsers/_playwright_browser_controller.py)
- [src/crawlee/browsers/_playwright_browser_plugin.py](src/crawlee/browsers/_playwright_browser_plugin.py)
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py](src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py)
- [src/crawlee/crawlers/_basic/_basic_crawler.py](src/crawlee/crawlers/_basic/_basic_crawler.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py](src/crawlee/crawlers/_playwright/_playwright_crawler.py)
- [src/crawlee/fingerprint_suite/_consts.py](src/crawlee/fingerprint_suite/_consts.py)
- [src/crawlee/fingerprint_suite/_header_generator.py](src/crawlee/fingerprint_suite/_header_generator.py)
- [src/crawlee/storages/_dataset.py](src/crawlee/storages/_dataset.py)
- [src/crawlee/storages/_key_value_store.py](src/crawlee/storages/_key_value_store.py)
- [src/crawlee/storages/_request_queue.py](src/crawlee/storages/_request_queue.py)
- [tests/unit/browsers/test_browser_pool.py](tests/unit/browsers/test_browser_pool.py)
- [tests/unit/browsers/test_playwright_browser_controller.py](tests/unit/browsers/test_playwright_browser_controller.py)
- [tests/unit/browsers/test_playwright_browser_plugin.py](tests/unit/browsers/test_playwright_browser_plugin.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py](tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py)
- [tests/unit/crawlers/_basic/test_basic_crawler.py](tests/unit/crawlers/_basic/test_basic_crawler.py)
- [tests/unit/crawlers/_http/test_http_crawler.py](tests/unit/crawlers/_http/test_http_crawler.py)
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py](tests/unit/crawlers/_playwright/test_playwright_crawler.py)
- [tests/unit/fingerprint_suite/test_header_generator.py](tests/unit/fingerprint_suite/test_header_generator.py)
- [tests/unit/storage_clients/_memory/test_memory_kvs_client.py](tests/unit/storage_clients/_memory/test_memory_kvs_client.py)
- [tests/unit/storages/test_dataset.py](tests/unit/storages/test_dataset.py)
- [tests/unit/storages/test_key_value_store.py](tests/unit/storages/test_key_value_store.py)
- [tests/unit/storages/test_request_queue.py](tests/unit/storages/test_request_queue.py)
- [uv.lock](uv.lock)

</details>



This page defines key terms, jargon, abbreviations, and domain-specific concepts used within the Crawlee Python codebase. It aims to provide a clear understanding of these terms, often with references to their implementation in the code.

## Service Locator

The `service_locator` is a design pattern used in Crawlee to centralize access to core services and configurations. It allows different parts of the application to retrieve instances of services like `Configuration`, `EventManager`, and `StorageClient` without needing to explicitly pass them around. This promotes loose coupling and simplifies dependency management.

The `service_locator` module provides global access points for these services. For example, `service_locator.configuration` provides the current `Configuration` instance.

```python
# Accessing the global configuration via service_locator
from crawlee import service_locator
config = service_locator.configuration
```
Sources:
- [src/crawlee/_service_locator.py]():
- [tests/unit/conftest.py:71-73]()

## Forefront

In the context of `RequestQueue`, "forefront" refers to adding requests to the beginning of the queue, giving them higher priority for processing. When `add_requests` is called with `forefront=True`, the new requests are inserted before any existing pending requests.

This is particularly useful for prioritizing certain URLs or for re-enqueuing failed requests to be processed sooner.

```python
# Adding requests to the forefront of the RequestQueue
await rq.add_requests(
    [
        'https://example.com/priority1',
        'https://example.com/priority2',
        'https://example.com/priority3',
    ],
    forefront=True,
)
```
Sources:
- [tests/unit/storages/test_request_queue.py:202-214]()
- [src/crawlee/storages/_request_queue.py]():

## Alias Storage

Alias storage refers to the ability to open a storage (like `RequestQueue`, `Dataset`, or `KeyValueStore`) using an alias name. This allows for more human-readable and flexible naming conventions for storage instances, which can then be resolved to their actual IDs.

When a storage is opened with an alias, the system first checks if an existing storage with that alias exists. If not, a new storage is created and the alias is associated with it.

Sources:
- [tests/unit/storages/test_request_queue.py:79-83]()

## RecoverableState

The term `RecoverableState` is not explicitly defined as a class or a distinct concept in the provided code snippets. However, the behavior described in `test_crawler_is_usable_after_a_failed_run_setup` and `test_failed_run_keeps_pending_requests_for_the_retry` suggests that crawlers in Crawlee are designed to maintain a recoverable state. This means that if a crawl fails due to an error (e.g., a queue being unavailable), the crawler instance remains usable, and pending requests are preserved, allowing the user to retry the crawl after addressing the issue.

This is crucial for robustness, as it prevents data loss and allows for graceful recovery from transient errors.

```python
# Example demonstrating recoverable state after a failed run setup
async def test_crawler_is_usable_after_a_failed_run_setup(monkeypatch: pytest.MonkeyPatch) -> None:
    queue = await RequestQueue.open()
    crawler = BasicCrawler(request_manager=queue)
    handled_urls = []

    @crawler.router.default_handler
    async def handler(context: BasicCrawlingContext) -> None:
        handled_urls.append(context.request.url)

    with monkeypatch.context() as monkey:
        monkey.setattr(queue, 'add_requests', AsyncMock(side_effect=RuntimeError('Queue unavailable')))
        with pytest.raises(RuntimeError, match='Queue unavailable'):
            await crawler.run(['https://a.placeholder.com'])

    # The crawler is still usable and can be run again
    await crawler.run(['https://a.placeholder.com'])
    assert handled_urls == ['https://a.placeholder.com']
```
Sources:
- [tests/unit/crawlers/_basic/test_basic_crawler.py:108-125]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:128-147]()

## Context Pipeline

The `ContextPipeline` is a core architectural pattern in Crawlee, particularly within crawler implementations like `BasicCrawler` and `AbstractHttpCrawler`. It defines a sequence of asynchronous functions (composers) that process a `CrawlingContext` object. Each composer in the pipeline receives the context from the previous one, performs its logic, and then yields the (potentially modified) context to the next composer. This allows for modular and extensible processing of requests.

The pipeline ensures that various stages of request handling, such as pre-navigation hooks, HTTP requests, post-navigation hooks, and response parsing, are executed in a defined order.

```python
# Example of creating a ContextPipeline for an HTTP crawler
def _create_static_content_crawler_pipeline(self) -> ContextPipeline[ParsedHttpCrawlingContext[TParseResult]]:
    """Create static content crawler context pipeline with expected pipeline steps."""
    return (
        ContextPipeline()
        .compose(self._manage_shared_navigation_timeout)
        .compose(self._execute_pre_navigation_hooks)
        .compose(self._make_http_request)
        .compose(self._execute_post_navigation_hooks)
        .compose(self._handle_status_code_response)
        .compose(self._parse_http_response)
        .compose(self._handle_blocked_request_by_content)
    )
```

### Context Pipeline Flow

The following diagram illustrates the general flow of a `ContextPipeline` within a crawler.

```mermaid
graph TD
    A[Start Request Processing] --> B{ContextPipeline.compose(composer1)};
    B --> C{ContextPipeline.compose(composer2)};
    C --> D{...};
    D --> E{ContextPipeline.compose(composerN)};
    E --> F[Request Handler Execution];
    F --> G[End Request Processing];

    subgraph Composer 1
        C1_IN[Input Context] --> C1_LOGIC[Process Context];
        C1_LOGIC --> C1_OUT[Output Context];
    end

    subgraph Composer 2
        C2_IN[Input Context] --> C2_LOGIC[Process Context];
        C2_LOGIC --> C2_OUT[Output Context];
    end

    subgraph Composer N
        CN_IN[Input Context] --> CN_LOGIC[Process Context];
        CN_LOGIC --> CN_OUT[Output Context];
    end

    B -- Passes Context --> C1_IN;
    C1_OUT -- Passes Context --> C;
    C -- Passes Context --> C2_IN;
    C2_OUT -- Passes Context --> D;
    E -- Passes Context --> CN_IN;
    CN_OUT -- Passes Context --> F;
```
Sources:
- [src/crawlee/crawlers/_basic/_basic_crawler.py:76]()
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:118-129]()

## Rendering Type Predictor

The `RenderingTypePredictor` is a component used by the `AdaptivePlaywrightCrawler` to determine whether a given web page requires a full browser (client-side rendering) or can be efficiently processed using a static HTTP client (server-side rendering). This prediction helps optimize crawling performance and resource usage.

The `predict` method of the `RenderingTypePredictor` takes a `Request` object and returns a `RenderingTypePrediction`, which includes the predicted `RenderingType` (e.g., 'static', 'client only') and a confidence score. The `store_result` method allows the predictor to learn from actual rendering outcomes.

```python
# Example of a simple RenderingTypePredictor implementation
class _SimpleRenderingTypePredictor(RenderingTypePredictor):
    def __init__(
        self,
        rendering_types: Iterator[RenderingType] | None = None,
        detection_probability_recommendation: Iterator[float] | None = None,
    ) -> None:
        super().__init__()
        default_rendering_types: list[RenderingType] = ['static']
        self._rendering_types = rendering_types or cycle(default_rendering_types)
        self._detection_probability_recommendation = detection_probability_recommendation or cycle([1])
        self._predictions = dict[str, RenderingTypePrediction]()

    @override
    def predict(self, request: Request) -> RenderingTypePrediction:
        if request.url not in self._predictions:
            self._predictions[request.url] = RenderingTypePrediction(
                next(self._rendering_types), next(self._detection_probability_recommendation)
            )
        return self._predictions[request.url]

    @override
    def store_result(self, request: Request, rendering_type: RenderingType) -> None:
        pass
```

### Adaptive Playwright Crawler with Rendering Type Predictor

The following diagram illustrates how the `AdaptivePlaywrightCrawler` uses the `RenderingTypePredictor` to decide the crawling strategy.

```mermaid
graph TD
    A[Request Enqueued] --> B{AdaptivePlaywrightCrawler};
    B --> C{RenderingTypePredictor.predict(Request)};
    C -- "Prediction: 'static'" --> D[HttpCrawler (Static)];
    C -- "Prediction: 'client only'" --> E[PlaywrightCrawler (Browser)];
    D --> F[Process Request (Static)];
    E --> G[Process Request (Browser)];
    F --> H[Store Result];
    G --> H;
    H --> I[RenderingTypePredictor.store_result(Request, ActualType)];
    I --> J[Request Handled];
```
Sources:
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:28]()
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:86-117]()

## ConcurrencySettings

`ConcurrencySettings` is a configuration class that defines parameters for controlling the parallel execution of tasks within an `AutoscaledPool`. It allows users to specify the minimum, maximum, and desired number of concurrent tasks, as well as a limit on tasks per minute. These settings are crucial for managing resource consumption and optimizing crawling speed.

```python
# ConcurrencySettings class definition
@docs_group('Configuration')
class ConcurrencySettings:
    """Concurrency settings for AutoscaledPool."""

    def __init__(
        self,
        min_concurrency: int = 1,
        max_concurrency: int = 100,
        max_tasks_per_minute: float = float('inf'),
        desired_concurrency: int = 10,
    ) -> None:
        # ... validation and assignment ...
```
Sources:
- [src/crawlee/_types.py:103-143]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:24]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:15]()

## RequestTransformAction

`RequestTransformAction` is a literal type that defines possible actions when transforming a `RequestOptions` object. It can be either `'skip'` to indicate that the request should be skipped, or `'unchanged'` to indicate that the request should proceed without further modification. This is used in functions like `transform_request_function` within `enqueue_links` to control which requests are added to the queue.

```python
# Definition of RequestTransformAction
RequestTransformAction = Literal['skip', 'unchanged']
```
Sources:
- [src/crawlee/_types.py:43]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:21]()

## HttpHeaders

`HttpHeaders` is a Pydantic `RootModel` that represents HTTP headers as a dictionary-like object. It ensures that header keys are normalized (converted to lowercase and stripped of whitespace) and provides an immutable interface. This standardization helps prevent issues with case-insensitivity in HTTP headers.

```python
# HttpHeaders class definition
@docs_group('Other')
class HttpHeaders(RootModel, Mapping[str, str]):
    """A dictionary-like object representing HTTP headers."""

    model_config = ConfigDict(validate_by_name=True, validate_by_alias=True)

    if TYPE_CHECKING:
        root: dict[str, str] = {}
    else:
        root: Annotated[
            dict[str, str],
            PlainValidator(_normalize_headers),
            Field(default_factory=dict),
        ]
    # ... methods for item access, iteration, and immutability ...
```
Sources:
- [src/crawlee/_types.py:61-100]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:16]()

## SkippedReason

`SkippedReason` is a literal type that provides specific reasons why a request might be skipped during crawling. Currently, the only defined reason is `'robots_txt'`, indicating that a request was skipped because it was disallowed by the `robots.txt` file. This helps in debugging and understanding why certain URLs are not processed.

```python
# Definition of SkippedReason
SkippedReason = Literal['robots_txt']
```
Sources:
- [src/crawlee/_types.py:48]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:21]()

## LogLevel

`LogLevel` is a literal type representing the standard logging levels: `'DEBUG'`, `'INFO'`, `'WARNING'`, `'ERROR'`, and `'CRITICAL'`. This type is used throughout Crawlee for configuring and managing logging verbosity.

```python
# Definition of LogLevel
LogLevel = Literal['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
```
Sources:
- [src/crawlee/_types.py:50]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:41]()

## JsonSerializable

`JsonSerializable` is a type alias that defines data structures that can be serialized to JSON. It includes mappings (dictionaries), sequences (lists, tuples), strings, integers, floats, booleans, and `None`. This type is used to ensure that data pushed to datasets or stored in key-value stores is compatible with JSON serialization.

```python
# Definition of JsonSerializable
if TYPE_CHECKING:
    JsonSerializable = Mapping[str, 'JsonSerializable'] | Sequence['JsonSerializable'] | str | int | float | bool | None
else:
    from pydantic import JsonValue as JsonSerializable
```
Sources:
- [src/crawlee/_types.py:30-33]()
- [CHANGELOG.md:37]()

## HttpClient

The `HttpClient` is an interface (`Protocol`) that defines the contract for HTTP client implementations within Crawlee. It specifies methods like `send_request` for making HTTP requests. Crawlee provides several concrete implementations, such as `ImpitHttpClient`, `HttpxHttpClient`, and `CurlImpersonateHttpClient`, each offering different capabilities and performance characteristics.

This abstraction allows crawlers to be decoupled from specific HTTP client libraries, making it easy to swap them out or add new ones.

```python
# HttpClient interface (simplified)
class HttpClient(Protocol):
    async def send_request(self, request: Request, session: Session | None = None) -> HttpResponse:
        ...
```
Sources:
- [src/crawlee/crawlers/_basic/_basic_crawler.py:98]()
- [src/crawlee/http_clients/_base.py]():
- [tests/unit/conftest.py:33]()

## RequestQueue

`RequestQueue` is a storage abstraction responsible for managing requests to be processed by a crawler. It stores `Request` objects, tracks their state (pending, handled), and ensures that each unique request is processed only once. It supports adding single requests or batches, and can prioritize requests by adding them to the `forefront`.

`RequestQueue` instances can be opened by name, ID, or alias, and their metadata (like `pending_request_count`, `handled_request_count`) can be retrieved.

```python
# Opening a RequestQueue
queue = await RequestQueue.open()
await queue.add_requests(['https://a.placeholder.com', 'https://b.placeholder.com'])
```
Sources:
- [src/crawlee/storages/_request_queue.py]():
- [tests/unit/crawlers/_basic/test_basic_crawler.py:57-58]()
- [tests/unit/storages/test_request_queue.py:28]()

## Dataset

`Dataset` is a storage abstraction for storing structured data extracted by crawlers. It acts as a collection of records, typically JSON objects, that can be pushed by handlers and later retrieved. Datasets are designed for storing the final output of a crawl.

```python
# Pushing data to a Dataset
await context.push_data({'url': context.request.url, 'title': await context.page.title()})
```
Sources:
- [src/crawlee/storages/_dataset.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:102]()

## KeyValueStore

`KeyValueStore` is a storage abstraction for storing arbitrary key-value pairs. It's suitable for storing configuration, state, or small files that don't fit the structured nature of a `Dataset`. It supports storing and retrieving values by a string key.

```python
# Opening a KeyValueStore
kvs = await KeyValueStore.open()
```
Sources:
- [src/crawlee/storages/_key_value_store.py]():
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:80]()
- [tests/unit/conftest.py:80]()

## BrowserPool

`BrowserPool` is a resource manager for browser instances (e.g., Playwright browsers). It manages the lifecycle of browsers, including launching, closing, and providing pages for crawling. It helps optimize resource usage by reusing browser instances and handling their retirement.

```python
# Initializing PlaywrightCrawler with a BrowserPool
crawler = PlaywrightCrawler(browser_pool=my_browser_pool)
```
Sources:
- [src/crawlee/browsers/_browser_pool.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:72]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:24]()

## PlaywrightBrowserController

`PlaywrightBrowserController` is a component within the `BrowserPool` responsible for managing a single Playwright browser instance. It handles tasks like launching the browser, creating new pages (contexts), and ensuring the browser operates within defined limits (e.g., page limits).

Sources:
- [src/crawlee/browsers/_playwright_browser_controller.py]():

## PlaywrightBrowserPlugin

`PlaywrightBrowserPlugin` is a plugin for the `BrowserPool` that specifically integrates with Playwright. It provides the logic for launching Playwright browsers and interacting with their API.

Sources:
- [src/crawlee/browsers/_playwright_browser_plugin.py]():
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:24]()

## FingerprintGenerator

`FingerprintGenerator` is an interface for generating browser fingerprints. These fingerprints are used to make browser requests appear more natural and avoid detection by anti-bot systems. Implementations like `DefaultFingerprintGenerator` leverage libraries like `browserforge` to create realistic browser profiles.

```python
# Using a DefaultFingerprintGenerator
fingerprint_generator: FingerprintGenerator | Literal['default'] | None = 'default'
```
Sources:
- [src/crawlee/fingerprint_suite/_header_generator.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:122]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:31-32]()

## HeaderGeneratorOptions

`HeaderGeneratorOptions` is a dictionary-like type that specifies options for generating HTTP headers, often in conjunction with a `FingerprintGenerator`. These options can influence aspects like the browser type, operating system, and other characteristics that are part of a browser's fingerprint.

Sources:
- [src/crawlee/fingerprint_suite/_header_generator.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:25]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:33]()

## BROWSER_TYPE_HEADER_KEYWORD

`BROWSER_TYPE_HEADER_KEYWORD` is a constant used internally within the fingerprinting system to identify the browser type when generating headers. It helps in mapping internal browser representations to external header values.

Sources:
- [src/crawlee/fingerprint_suite/_consts.py]():
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:37]()

## AutoscaledPool

`AutoscaledPool` is a component responsible for dynamically adjusting the concurrency of tasks based on system resources and predefined settings. It monitors the system status (CPU, memory, event loop lag) and scales the number of concurrently running tasks up or down to optimize performance and prevent resource exhaustion.

Sources:
- [src/crawlee/_autoscaling.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:28]()

## Snapshotter

`Snapshotter` is a utility used by the `AutoscaledPool` to periodically capture snapshots of the system's status. These snapshots include metrics like CPU usage, memory consumption, and event loop delay, which are then used by the `AutoscaledPool` to make scaling decisions.

Sources:
- [src/crawlee/_autoscaling.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:28]()

## SystemStatus

`SystemStatus` represents the current state of the system's resources, as reported by the `Snapshotter`. It encapsulates metrics such as CPU and memory usage, and event loop lag, which are critical for the `AutoscaledPool` to determine if the system is overloaded or underutilized.

Sources:
- [src/crawlee/_autoscaling.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:28]()

## EventManager

`EventManager` is an interface for managing events within Crawlee. It allows components to emit events and other components to subscribe to and react to these events. This provides a flexible way for different parts of the system to communicate and for users to hook into various stages of the crawling process. `LocalEventManager` is a concrete implementation for in-process event handling.

Sources:
- [src/crawlee/events/_types.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:124]()

## RecurringTask

`RecurringTask` is a utility for scheduling and executing asynchronous tasks at regular intervals. It's used for periodic operations like taking system snapshots for autoscaling or performing maintenance tasks.

Sources:
- [src/crawlee/_utils/recurring_task.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:50]()

## ThrottlingRequestManager

`ThrottlingRequestManager` is a specialized `RequestManager` that incorporates throttling logic. It manages the rate at which requests are processed, often to avoid overwhelming target servers or to comply with rate limits. It can defer requests that receive rate-limiting responses (e.g., HTTP 429) and apply per-domain backoff strategies.

```python
# ThrottlingRequestManager in BasicCrawler
from crawlee.request_loaders import ThrottlingRequestManager
# ...
crawler = BasicCrawler(request_manager=ThrottlingRequestManager(...))
```
Sources:
- [src/crawlee/request_loaders/_throttling_request_manager.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:71]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:40]()
- [CHANGELOG.md:41]()

## RequestManagerTandem

`RequestManagerTandem` is a request manager that combines multiple request sources, such as a `RequestList` and a `RequestQueue`, allowing a crawler to draw requests from both. This is useful for scenarios where initial requests come from a static list, and subsequent requests are discovered and added to a queue.

Sources:
- [src/crawlee/request_loaders/_request_manager_tandem.py]():
- [tests/unit/crawlers/_basic/test_basic_crawler.py:40]()

## RequestList

`RequestList` is a simple request loader that holds a static list of requests. It's typically used for the initial set of URLs a crawler needs to process.

Sources:
- [src/crawlee/request_loaders/_request_list.py]():
- [tests/unit/crawlers/_basic/test_basic_crawler.py:40]()

## SitemapRequestLoader

`SitemapRequestLoader` is a request loader specifically designed to parse and load URLs from sitemap files (XML sitemaps). It can handle large sitemaps and automatically extract URLs for crawling.

Sources:
- [src/crawlee/request_loaders/_sitemap_request_loader.py]():

## SessionPool

`SessionPool` manages a pool of `Session` objects. Each `Session` can represent a unique browsing context, including cookies, headers, and potentially a proxy. The `SessionPool` handles session rotation, error tracking for sessions, and ensures that sessions are reused efficiently or retired when they become problematic.

```python
# Initializing BasicCrawler with a SessionPool
crawler = BasicCrawler(session_pool=my_session_pool)
```
Sources:
- [src/crawlee/sessions/_session_pool.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:132]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:41]()

## Session

A `Session` object represents a single, persistent browsing session. It typically includes cookies, headers, and potentially a proxy configuration. Sessions are used to maintain state across multiple requests to the same domain, mimicking a real user's browsing experience.

Sources:
- [src/crawlee/sessions/_session.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:99]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:41]()

## ProxyConfiguration

`ProxyConfiguration` defines the settings for using proxies in a crawler. It can include a list of proxy URLs, authentication credentials, and rules for proxy rotation. This component is essential for anonymous crawling and bypassing IP-based rate limits.

Sources:
- [src/crawlee/proxy_configuration/_proxy_configuration.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:135]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:40]()

## ProxyInfo

`ProxyInfo` is a data structure that holds detailed information about a single proxy, including its URL, scheme, hostname, port, username, and password. It's used by `ProxyConfiguration` to manage individual proxy settings.

```python
# Example of ProxyInfo
def _proxy_info(port: int) -> ProxyInfo:
    username = 'user'
    password = 'pass'
    return ProxyInfo(
        url=f'http://{username}:{password}@127.0.0.1:{port}',
        scheme='http',
        hostname='127.0.0.1',
        port=port,
        username=username,
        password=password,
    )
```
Sources:
- [src/crawlee/proxy_configuration/_proxy_info.py]():
- [src/crawlee/_types.py:25]()
- [tests/unit/conftest.py:132-144]()

## Statistics

`Statistics` is a component that collects and manages various metrics related to the crawling process. This includes counts of processed requests, failed requests, data items pushed, and other performance indicators. It provides insights into the crawler's operation and can be used for monitoring and debugging.

Sources:
- [src/crawlee/statistics/_statistics.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:73]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:42]()

## StatisticsState

`StatisticsState` is a data structure that holds the current state of the statistics collected by the `Statistics` component. It's often passed around within the crawling context to allow various parts of the crawler to update and access these metrics.

Sources:
- [src/crawlee/statistics/_statistics_state.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:107]()
- [src/crawlee/_types.py:107]()

## FinalStatistics

`FinalStatistics` represents the complete set of statistics collected after a crawl has finished. It provides a summary of the entire crawling operation, including total requests, successful requests, errors, and data output.

Sources:
- [src/crawlee/statistics/_statistics.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:102]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:42]()

## ErrorSnapshotter

`ErrorSnapshotter` is a utility for capturing and storing details about errors that occur during a crawl. It helps in debugging by providing a snapshot of the error context, including the request that failed, the error message, and the stack trace.

Sources:
- [src/crawlee/statistics/_error_snapshotter.py]():
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:43]()

## Glob

`Glob` is a utility for pattern matching, often used for filtering URLs or file paths. It supports wildcard characters (like `*` and `?`) to define flexible matching rules.

Sources:
- [src/crawlee/_utils/glob.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:27]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:24]()

## RobotsTxtFile

`RobotsTxtFile` is a utility for parsing and interpreting `robots.txt` files. It allows crawlers to respect website crawling policies by checking if a given URL is allowed or disallowed before attempting to fetch it.

Sources:
- [src/crawlee/_utils/robots.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:51]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:28]()

## ImpitHttpClient

`ImpitHttpClient` is a concrete implementation of the `HttpClient` interface, built on top of the `impit` library. It provides basic HTTP request capabilities for crawlers that don't require advanced browser automation.

Sources:
- [src/crawlee/http_clients/_impit_http_client.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:69]()
- [tests/unit/conftest.py:21]()

## HttpxHttpClient

`HttpxHttpClient` is another concrete implementation of the `HttpClient` interface, using the `httpx` library. It offers modern HTTP/2 and HTTP/3 support, and can be configured with various features like retries and timeouts.

Sources:
- [src/crawlee/http_clients/_httpx_http_client.py]():
- [tests/unit/conftest.py:21]()

## CurlImpersonateHttpClient

`CurlImpersonateHttpClient` is an `HttpClient` implementation that uses `curl-cffi` to impersonate real browsers. This is particularly useful for bypassing advanced anti-bot measures that detect automated requests.

Sources:
- [src/crawlee/http_clients/_curl_impersonate_http_client.py]():
- [tests/unit/conftest.py:21]()

## RequestState

`RequestState` is an enum or literal type that represents the current state of a `Request` object within the crawling pipeline. This can include states like `PENDING`, `PROCESSED`, `FAILED`, etc. It helps in tracking the lifecycle of requests.

Sources:
- [src/crawlee/_request.py:30]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:30]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:26]()

## BasicCrawlingContext

`BasicCrawlingContext` is the base class for all crawling contexts. It provides common functionalities and data accessible to request handlers and hooks, such as the current `Request` object, logging utilities, and methods for pushing data or enqueuing new requests.

Sources:
- [src/crawlee/_types.py:34]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:33]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:26]()

## PlaywrightCrawlingContext

`PlaywrightCrawlingContext` extends `BasicCrawlingContext` with Playwright-specific functionalities. It provides access to the Playwright `Page` object, allowing handlers to interact with the browser, execute JavaScript, and extract data from dynamically rendered content.

Sources:
- [src/crawlee/crawlers/_playwright/_playwright_crawling_context.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:111]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:28-29]()

## AdaptivePlaywrightCrawlingContext

`AdaptivePlaywrightCrawlingContext` is a specialized crawling context used by the `AdaptivePlaywrightCrawler`. It dynamically adapts its behavior based on the predicted rendering type of the page, providing either static content parsing or full browser interaction as needed.

Sources:
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawling_context.py]():
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:21-22]()

## PlaywrightPreNavCrawlingContext

`PlaywrightPreNavCrawlingContext` is a specific type of context available during pre-navigation hooks in `PlaywrightCrawler`. It provides access to the `Request` object and other relevant information before the browser navigates to the URL.

Sources:
- [src/crawlee/crawlers/_playwright/_playwright_pre_nav_crawling_context.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:109]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:60-61]()

## PlaywrightPostNavCrawlingContext

`PlaywrightPostNavCrawlingContext` is a specific type of context available during post-navigation hooks in `PlaywrightCrawler`. It provides access to the `Request` object, the Playwright `Page` object, and the `Response` object after the browser has successfully navigated to the URL.

Sources:
- [src/crawlee/crawlers/_playwright/_playwright_post_nav_crawling_context.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:110]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:60-61]()

## HttpCrawlingContext

`HttpCrawlingContext` is a context class used by HTTP-based crawlers (e.g., `HttpCrawler`, `BeautifulSoupCrawler`). It extends `BasicCrawlingContext` with HTTP-specific information, such as the `HttpResponse` object, allowing handlers to access the raw response content and headers.

Sources:
- [src/crawlee/crawlers/_abstract_http/_http_crawling_context.py]():
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:33]()

## ParsedHttpCrawlingContext

`ParsedHttpCrawlingContext` is a specialized `HttpCrawlingContext` that includes a parsed representation of the HTTP response (e.g., a BeautifulSoup object or a Parsel Selector). This context is provided to handlers in crawlers that automatically parse the response content.

Sources:
- [src/crawlee/crawlers/_abstract_http/_http_crawling_context.py]():
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:33]()

## Router

The `Router` component is responsible for dispatching incoming requests to the appropriate request handler based on predefined rules (e.g., URL patterns, labels). It allows crawlers to define different processing logic for different types of requests.

```python
# Defining a default handler for a crawler's router
@crawler.router.default_handler
async def request_handler(context: PlaywrightCrawlingContext) -> None:
    # ...
```
Sources:
- [src/crawlee/router.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:71]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:77]()

## RequestHandlerRunResult

`RequestHandlerRunResult` is a type that represents the outcome of a request handler's execution. It can indicate whether the request was successfully processed, skipped, or resulted in an error, and may include additional data or instructions for the crawler.

Sources:
- [src/crawlee/_types.py:42]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:42]()

## DeferredCleanupCallback

`DeferredCleanupCallback` is an asynchronous callback function that is scheduled to be executed after a request has been fully processed, including any error handling. This is useful for ensuring that resources are properly released or cleanup operations are performed regardless of whether the request succeeded or failed.

```python
# Definition of DeferredCleanupCallback
DeferredCleanupCallback = Callable[[], 'Awaitable[Any]']
"""An async callback to be called after request processing completes (including error handlers)."""
```
Sources:
- [src/crawlee/_types.py:40-41]()

## EnqueueStrategy

`EnqueueStrategy` is a literal type that defines different strategies for enqueuing links. It controls which extracted URLs are added to the `RequestQueue` based on their relationship to the current page's domain or hostname. Options include `'all'`, `'same-domain'`, and `'same-hostname'`.

```python
# Definition of EnqueueStrategy
EnqueueStrategy = Literal['all', 'same-domain', 'same-hostname']
"""Enqueue strategy to be used for determining which links to extract and enqueue."""
```
Sources:
- [src/crawlee/_types.py:45-46]()
- [src/crawlee/_types.py:155-166]()

## EnqueueLinksKwargs

`EnqueueLinksKwargs` is a `TypedDict` that specifies the keyword arguments for the `enqueue_links` methods available in crawling contexts. These arguments allow fine-grained control over how links are extracted and enqueued, including limits, base URLs, and the `EnqueueStrategy`.

```python
# Definition of EnqueueLinksKwargs
class EnqueueLinksKwargs(TypedDict):
    """Keyword arguments for the `enqueue_links` methods."""

    limit: NotRequired[int]
    """Maximum number of requests to be enqueued."""

    base_url: NotRequired[str]
    """Base URL to be used for relative URLs."""

    strategy: NotRequired[EnqueueStrategy]
    """Enqueue strategy that determines which URLs are enqueued based on their relation to the page the crawler
    is currently on.
    """
```
Sources:
- [src/crawlee/_types.py:145-166]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:34]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:26]()
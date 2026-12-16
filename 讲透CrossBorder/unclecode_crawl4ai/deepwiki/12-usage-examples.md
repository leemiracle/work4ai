<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 12 Usage Examples · fetched 2026-11-17 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/browser_profiler.py](crawl4ai/browser_profiler.py)
- [docs/examples/assets/basic.png](docs/examples/assets/basic.png)
- [docs/examples/assets/css_js.png](docs/examples/assets/css_js.png)
- [docs/examples/assets/css_selector.png](docs/examples/assets/css_selector.png)
- [docs/examples/assets/semantic_extraction_cosine.png](docs/examples/assets/semantic_extraction_cosine.png)
- [docs/examples/assets/semantic_extraction_llm.png](docs/examples/assets/semantic_extraction_llm.png)
- [docs/examples/crypto_analysis_example.py](docs/examples/crypto_analysis_example.py)
- [docs/examples/docker/demo_docker_api.py](docs/examples/docker/demo_docker_api.py)
- [docs/examples/hello_world.py](docs/examples/hello_world.py)
- [docs/examples/rest_call.py](docs/examples/rest_call.py)
- [docs/examples/session_id_example.py](docs/examples/session_id_example.py)
- [tests/browser/test_profiles.py](tests/browser/test_profiles.py)
- [tests/profiler/test_keyboard_handle.py](tests/profiler/test_keyboard_handle.py)

</details>



This page provides practical code examples demonstrating common Crawl4AI usage patterns. Each example includes working code snippets you can adapt for your own projects.

**What You'll Learn:**
- Basic single-page and multi-page crawling patterns.
- LLM-powered structured data extraction with different providers.
- Batch processing with concurrency control and rate limiting.
- Docker API integration for distributed crawling.
- Advanced patterns including deep crawling, session management, and hooks.

For architectural details about the crawler system, see [Core Architecture](#2). For configuration reference, see [Configuration System](#2.3).

---

## Basic Crawling Examples

### Minimal Crawl
The simplest way to crawl a single URL and extract markdown content using `AsyncWebCrawler`.

```python
import asyncio
from crawl4ai import AsyncWebCrawler

async def main():
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.helloworld.org",
            bypass_cache=True
        )
        print(result.markdown.raw_markdown[:500])  # First 500 characters

asyncio.run(main())
```
**Sources:** [docs/examples/hello_world.py:12-26](), [crawl4ai/async_crawler.py:228-232]()

### Crawl with Browser Configuration
Control browser behavior with `BrowserConfig`, such as headless mode or specific viewport sizes.

```python
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig

async def configured_crawl():
    browser_config = BrowserConfig(headless=False, verbose=True)
    crawler_config = CrawlerRunConfig(bypass_cache=True)

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(
            url="https://www.helloworld.org", 
            config=crawler_config
        )
        print(result.markdown.raw_markdown[:500])
```
**Sources:** [docs/examples/hello_world.py:13-26](), [crawl4ai/async_configs.py:12-40]()

### Content Cleaning and Filtering
Exclude specific tags and use the `PruningContentFilter` to get "fit" markdown (relevant content only).

```python
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, DefaultMarkdownGenerator, PruningContentFilter

async def clean_content():
    crawler_config = CrawlerRunConfig(
        markdown_generator=DefaultMarkdownGenerator(
            content_filter=PruningContentFilter()
        ),
    )
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.helloworld.org",
            config=crawler_config,
        )
        print(f"Fit Markdown Length: {len(result.markdown.fit_markdown)}")
```
**Sources:** [docs/examples/hello_world.py:18-25](), [crawl4ai/markdown_generation_strategy.py:136-155]()

For more basic examples including screenshots and CSS selectors, see [Basic Crawling Examples](#12.1).

---

## LLM Extraction Examples

### LLM-Powered Extraction Strategy
Extract structured data using an LLM by providing a provider and instructions.

```python
import os
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.extraction_strategy import LLMExtractionStrategy

async def extract_financial_news():
    config = CrawlerRunConfig(
        extraction_strategy=LLMExtractionStrategy(
            provider="groq/llama3-8b-8192",
            api_token=os.environ.get("GROQ_API_KEY"),
            instruction="I am interested in only financial news, and translate them in French."
        )
    )
    
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.nbcnews.com/business",
            config=config
        )
        print(result.extracted_content)
```
**Sources:** [docs/examples/rest_call.py:44-54](), [crawl4ai/extraction_strategy.py:465-490]()

### Financial Market Analysis Example
Advanced usage involving complex data cleaning and metric calculation from extracted tables.

```python
# Conceptualized from crypto_analysis_example.py
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, LXMLWebScrapingStrategy

async def analyze_crypto():
    config = CrawlerRunConfig(
        scraping_strategy=LXMLWebScrapingStrategy()
    )
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url="https://coinmarketcap.com/", config=config)
        # Process result.extracted_content using Pandas
```
**Sources:** [docs/examples/crypto_analysis_example.py:24-32](), [docs/examples/crypto_analysis_example.py:50-90]()

For detailed LLM extraction patterns across different providers, see [LLM Extraction Examples](#12.2).

---

## Multi-URL Patterns

### Batch Crawling with arun_many
Crawl multiple URLs concurrently. The system manages browser instances and concurrency via dispatchers.

```python
async def batch_crawl():
    urls = ["https://example.com", "https://httpbin.org/html"]
    
    async with AsyncWebCrawler() as crawler:
        results = await crawler.arun_many(urls=urls)
        for result in results:
            print(f"URL: {result.url}, Success: {result.success}")
```
**Sources:** [crawl4ai/async_crawler.py:521-540](), [docs/examples/docker/demo_docker_api.py:24-25]()

**System to Code Entity Mapping: Multi-URL Dispatch**

Title: Multi-URL Execution Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserRequest["'Crawl multiple URLs'"]
        ResourceMgmt["'Optimize memory usage'"]
    end

    subgraph "Code_Entity_Space"
        Crawler["AsyncWebCrawler"]
        Many["arun_many()"]
        Dispatcher["BaseDispatcher"]
        MemoryDispatcher["MemoryAdaptiveDispatcher"]
        Semaphore["SemaphoreDispatcher"]
    end

    UserRequest --> Many
    Many --> Dispatcher
    Dispatcher --> MemoryDispatcher
    Dispatcher --> Semaphore
    ResourceMgmt --> MemoryDispatcher
```
**Sources:** [crawl4ai/async_crawler.py:521-540](), [crawl4ai/async_dispatcher.py:22-45]()

For more on streaming and rate limiting, see [Multi-URL Patterns](#12.3).

---

## Docker API Usage

Crawl4AI can be deployed as a service and interacted with via REST API.

### REST API POST Request
Example of using the standard `requests` library to interact with a Crawl4AI Docker instance.

```python
import requests, base64

data = {
    "urls": ["https://www.nbcnews.com/business"],
    "screenshot": True,
}

response = requests.post("http://localhost:11235/crawl", json=data)
result = response.json()["results"][0]
```
**Sources:** [docs/examples/rest_call.py:1-9](), [docs/examples/docker/demo_docker_api.py:21-22]()

For details on job queues and webhooks, see [Docker API Usage](#12.4).

---

## Advanced Patterns

### Session Management
Reuse the same browser page and context for multiple steps using `session_id`.

```python
async def session_workflow():
    async with AsyncWebCrawler() as crawler:
        config = CrawlerRunConfig(session_id="my_session")
        
        # Step 1: Initial Load
        await crawler.arun(url="https://example.com", config=config)
        
        # Step 2: Execute JS in same session
        js_config = config.clone(js_code=["window.scrollTo(0, document.body.scrollHeight)"])
        result = await crawler.arun(url="https://example.com", config=js_config)
```
**Sources:** [docs/examples/session_id_example.py:13-32](), [crawl4ai/async_crawler.py:355-365]()

### Browser Profile Management
Use `BrowserProfiler` to create, list, and delete persistent browser profiles for authenticated crawling.

```python
from crawl4ai import BrowserProfiler

async def manage_profiles():
    profiler = BrowserProfiler()
    profiles = profiler.list_profiles()
    # profiler.create_profile(name="social_media_login")
```
**Sources:** [crawl4ai/browser_profiler.py:134-168](), [tests/browser/test_profiles.py:26-48]()

**System to Code Entity Mapping: Profile & Browser Lifecycle**

Title: Identity-Based Crawling Entities
```mermaid
graph LR
    subgraph "Identity_Management"
        P1["BrowserProfiler"]
        P2["ShrinkLevel"]
    end

    subgraph "Browser_Execution"
        B1["BrowserConfig"]
        B2["ManagedBrowser"]
        B3["BrowserManager"]
    end

    P1 -->|Provides Path| B1
    B1 --> B3
    B3 --> B2
```
**Sources:** [crawl4ai/browser_profiler.py:134-168](), [crawl4ai/browser_manager.py:18-35](), [crawl4ai/async_configs.py:12-40]()

For more complex workflows, see [Advanced Patterns](#12.5).

---


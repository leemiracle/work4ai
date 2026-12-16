<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_AR.md](docs/README_AR.md)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_DE.md](docs/README_DE.md)
- [docs/README_ES.md](docs/README_ES.md)
- [docs/README_FR.md](docs/README_FR.md)
- [docs/README_JP.md](docs/README_JP.md)
- [docs/README_KR.md](docs/README_KR.md)
- [docs/README_PT_BR.md](docs/README_PT_BR.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/index.md](docs/index.md)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/parser.py](scrapling/parser.py)
- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_cache_concurrent_writes.py](tests/spiders/test_cache_concurrent_writes.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



This glossary defines key Scrapling terms and maps user-facing concepts to code entities. It focuses on the parsing and crawling workflow and on names visible in the provided source excerpts. [README.md:65-76]()

Sources: [README.md:65-76]()

## Core Concepts

### Adaptive Parsing

Adaptive parsing refers to tracking elements across changes to a page’s structure. `Selector` is the parser’s HTML wrapper; its constructor accepts an `adaptive` option and a storage backend, defaulting to `SQLiteStorageSystem`. The parser imports `SequenceMatcher`, but the provided source excerpt does not show where or how that algorithm is applied, so its precise role is not defined here. [scrapling/parser.py:4-5](), [scrapling/parser.py:37-45](), [scrapling/parser.py:77-105]()

Sources: [scrapling/parser.py:4-5](), [scrapling/parser.py:37-45](), [scrapling/parser.py:77-105]()

### Fetcher

A fetcher retrieves a page for parsing. The README’s example uses `Fetcher.get(...)` and then calls `css(...).getall()` on the returned page. Scrapling also describes browser-based fetching for JavaScript-rendered pages and interaction, alongside HTTP requests; the provided excerpts do not expose the fetcher class definitions or their internal call chain. [README.md:78-86](), [README.md:71-76]()

Sources: [README.md:71-86]()

### Selector

`Selector` is the main HTML wrapper in `scrapling/parser.py`. It accepts HTML content or an existing element root, stores URL and encoding information, and parses string or byte content with `lxml.html.HTMLParser`. Its constructor also accepts options for comment handling, large trees, adaptive behavior, and storage. The class deliberately wraps rather than inherits from `lxml.html.HtmlElement`. [scrapling/parser.py:7-17](), [scrapling/parser.py:77-127](), [scrapling/parser.py:128-168]()

Sources: [scrapling/parser.py:7-17](), [scrapling/parser.py:77-127](), [scrapling/parser.py:128-168]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code pointer |
|---|---|---|
| **Adaptive parsing** | Element tracking intended to accommodate changes to page structure; `Selector` exposes an `adaptive` constructor option and accepts a storage backend. | [scrapling/parser.py:92-105]() |
| **CSS** | A selector syntax supported by the parser; the module imports `cssselect` parsing helpers and a CSS-to-XPath translator. | [scrapling/parser.py:7-8](), [scrapling/parser.py:44-45]() |
| **XPath** | A query syntax supported by the parser; the module imports `XPath` and defines precompiled XPath expressions for element and text-node selection. | [scrapling/parser.py:9-16](), [scrapling/parser.py:69-74]() |
| **HTML parser** | The `lxml` parser configured by `Selector` to recover from malformed input, remove blank text, optionally remove comments, and support large trees. | [scrapling/parser.py:150-164]() |
| **Storage system** | The backend supplied to `Selector` for adaptive functionality; the constructor defaults to `SQLiteStorageSystem`. | [scrapling/parser.py:37-42](), [scrapling/parser.py:92-105]() |
| **Spider** | A crawling abstraction whose documented example defines `name`, `start_urls`, and an async `parse` method that extracts fields from a `Response`. | [README.md:88-100]() |
| **MCP** | Model Context Protocol, identified by the README as an interface for using Scrapling through an MCP server and AI agent. The provided excerpts do not show its implementation. | [README.md:69-76]() |

Sources: [scrapling/parser.py:7-16](), [scrapling/parser.py:37-45](), [scrapling/parser.py:69-74](), [scrapling/parser.py:92-105](), [scrapling/parser.py:150-164](), [README.md:69-100]()

---

## System Architecture Mapping

These diagrams connect common workflow descriptions to the code entities visible in the supplied excerpts. They show the documented public-level flow, not internal fetcher or spider implementation details.

### Fetch and Parse: User Workflow to Code Entities

A user fetches a page, receives a page object, and applies a CSS selection. The README documents the call sequence; `Selector` is the parser class that wraps HTML input. [README.md:78-86](), [scrapling/parser.py:77-105]()

```mermaid
flowchart LR
    User["User code"] --> Fetcher["Fetcher.get"]
    Fetcher --> Page["Fetched page"]
    Page --> CSS["css"]
    CSS --> Results["getall"]
    HTML["HTML content"] --> Selector["scrapling.parser.Selector"]
    Selector --> DOM["lxml HTML tree"]
```

Sources: [README.md:78-86](), [scrapling/parser.py:77-105](), [scrapling/parser.py:128-168]()

### Spider Extraction: Natural Language Workflow to Code Entities

The README’s spider example maps “crawl a starting page and extract fields” to `Spider`, `start_urls`, `parse`, `Response`, and `response.css(...)`. [README.md:88-100]()

```mermaid
flowchart TD
    Crawl["Crawl starting page"] --> Spider["Spider"]
    Spider --> StartURLs["start_urls"]
    StartURLs --> Parse["parse"]
    Parse --> Response["Response"]
    Response --> CSS["response.css"]
    CSS --> Items["Extracted fields"]
    Items --> Result["result.items"]
```

Sources: [README.md:88-100]()

---

## Domain Specific Logic

### Text and Attribute Handlers

The parser imports `TextHandler`, `TextHandlers`, and `AttributesHandler` from `scrapling.core.custom_types`, and uses them as types for cached text and attribute state on `Selector`. The provided excerpts identify these classes and their role in the parser’s state, but do not include their method implementations. [scrapling/parser.py:37-38](), [scrapling/parser.py:136-140]()

Sources: [scrapling/parser.py:37-38](), [scrapling/parser.py:136-140]()

### Selector Initialization and HTML Tree

`Selector` requires either HTML `content` or a `root`; it raises a `ValueError` if neither is supplied. For content, it accepts `str` or `bytes`, strips leading/trailing whitespace from strings, removes null bytes, and constructs an `lxml` HTML tree with the configured encoding and parser options. When a `root` is supplied, it wraps that element instead. [scrapling/parser.py:92-105](), [scrapling/parser.py:128-168]()

Sources: [scrapling/parser.py:92-105](), [scrapling/parser.py:128-168]()

### Selector Query Support

The parser imports `cssselect` helpers, XPath support, and Scrapling’s CSS-to-XPath translator. It also defines reusable XPath expressions for selecting descendant elements, elements with text, and text nodes. These module-level definitions support the parser’s selection machinery; method-level query behavior is outside the provided excerpt. [scrapling/parser.py:7-16](), [scrapling/parser.py:44-45](), [scrapling/parser.py:69-74]()

Sources: [scrapling/parser.py:7-16](), [scrapling/parser.py:44-45](), [scrapling/parser.py:69-74]()

### Adaptive Storage Configuration

The `Selector` constructor exposes `adaptive`, `storage`, and `storage_args` parameters. The default storage class is `SQLiteStorageSystem`; `_storage` can also be supplied internally. The parser defines `__DEFAULT_DB_FILE__` as a path named `elements_storage.db` beside `parser.py`, but the provided excerpt does not show how that constant is used. [scrapling/parser.py:39-47](), [scrapling/parser.py:92-105]()

Sources: [scrapling/parser.py:39-47](), [scrapling/parser.py:92-105]()
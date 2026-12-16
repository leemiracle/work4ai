<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/parser.py](scrapling/parser.py)

</details>



This page introduces Scrapling’s core building blocks and how they fit together: fetching produces a `Response`, parsing exposes document content through `Selector`, and custom handler types support extracted values. Details for each topic are covered on the linked child pages. [scrapling/engines/toolbelt/custom.py:31-86](), [scrapling/parser.py:77-107](), [scrapling/core/custom_types.py:29-30]()

Sources: [scrapling/engines/toolbelt/custom.py:31-86](), [scrapling/parser.py:77-107](), [scrapling/core/custom_types.py:29-30]()

## Overview of Core Components

`Response` subclasses `Selector`, bringing response metadata and HTML parsing together in one object. `Selector` wraps parsed HTML and provides the basis for querying document content; the custom handler types provide specialized values used by the parsing layer. [scrapling/engines/toolbelt/custom.py:31-76](), [scrapling/parser.py:77-107](), [scrapling/parser.py:137-140]()

The diagrams below connect these user-facing concepts to code entities. For more on individual components, see the child pages linked in the sections that follow.

Sources: [scrapling/engines/toolbelt/custom.py:31-76](), [scrapling/parser.py:77-107](), [scrapling/parser.py:137-140]()

### System Architecture Diagram

```mermaid
graph TB
    subgraph "FetchedContent"
        Source["Fetched response content"]
    end

    subgraph "ScraplingCore"
        Response["Response"]
        Selector["Selector"]
        Handlers["TextHandler / TextHandlers / AttributesHandler"]
    end

    Source -->|"content passed to"| Response
    Response -->|"inherits from"| Selector
    Selector -->|"uses custom handler types"| Handlers
```

Sources: [scrapling/engines/toolbelt/custom.py:31-76](), [scrapling/parser.py:77-107](), [scrapling/parser.py:137-140](), [scrapling/core/custom_types.py:29-30]()

---

## Response Object

`Response` is the standardized response class described as being returned by the engines. It stores HTTP-related metadata, including status, headers, cookies, and request history, and passes response content and URL into its `Selector` superclass. This inheritance makes response data available alongside the parsing interface. [scrapling/engines/toolbelt/custom.py:31-86]()

For details, see [Response Object](#2.1).

Sources: [scrapling/engines/toolbelt/custom.py:31-86]()

---

## HTML Parsing and Selectors

`Selector` is the HTML wrapper used for parsing. It accepts HTML content or an existing root element, keeps document-related state such as URL and encoding, and initializes the parsed root using `lxml.html`. [scrapling/parser.py:77-107](), [scrapling/parser.py:128-168]()

CSS selector translation is extended to support the `::text` and `::attr()` pseudo-elements. For selector methods, DOM navigation, and adaptive parsing details, see [HTML Parsing and Selectors](#2.2). [scrapling/core/translator.py:80-127]()

Sources: [scrapling/parser.py:77-107](), [scrapling/parser.py:128-168](), [scrapling/core/translator.py:80-127]()

---

## Fetchers Overview

The `Response` class is the shared response type described for the engines, providing a common place for response metadata and parsing access. The fetcher families and their use cases are covered on the child page. [scrapling/engines/toolbelt/custom.py:31-42]()

For details, see [Fetchers Overview](#2.3).

Sources: [scrapling/engines/toolbelt/custom.py:31-42]()

---

## Sessions and State Management

Sessions and state management are covered separately from the response and parsing components on the child page.

For details, see [Sessions and State Management](#2.4).

Sources: [scrapling/engines/toolbelt/custom.py:31-42]()

---

## Custom Types and Handlers

The parser imports `AttributesHandler`, `TextHandler`, and `TextHandlers` as its custom types. `TextHandler` subclasses `str`; its methods include helpers for cleaning text, matching regular expressions, and parsing JSON. [scrapling/parser.py:37-37](), [scrapling/core/custom_types.py:29-30](), [scrapling/core/custom_types.py:104-125](), [scrapling/core/custom_types.py:148-175]()

### Code Entity Association Diagram

```mermaid
graph LR
    subgraph "SelectorState"
        Attributes["Selector.__attributes"]
        Text["Selector.__text"]
    end

    subgraph "CustomTypes"
        AttributesHandler["AttributesHandler"]
        TextHandler["TextHandler"]
        TextHandlers["TextHandlers"]
    end

    Attributes -->|"custom attribute value type"| AttributesHandler
    Text -->|"custom text value type"| TextHandler
    TextHandlers -->|"collection of"| TextHandler
```

Sources: [scrapling/parser.py:137-138](), [scrapling/core/custom_types.py:29-30]()

For details on `TextHandler`, `TextHandlers`, `AttributesHandler`, and their helpers, see [Custom Types and Handlers](#2.5).

Sources: [scrapling/core/custom_types.py:29-30](), [scrapling/core/custom_types.py:104-125](), [scrapling/core/custom_types.py:148-175](), [scrapling/parser.py:137-138]()

---


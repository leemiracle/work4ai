<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 2 Core Components · fetched 2026-11-13 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/parser.py](scrapling/parser.py)

</details>



This page documents the fundamental building blocks of Scrapling, focusing on the core components that power the library's functionality. These components form the foundation upon which all other features are built, bridging networking, parsing, and data handling.

## Overview of Core Components

Scrapling's architecture is built around two primary systems:
1. **HTML Parsing System** - Centered on the `Selector` class (`scrapling/parser.py`), it handles HTML tree construction via `lxml` and provides a rich interface for selecting and manipulating elements [scrapling/parser.py:77-107]().
2. **Fetcher System** - Responsible for retrieving content from the web using various strategies, from static HTTP requests via `Fetcher` and `AsyncFetcher` (`scrapling/fetchers/requests.py`) to dynamic and stealthy browser automation (`scrapling/fetchers/__init__.py`).

These components are unified by a common `Response` object (`scrapling/engines/toolbelt/custom.py`) that combines networking metadata with parsing capabilities [scrapling/engines/toolbelt/custom.py:31-86]().

### System Architecture Diagram
The following diagram bridges the high-level concepts to the specific code entities found in the repository.

```mermaid
graph TB
    subgraph "CoreEntities"
        Parser["Selector<br/>(scrapling/parser.py)"]
        Resp["Response<br/>(scrapling/engines/toolbelt/custom.py)"]
        CustomTypes["TextHandler_&_AttributesHandler<br/>(scrapling/core/custom_types.py)"]
    end
    
    subgraph "ExternalInteraction"
        StaticStorage["SQLiteStorageSystem<br/>(scrapling/core/storage.py)"]
        WebContent["TargetWebResource"]
    end
    
    Resp -->|"Inherits_from"| Parser
    WebContent -->|"Data_for"| Resp
    Parser -->|"Uses"| StaticStorage
    Parser -->|"Returns"| CustomTypes
```
Sources: [scrapling/parser.py:77-91](), [scrapling/engines/toolbelt/custom.py:31-42](), [scrapling/core/storage.py:74-79](), [scrapling/core/custom_types.py:29-30]()

---

## Response Object

The `Response` object is the primary result of any fetch operation [scrapling/engines/toolbelt/custom.py:31-33](). It acts as a bridge between the network layer and the parsing layer. It contains networking metadata (status codes, headers, cookies, history) and integrates with the `Selector` class, allowing you to run CSS or XPath queries directly on the returned data [scrapling/engines/toolbelt/custom.py:34-86](). It also provides helper methods like `markdown()` and `follow()` for spider workflows [scrapling/engines/toolbelt/custom.py:92-170]().

For details, see [Response Object](#2.1).

Sources: [scrapling/engines/toolbelt/custom.py:31-86]()

---

## HTML Parsing and Selectors

Scrapling uses a specialized `Selector` class that wraps `lxml.html.HtmlElement` [scrapling/parser.py:165-170](). It supports standard W3C selectors and extends them with powerful features like adaptive parsing and pseudo-elements.

### Key Features
* **Selector Engines**: Supports `css()`, `xpath()`, and `find_all()` for DOM traversal.
* **Pseudo-elements**: Supports `::text` and `::attr(name)` via a custom `HTMLTranslator` and `TranslatorMixin` which extend the standard `cssselect` functionality [scrapling/core/translator.py:80-127]().
* **Adaptive Parsing**: Can relocate elements even if the site structure changes by using the `StorageSystemMixin` and `SQLiteStorageSystem` to compare element similarity [scrapling/core/storage.py:14-16](), [scrapling/core/storage.py:74-79]().

For details, see [HTML Parsing and Selectors](#2.2).

Sources: [scrapling/parser.py:77-94](), [scrapling/core/translator.py:80-84](), [scrapling/core/storage.py:74-79]()

---

## Fetchers Overview

Fetchers are the entry points for making requests. Scrapling provides a unified interface across static HTTP fetching and stealthy browser automation.

For details, see [Fetchers Overview](#2.3).

---

## Sessions and State Management

Sessions allow for persistence across multiple requests. This includes connection and browser reuse, cookie and storage-state persistence, and tab pooling with `max_pages`.

For details, see [Sessions and State Management](#2.4).

---

## Custom Types and Handlers

To make data extraction cleaner, Scrapling returns specialized string-like objects instead of raw Python strings:

### Code Entity Association Diagram
This diagram shows how internal data types map to the user-facing extraction methods within `scrapling/parser.py` and `scrapling/core/custom_types.py`.

```mermaid
graph LR
    subgraph "SelectorAttributes"
        Attrib["Selector.__attributes"]
        Text["Selector.__text"]
    end

    subgraph "CustomTypeEntities"
        AH["AttributesHandler<br/>(scrapling/core/custom_types.py)"]
        TH["TextHandler<br/>(scrapling/core/custom_types.py)"]
        THs["TextHandlers<br/>(scrapling/core/custom_types.py)"]
    end

    Attrib -->|"Mapped_to"| AH
    Text -->|"Mapped_to"| TH
    THs -->|"Collection_of"| TH
```
Sources: [scrapling/core/custom_types.py:29-30](), [scrapling/parser.py:137-138]()

* **TextHandler**: A `str` subclass with built-in `clean()` for whitespace normalization, `re()` for regex matching, and `json()` for direct parsing of JSON strings [scrapling/core/custom_types.py:29-125]().
* **AttributesHandler**: A specialized mapping that provides enhanced access to element attributes [scrapling/core/custom_types.py:37]().

For details, see [Custom Types and Handlers](#2.5).

Sources: [scrapling/core/custom_types.py:29-30](), [scrapling/core/custom_types.py:104-125](), [scrapling/parser.py:137-138]()

---


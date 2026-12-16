<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 6 Item Processing · fetched 2026-11-17 -->

# Item Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/item-pipeline.rst](docs/topics/item-pipeline.rst)
- [docs/topics/signals.rst](docs/topics/signals.rst)
- [scrapy/item.py](scrapy/item.py)
- [scrapy/signals.py](scrapy/signals.py)
- [tests/test_item.py](tests/test_item.py)

</details>



Item processing encompasses the complete lifecycle of structured data extraction in Scrapy, from the moment a spider yields an item through validation, transformation, storage, and export. This page provides an architectural overview of how items flow through the system.

For information about request/response handling, see [Request and Response](#5). For spider development details, see [Spider Development](#8).

## Purpose and Scope

Item processing in Scrapy consists of four main stages:

1.  **Item Definition**: Defining the structure of scraped data using various item types like `scrapy.item.Item` [scrapy/item.py:72-92]().
2.  **Item Loading**: Populating items with extracted data using field processors via `ItemLoader`.
3.  **Item Pipeline Processing**: Validating, transforming, and filtering items through sequential pipeline components [docs/topics/item-pipeline.rst:7-13]().
4.  **Item Export**: Serializing and storing items to various output formats using `FeedExporter`.

This page covers the high-level architecture and data flow. For detailed information about each component, see the sub-pages: [Item Types](#6.1), [Item Loaders](#6.2), [Item Pipelines](#6.3), [Media Pipelines](#6.4), [Feed Exports](#6.5), and [Item Exporters](#6.6).

Sources: [docs/topics/item-pipeline.rst:7-13](), [scrapy/item.py:72-92]()

## System Architecture

The following diagram illustrates the path an item takes from extraction in a Spider to final export, mapping natural language concepts to code entities.

**Item Flow Diagram**
```mermaid
graph TB
    subgraph SpiderLayer ["Spider Layer"]
        Spider["Spider parse() callback"]
        ItemDef["Item Object dict, scrapy.Item, dataclass, etc."]
        ItemLoader["scrapy.loader.ItemLoader (Optional)"]
    end
    
    subgraph ScraperLayer ["Scraper Layer"]
        Scraper["Scraper scrapy.core.scraper.Scraper"]
        ItemProcessor["ItemPipelineManager ITEM_PIPELINES setting"]
    end
    
    subgraph PipelineLayer ["Pipeline Layer"]
        Pipeline1["CustomPipeline1 process_item()"]
        Pipeline2["CustomPipeline2 process_item()"]
        MediaPipeline["MediaPipeline FilesPipeline/ImagesPipeline"]
    end
    
    subgraph ExportLayer ["Export Layer"]
        FeedExporter["FeedExporter scrapy.extensions.feedexport.FeedExporter"]
        Exporter["ItemExporter scrapy.exporters.BaseItemExporter"]
        Storage["FeedStorage scrapy.extensions.feedexport.IFeedStorage"]
    end
    
    Spider -->|yields| ItemDef
    ItemLoader -->|populates| ItemDef
    ItemDef -->|scraped item| Scraper
    Scraper -->|process_item()| ItemProcessor
    ItemProcessor -->|sequential| Pipeline1
    Pipeline1 --> Pipeline2
    Pipeline2 --> MediaPipeline
    MediaPipeline -->|item or DropItem| Scraper
    Scraper -->|item_scraped signal| FeedExporter
    FeedExporter -->|exports using| Exporter
    Exporter -->|writes to| Storage
```

Sources: [docs/topics/item-pipeline.rst:7-13](), [scrapy/signals.py:25]()

## Item Types and Structure

Scrapy supports multiple item types to allow spiders to yield simple Python `dict` objects, `scrapy.Item` instances, or modern structures like `dataclasses`, `attrs`, and `Pydantic` models. The `itemadapter` library provides a unified interface for these different item types.

| Item Type | Description | Implementation |
| :--- | :--- | :--- |
| `dict` | Plain Python dictionary | Native `dict` |
| `scrapy.Item` | Feature-complete item class | `scrapy.item.Item` [scrapy/item.py:72-92]() |
| `dataclass` | Python 3.7+ dataclasses | `dataclasses.dataclass` |
| `attrs` | Third-party attrs library | `attr.s` objects |
| `pydantic` | Pydantic models | `BaseModel` |

The `Field` class is used to define metadata for fields within a `scrapy.Item` [scrapy/item.py:24-26](). `scrapy.Item` uses a metaclass `ItemMeta` to handle these field definitions and maintain field order based on definition order [scrapy/item.py:47-69](), [scrapy/item.py:99-106](). Redefining a field in a subclass keeps the position of its first definition while taking new metadata [tests/test_item.py:151-165]().

For details, see [Item Types](#6.1).

Sources: [scrapy/item.py:24-106](), [tests/test_item.py:10-165]()

## Item Loading Pipeline

`ItemLoader` provides a mechanism to populate items by applying processors to scraped data. It separates extraction logic (using `Selectors`) from data cleaning logic (using `Processors`).

**Item Loading Sequence**
```mermaid
sequenceDiagram
    participant Spider
    participant ItemLoader as "scrapy.loader.ItemLoader"
    participant InProc as "Input Processor"
    participant OutProc as "Output Processor"
    participant Item as "Item Object"
    
    Spider->>ItemLoader: add_xpath('field', '//path')
    ItemLoader->>InProc: process raw value
    InProc-->>ItemLoader: processed value list
    Note over ItemLoader: Values stored internally as lists
    Spider->>ItemLoader: load_item()
    ItemLoader->>OutProc: process value list
    OutProc-->>ItemLoader: final value
    ItemLoader->>Item: populate field
    ItemLoader-->>Spider: populated item
```

Key features include **Input Processors** for cleaning data as it is received and **Output Processors** for finalizing the field data when the item is loaded. Collected data is internally stored as lists to allow multiple values per field.

For details, see [Item Loaders](#6.2).

Sources: [scrapy/item.py:108-121]()

## Item Pipeline Processing

After an item is scraped by a spider, it is sent to the Item Pipeline, which processes it through several components that are executed sequentially [docs/topics/item-pipeline.rst:7-8](). Each pipeline component is a Python class implementing the `process_item(self, item)` method, which must return an item or raise a `DropItem` exception [docs/topics/item-pipeline.rst:29-40](). Pipelines can also implement `open_spider(self)` and `close_spider(self)` for setup and teardown tasks [docs/topics/item-pipeline.rst:46-60](). Typical uses include data cleansing, validation, duplicate checking, and storing items in a database [docs/topics/item-pipeline.rst:15-21]().

For details, see [Item Pipelines](#6.3).

Sources: [docs/topics/item-pipeline.rst:7-60]()

## Media Pipeline Architecture

Media pipelines handle binary content like files and images. They automatically manage the download lifecycle and avoid redundant downloads.

*   **FilesPipeline**: Handles generic file downloads.
*   **ImagesPipeline**: Extends functionality for image-specific features like thumbnail generation and format conversion.

For details, see [Media Pipelines](#6.4).

Sources: [docs/topics/media-pipeline.rst:1-30]()

## Feed Export and Serialization

The `FeedExporter` extension serializes items into various formats and stores them using different backends. Scrapy provides built-in support for common formats and allows for custom exporters.

**Item Exporter Hierarchy**
```mermaid
graph TD
    Base["scrapy.exporters.BaseItemExporter"]
    Json["scrapy.exporters.JsonItemExporter"]
    JsonLines["scrapy.exporters.JsonLinesItemExporter"]
    Csv["scrapy.exporters.CsvItemExporter"]
    Xml["scrapy.exporters.XmlItemExporter"]
    Pickle["scrapy.exporters.PickleItemExporter"]
    Marshal["scrapy.exporters.MarshalItemExporter"]
    Pprint["scrapy.exporters.PprintItemExporter"]
    
    Base --> Json
    Base --> JsonLines
    Base --> Csv
    Base --> Xml
    Base --> Pickle
    Base --> Marshal
    Base --> Pprint
```

| Exporter | Format | Class |
| :--- | :--- | :--- |
| JSON | Multi-item array | `JsonItemExporter` [scrapy/exporters.py:149-186]() |
| JSON Lines | JSON Lines | `JsonLinesItemExporter` [scrapy/exporters.py:136-147]() |
| CSV | Comma Separated Values | `CsvItemExporter` [scrapy/exporters.py:30-36]() |
| XML | XML elements | `XmlItemExporter` [scrapy/exporters.py:30-36]() |
| Pickle | Python pickle format | `PickleItemExporter` [scrapy/exporters.py:30-36]() |
| Marshal | Python marshal format | `MarshalItemExporter` [scrapy/exporters.py:30-36]() |
| Pretty Print | Human-readable representation | `PprintItemExporter` [scrapy/exporters.py:30-36]() |

Item exporters inherit from `BaseItemExporter` [scrapy/exporters.py:42-60]() and implement `export_item(self, item)` [scrapy/exporters.py:61-62](). They can be configured with `fields_to_export`, `encoding`, and `export_empty_fields` [scrapy/exporters.py:53-56](). Field serialization can be customized by declaring a `serializer` in the field metadata or by overriding `serialize_field()` in a custom exporter [docs/topics/exporters.rst:91-138]().

For details, see [Feed Exports](#6.5) and [Item Exporters](#6.6).

Sources: [scrapy/exporters.py:30-186](), [docs/topics/exporters.rst:91-138]()

---


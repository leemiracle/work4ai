<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · extra page Stock Concepts · fetched 2026-11-12 -->

# Stock Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/info/concept/stock_concept.py](adata/stock/info/concept/stock_concept.py)
- [adata/stock/info/concept/stock_concept_baidu.py](adata/stock/info/concept/stock_concept_baidu.py)
- [adata/stock/info/concept/stock_concept_east.py](adata/stock/info/concept/stock_concept_east.py)
- [adata/stock/info/concept/stock_concept_template.py](adata/stock/info/concept/stock_concept_template.py)
- [adata/stock/info/concept/stock_concept_ths.py](adata/stock/info/concept/stock_concept_ths.py)
- [adata/stock/info/stock_info.py](adata/stock/info/stock_info.py)
- [tests/adata_test/sentiment/sentiment_hot_test.py](tests/adata_test/sentiment/sentiment_hot_test.py)
- [tests/adata_test/stock/concept_test.py](tests/adata_test/stock/concept_test.py)

</details>



## Purpose and Scope

This document describes the Stock Concepts functionality in the `adata` package which allows users to:
1. Retrieve lists of all available stock concepts
2. Find which stocks belong to a specific concept (concept constituents)
3. Determine which concepts a particular stock belongs to

Stock concepts are thematic categories that group stocks based on shared characteristics, industry trends, technologies, or market focus. Examples include AI, semiconductor, blockchain, and renewable energy.

For industry classification information, see [Stock Information](#2.2).

## Concept Data Model

### Stock Concept Relationships

```mermaid
erDiagram
    "STOCK" ||--o{ "CONCEPT" : "belongs_to"
    "CONCEPT" ||--o{ "STOCK" : "contains"
    "STOCK" ||--o{ "PLATE" : "belongs_to"
    
    "STOCK" {
        string stock_code "Stock identifier"
        string short_name "Stock name"
    }
    
    "CONCEPT" {
        string concept_code "Concept identifier"
        string index_code "Index code (8xx for THS)"
        string name "Concept name"
        string source "Data provider"
        string reason "Why stock is in concept"
    }
    
    "PLATE" {
        string plate_code "Plate identifier (BKxxxx)"
        string plate_name "Plate name"
        string plate_type "Industry, Region, or Concept"
        string source "Data source"
    }
```

Sources: [adata/stock/info/concept/stock_concept_template.py:10-21]()

### Data Structures

The `StockConceptTemplate` class defines standardized column structures for concept data:

| Data Type | Column Names |
|-----------|--------------|
| Concept Codes | `concept_code`, `index_code`, `name`, `source` |
| Concept Constituents | `stock_code`, `short_name` |
| Stock Concepts | `stock_code`, `concept_code`, `name`, `source`, `reason` |
| Plate Information | `stock_code`, `plate_code`, `plate_name`, `plate_type`, `source` |

Sources: [adata/stock/info/concept/stock_concept_template.py:14-17]()

## Architecture

The stock concept functionality is implemented using the Template Method design pattern with source-specific implementations.

### Class Structure

```mermaid
classDiagram
    class "StockConceptTemplate" {
        +_CONCEPT_CONSTITUENT_COLUMNS
        +_CONCEPT_CODE_COLUMNS
        +_CONCEPT_INFO_COLUMNS
        +_PLATE_INFO_COLUMNS
    }
    
    class "StockConceptThs" {
        +all_concept_code_ths()
        +concept_constituent_ths(concept_code, name, index_code)
        +get_concept_ths(stock_code)
    }
    
    class "StockConceptEast" {
        +all_concept_code_east()
        +concept_constituent_east(concept_code)
        +get_concept_east(stock_code)
        +get_plate_east(stock_code, plate_type)
    }
    
    class "StockConceptBaidu" {
        +get_concept_baidu(stock_code)
    }
    
    class "StockConcept" {
    }
    
    "StockConceptTemplate" <|-- "StockConceptThs"
    "StockConceptTemplate" <|-- "StockConceptEast"
    "StockConceptTemplate" <|-- "StockConceptBaidu"
    "StockConceptThs" <|-- "StockConcept"
    "StockConceptEast" <|-- "StockConcept"
    "StockConceptBaidu" <|-- "StockConcept"
```

Sources: [adata/stock/info/concept/stock_concept_template.py:10-21](), [adata/stock/info/concept/stock_concept_ths.py:32-36](), [adata/stock/info/concept/stock_concept_east.py:21-28](), [adata/stock/info/concept/stock_concept_baidu.py:24-30](), [adata/stock/info/concept/stock_concept.py:18-21]()

### Data Flow

```mermaid
flowchart TD
    "Client" --> "API"["adata.stock.info API"]
    
    "API" --> "StockConcept"["StockConcept (Unified Interface)"]
    
    "StockConcept" --> "THS"["THS Implementation
    (Tonghuashun)"]
    
    "StockConcept" --> "East"["East Implementation
    (Eastmoney)"]
    
    "StockConcept" --> "Baidu"["Baidu Implementation
    (Baidu Finance)"]
    
    "THS" --> "THS_API"["THS API
    q.10jqka.com.cn"]
    
    "East" --> "East_API"["Eastmoney API
    datacenter.eastmoney.com"]
    
    "Baidu" --> "Baidu_API"["Baidu API
    finance.pae.baidu.com"]
    
    "THS_API" --> "THS_DF"["DataFrame"]
    "East_API" --> "East_DF"["DataFrame"]
    "Baidu_API" --> "Baidu_DF"["DataFrame"]
    
    "THS_DF" --> "Client"
    "East_DF" --> "Client"
    "Baidu_DF" --> "Client"
```

Sources: [adata/stock/info/concept/stock_concept.py:18-21](), [adata/stock/info/concept/stock_concept_ths.py:32-36](), [adata/stock/info/concept/stock_concept_east.py:21-28](), [adata/stock/info/concept/stock_concept_baidu.py:24-30]()

## Data Sources

### Tonghuashun (THS)

- More timely and complete concept data
- Provides detailed reasons for concept inclusion
- Uses two different types of codes:
  - **Concept codes**: Starting with '3' (e.g., 301539)
  - **Index codes**: Starting with '8' (e.g., 885403)
- Primary source URL: http://q.10jqka.com.cn/gn

Sources: [adata/stock/info/concept/stock_concept_ths.py:1-17](), [adata/stock/info/concept/stock_concept_ths.py:37-58]()

### East Money

- Widely used financial data provider
- Provides basic concept and plate information
- Uses 'BK' prefixed codes (e.g., BK0637)
- Primary source URL: https://data.eastmoney.com/bkzj/gn.html

Sources: [adata/stock/info/concept/stock_concept_east.py:1-13](), [adata/stock/info/concept/stock_concept_east.py:29-50]()

### Baidu Finance

- Alternative source for concept data
- Provides basic concept information without additional metrics
- Primary source URL: https://finance.pae.baidu.com

Sources: [adata/stock/info/concept/stock_concept_baidu.py:1-13](), [adata/stock/info/concept/stock_concept_baidu.py:32-63]()

## Usage Guide

### Retrieving All Concept Codes

To retrieve all available concept codes from a specific data source:

```python
import adata

# From Tonghuashun
concepts_ths = adata.stock.info.all_concept_code_ths()

# From East Money
concepts_east = adata.stock.info.all_concept_code_east()
```

The returned DataFrame contains:
- `concept_code`: Concept identifier
- `index_code`: Corresponding index code (for THS)
- `name`: Concept name
- `source`: Data provider

Sources: [adata/stock/info/concept/stock_concept_ths.py:37-58](), [adata/stock/info/concept/stock_concept_east.py:29-50]()

### Finding Stocks in a Concept (Constituents)

Retrieve all stocks that belong to a specific concept:

```python
import adata

# Using Tonghuashun with concept_code
stocks_by_code = adata.stock.info.concept_constituent_ths(concept_code="301539")

# Using Tonghuashun with concept name
stocks_by_name = adata.stock.info.concept_constituent_ths(name="生物医药")

# Using Tonghuashun with index_code
stocks_by_index = adata.stock.info.concept_constituent_ths(index_code="885403")

# Using East Money
stocks_east = adata.stock.info.concept_constituent_east(concept_code="BK0637")
```

The returned DataFrame contains:
- `stock_code`: Stock identifier
- `short_name`: Stock name

Sources: [adata/stock/info/concept/stock_concept_ths.py:105-125](), [adata/stock/info/concept/stock_concept_east.py:52-74]()

### Finding Concepts for a Stock

Retrieve all concepts that a specific stock belongs to:

```python
import adata

# From Tonghuashun
concepts_ths = adata.stock.info.get_concept_ths(stock_code="300033")

# From East Money
concepts_east = adata.stock.info.get_concept_east(stock_code="600138")

# From Baidu
concepts_baidu = adata.stock.info.get_concept_baidu(stock_code="600020")
```

The returned DataFrame contains:
- `stock_code`: Stock identifier
- `concept_code`: Concept identifier
- `name`: Concept name
- `reason`: Why the stock belongs to the concept (THS only)
- `source`: Data provider

Sources: [adata/stock/info/concept/stock_concept_ths.py:271-295](), [adata/stock/info/concept/stock_concept_east.py:76-109](), [adata/stock/info/concept/stock_concept_baidu.py:32-63]()

### Retrieving Plate Information

Plates are broader categorizations that include industry sectors, geographical regions, and concepts:

```python
import adata

# All plates
plates = adata.stock.info.get_plate_east(stock_code="600020")

# Industry plates only (plate_type=1)
industry_plates = adata.stock.info.get_plate_east(stock_code="600020", plate_type=1)

# Geographical plates only (plate_type=2)
region_plates = adata.stock.info.get_plate_east(stock_code="600020", plate_type=2)

# Concept plates only (plate_type=3)
concept_plates = adata.stock.info.get_plate_east(stock_code="600020", plate_type=3)
```

The returned DataFrame contains:
- `stock_code`: Stock identifier
- `plate_code`: Plate identifier
- `plate_name`: Plate name
- `plate_type`: Type of plate ('行业', '板块', or '概念')
- `source`: Data provider

Sources: [adata/stock/info/concept/stock_concept_east.py:111-140]()

## Implementation Details

### Tonghuashun (THS) Implementation

- Uses multiple endpoints to retrieve concept data
- Supports three methods of lookup: concept_code, name, and index_code
- Provides detailed reasons for concept inclusion
- Handles specific cookie requirements and rate limiting challenges
- Supports wait_time parameter to avoid request throttling

Sources: [adata/stock/info/concept/stock_concept_ths.py:37-58](), [adata/stock/info/concept/stock_concept_ths.py:105-125](), [adata/stock/info/concept/stock_concept_ths.py:126-175](), [adata/stock/info/concept/stock_concept_ths.py:177-219](), [adata/stock/info/concept/stock_concept_ths.py:221-269](), [adata/stock/info/concept/stock_concept_ths.py:271-295]()

### East Money Implementation

- Uses simpler API endpoints with fewer parameters
- Only supports concept_code for constituent lookup
- Returns less detailed concept information
- Generally more stable with fewer rate limiting issues
- Provides additional plate information with type classification

Sources: [adata/stock/info/concept/stock_concept_east.py:29-50](), [adata/stock/info/concept/stock_concept_east.py:52-74](), [adata/stock/info/concept/stock_concept_east.py:76-109](), [adata/stock/info/concept/stock_concept_east.py:111-140]()

### Baidu Implementation 

- Only provides method to retrieve concepts for a stock
- Does not include concept constituents functionality
- Uses a structured JSON response format
- Provides concept name and code, but no detailed reasoning

Sources: [adata/stock/info/concept/stock_concept_baidu.py:32-63]()

## Common Issues and Troubleshooting

### Rate Limiting

Tonghuashun (THS) frequently implements IP-based rate limiting. The package includes:
- Configurable wait_time parameter to add delays between requests
- Error handling to detect rate limit messages
- Exception raising with informative messages

Example with wait time:
```python
# Add a 500ms delay between requests
concepts = adata.stock.info.concept_constituent_ths(concept_code="301539", wait_time=500)
```

Sources: [adata/stock/info/concept/stock_concept_ths.py:144](), [adata/stock/info/concept/stock_concept_ths.py:189](), [adata/stock/info/concept/stock_concept_ths.py:241]()

### Source Differences

Different data sources may return different concepts for the same stock:
- Tonghuashun tends to have more comprehensive and current concept lists
- East Money provides additional performance metrics
- Baidu offers alternative concept categorizations

For critical applications, consider checking multiple sources and cross-referencing results.

Sources: [adata/stock/info/concept/stock_concept_ths.py:1-5](), [adata/stock/info/concept/stock_concept_east.py:1-10](), [adata/stock/info/concept/stock_concept_baidu.py:1-10]()

## Integration with Other Components

Stock concepts are closely related to other components in the `adata` package:

- **Stock Information**: Concepts are one type of stock metadata alongside codes and basic information
- **Sentiment Analysis**: Hot concept rankings are available in the sentiment module
- **Market Indices**: Concept indices track the performance of stocks in a concept

To retrieve hot concept rankings:
```python
import adata
hot_concepts = adata.sentiment.hot.hot_concept_20_ths()
```

Sources: [tests/adata_test/sentiment/sentiment_hot_test.py:34-38]()

---


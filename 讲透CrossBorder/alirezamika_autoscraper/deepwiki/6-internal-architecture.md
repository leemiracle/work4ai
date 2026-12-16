<!-- source: DeepWiki mcp.deepwiki.com · repo alirezamika/autoscraper · page 6 Internal Architecture · fetched 2026-11-17 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)
- [autoscraper/utils.py](autoscraper/utils.py)

</details>



This document provides a detailed explanation of AutoScraper's internal design and implementation. It covers the system's core components, data structures, workflows, and how they integrate to provide automated web scraping functionality. For information about using the library, see [Core Concepts](#3) and [Usage Guide](#4).

## Overview

AutoScraper's architecture is centered around learning HTML patterns from examples and applying those patterns to extract similar data from web pages. The system is designed to automatically identify the structure of content without requiring manual rule definition.

```mermaid
graph TD
    subgraph "Core System Components"
        AS["AutoScraper Class"] --> HP["HTML Processing"]
        AS --> RB["Rule Building"]
        AS --> DE["Data Extraction"]
        AS --> RP["Result Processing"]
    end
    
    subgraph "External Dependencies"
        Req["requests library"] --> HP
        BS["BeautifulSoup"] --> HP
        Lxml["lxml parser"] --> HP
    end
    
    subgraph "Data Structures"
        Stack["Stack (Rules)"] --- RB
        Stack --- DE
        ResultItem["ResultItem"] --- RP
    end
```

Sources: [autoscraper/auto_scraper.py:22-44]()

## HTML Processing System

The HTML Processing system is responsible for retrieving web content and transforming it into a navigable structure.

```mermaid
flowchart LR
    subgraph "_fetch_html"
        URL["URL Input"] --> Headers["Set Headers"]
        Headers --> Request["Make HTTP Request"]
        Request --> Encoding["Handle Encoding"]
        Encoding --> HTML["Return HTML"]
    end
    
    subgraph "_get_soup"
        HTML --> Normalize["Normalize Text"]
        Normalize --> Parser["BeautifulSoup/lxml"]
        Parser --> Soup["Return Soup Object"]
    end
```

The HTML processing consists of two main components:

1. **HTML Fetching** (`_fetch_html`): 
   - Retrieves HTML content from URLs using the `requests` library
   - Sets appropriate headers including Host from URL
   - Handles text encoding detection

2. **HTML Parsing** (`_get_soup`):
   - Normalizes and unescapes HTML
   - Creates a BeautifulSoup object with the lxml parser
   - Provides a uniform interface for both URL and raw HTML inputs

This system provides the foundation for both the rule building and data extraction processes.

Sources: [autoscraper/auto_scraper.py:96-122]()

## Rule Building System

The Rule Building system learns patterns from example data and creates "stacks" (rule representations) that capture how to reach target elements in HTML.

```mermaid
flowchart TD
    Build["build() method"] --> GetSoup["_get_soup()"]
    GetSoup --> FindElements["_get_children()"]
    FindElements --> ChildHasText["_child_has_text()"]
    FindElements --> BuildRules["_build_stack()"]
    BuildRules --> Deduplicate["unique_stack_list()"]
    Deduplicate --> StoreRules["store in stack_list"]
```

The core components of the rule building process:

1. **Element Finding** (`_get_children`):
   - Identifies HTML elements containing the target text
   - Uses text matching to find elements with exact or similar content
   - Determines which attribute contains the target text (if any)

2. **Path Construction** (`_build_stack`):
   - Analyzes the HTML structure to build a path from the document root to the target element
   - Records tag names, attributes, and indices to define precise navigation
   - Calculates a unique hash for the rule to enable deduplication

3. **Rule Storage**:
   - Stores rules in the `stack_list` attribute of the `AutoScraper` class
   - Deduplicates rules using the `unique_stack_list` function

The table below shows the key components of the rule building process:

| Component | Function | Purpose |
|-----------|----------|---------|
| `build()` | Entry point | Processes wanted items and orchestrates rule creation |
| `_get_children()` | Element identification | Finds elements containing wanted text |
| `_child_has_text()` | Text matching | Determines if an element contains target text |
| `_build_stack()` | Rule creation | Creates a representation of the path to an element |
| `unique_stack_list()` | Deduplication | Removes duplicate rules based on hash |

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:258-295](), [autoscraper/auto_scraper.py:171-176]()

## Data Extraction System

The Data Extraction system applies the learned rules to extract data from new web pages. It provides two matching approaches: similar and exact.

```mermaid
flowchart TD
    GetResult["get_result()"] --> Similar["get_result_similar()"]
    GetResult --> Exact["get_result_exact()"]
    
    Similar --> GetResultStack["_get_result_with_stack()"]
    Exact --> GetResultIndex["_get_result_with_stack_index_based()"]
    
    subgraph "Result Processing"
        GetResultStack --> CleanResult["_clean_result()"]
        GetResultIndex --> CleanResult
        CleanResult --> FinalResult["Return Results"]
    end
```

The extraction system consists of two primary approaches:

1. **Similar Matching** (`get_result_similar`):
   - More flexible approach using `_get_result_with_stack` method
   - Matches elements based on tag names and attributes
   - Accommodates minor changes in document structure

2. **Exact Matching** (`get_result_exact`):
   - Strict approach using `_get_result_with_stack_index_based` method
   - Follows the exact index path recorded during rule building
   - More precise but less tolerant of structural changes

Both methods share common components:

- **Rule Application**: Navigates HTML using the stored paths
- **Content Extraction**: Extracts text or attribute values based on rule specifications
- **Result Processing**: Handles deduplication, grouping, and ordering of results

Sources: [autoscraper/auto_scraper.py:469-543](), [autoscraper/auto_scraper.py:545-609](), [autoscraper/auto_scraper.py:328-402]()

## Stack Structure (Rules)

The central data structure in AutoScraper is the "stack," which represents a scraping rule for identifying and extracting specific elements.

```mermaid
graph TD
    Stack["Stack (Rule)"] --> Content["content: List of tag paths"]
    Stack --> WantedAttr["wanted_attr: Attribute to extract"]
    Stack --> IsFullUrl["is_full_url: Boolean"]
    Stack --> IsNonRecText["is_non_rec_text: Boolean"]
    Stack --> Url["url: Source URL"]
    Stack --> Hash["hash: Unique hash"]
    Stack --> StackId["stack_id: Rule identifier"]
    Stack --> Alias["alias: User-defined name"]
    
    Content --> TagItem["TagItem: {name, attributes, index}"]
```

Each stack contains several key components:

- **`content`**: A list of HTML tag paths from root to target element
  - Each path item includes tag name, attributes (class/style), and index
- **`wanted_attr`**: Which attribute to extract (or `None` for text content)
- **`is_full_url`**: Whether to convert relative URLs to absolute
- **`is_non_rec_text`**: Whether to extract only non-recursive text
- **`url`**: Source URL where the rule was learned
- **`hash`**: Unique hash for deduplication
- **`stack_id`**: Rule identifier (e.g., "rule_a1b2")
- **`alias`**: User-defined name for grouping related rules

The `content` field contains the navigation path through HTML as a list of tuples:
```
[("div", {"class": "container"}, 0), ("p", {"class": "title"}, 2), ...]
```

Sources: [autoscraper/auto_scraper.py:258-295]()

## Text Matching System

AutoScraper includes a sophisticated text matching system to identify elements containing target text and to compare attributes during extraction.

```mermaid
flowchart LR
    subgraph "Text Processing Flow"
        Input["Input Text"] --> Normalize["normalize()"]
        Normalize --> Compare["text_match()"]
        
        TargetText["Target Text"] --> FuzzyText["FuzzyText Class"]
        FuzzyText --> Compare
        
        Compare --> Match["Match Result"]
    end
    
    subgraph "HTML Text Extraction"
        Element["HTML Element"] --> RegularText["element.getText()"]
        Element --> NonRecText["get_non_rec_text()"]
    end
```

Key components of the text matching system:

1. **Text Normalization** (`normalize`):
   - Standardizes text by applying Unicode normalization
   - Strips whitespace for consistent comparison
   - Handles both string and non-string inputs

2. **Fuzzy Text Matching**:
   - `text_match` function compares two texts with a configurable similarity threshold
   - `FuzzyText` class enables fuzzy matching for HTML attributes
   - Uses Python's `SequenceMatcher` to calculate similarity ratio

3. **Text Extraction Options**:
   - Regular text extraction (all text content)
   - Non-recursive text extraction (only direct text, excluding child elements)
   - Attribute value extraction (for href, src, etc.)

The fuzzy matching capabilities enable AutoScraper to identify elements even when text content varies slightly between pages.

Sources: [autoscraper/utils.py:36-47](), [autoscraper/utils.py:59-66](), [autoscraper/utils.py:32-33]()

## Result Processing

The result processing system handles the organization, deduplication, and formatting of extracted data.

```mermaid
flowchart TD
    ExtractedItems["Raw Extracted Items"] --> CleanResult["_clean_result()"]
    
    subgraph "Result Processing Options"
        CleanResult --> NotGrouped["Not Grouped"]
        CleanResult --> GroupedByRule["Grouped by Rule"]
        CleanResult --> GroupedByAlias["Grouped by Alias"]
        
        NotGrouped --> Unique["Deduplication"]
        NotGrouped --> Ordered["Ordering by position"]
    end
    
    subgraph "Data Structures"
        ResultItem["ResultItem Class"] --> Text["text: content"]
        ResultItem --> Index["index: position"]
    end
```

The result processing system includes these key components:

1. **Result Item** (`ResultItem` class):
   - Represents an extracted piece of data
   - Stores the text content and its index position in the document
   - Enables ordering results by their original position on the page

2. **Result Cleaning** (`_clean_result` method):
   - Processes raw extraction results
   - Performs deduplication with `unique_hashable` function
   - Handles grouping by rule ID or alias
   - Manages result ordering based on original position

3. **Grouping Options**:
   - No grouping: flat list of results
   - Grouped by rule: dictionary with rule IDs as keys
   - Grouped by alias: dictionary with rule aliases as keys

This system ensures that extraction results are returned in a consistent and user-friendly format.

Sources: [autoscraper/auto_scraper.py:446-467](), [autoscraper/utils.py:10-24](), [autoscraper/utils.py:50-56]()

## End-to-End Data Flow

The complete data flow through AutoScraper combines all components into two main workflows: learning and extraction.

```mermaid
flowchart TD
    subgraph "Learning Flow (build)"
        UserInput["User: URL + Examples"] --> FetchHTML["Fetch HTML"]
        FetchHTML --> ParseHTML["Parse HTML"]
        ParseHTML --> FindElements["Find Elements with Target Text"]
        FindElements --> BuildStacks["Build Stack Rules"]
        BuildStacks --> StoreRules["Store in stack_list"]
    end
    
    subgraph "Extraction Flow (get_result)"
        NewURL["User: New URL"] --> FetchNew["Fetch HTML"]
        FetchNew --> ParseNew["Parse HTML"]
        StoreRules --> ApplyRules["Apply Rules to HTML"]
        ParseNew --> ApplyRules
        ApplyRules --> Extract["Extract Content"]
        Extract --> Process["Process Results"]
        Process --> ReturnData["Return Data to User"]
    end
    
    subgraph "Persistence"
        StoreRules --> SaveRules["save() to JSON"]
        SaveRules --> JSONFile["JSON File"]
        JSONFile --> LoadRules["load() from JSON"]
        LoadRules --> StoreRules
    end
```

This diagram illustrates how:

1. **Learning Process**:
   - Begins with user-provided examples
   - Analyzes HTML to find patterns
   - Creates and stores rules

2. **Extraction Process**:
   - Takes a new URL as input
   - Applies stored rules to find similar elements
   - Extracts and processes the results

3. **Persistence Layer**:
   - Allows rules to be saved to disk
   - Enables loading previously created rules

This architecture enables AutoScraper's key value proposition: learn once, extract many times.

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:469-609](), [autoscraper/auto_scraper.py:54-94]()

## Internal-to-External Mapping

This diagram shows how AutoScraper's internal components map to real-world web page elements and data:

```mermaid
flowchart TD
    subgraph "Web Page"
        Title["<h1>Product Title</h1>"]
        Price["<span class='price'>$99.99</span>"]
        Desc["<div class='description'>Product details...</div>"]
    end
    
    subgraph "AutoScraper Internal Representation"
        TitleStack["Stack: {content: [...], wanted_attr: null}"]
        PriceStack["Stack: {content: [...], wanted_attr: null}"]
        DescStack["Stack: {content: [...], wanted_attr: null}"]
    end
    
    subgraph "Extracted Data"
        TitleData["'Product Title'"]
        PriceData["'$99.99'"]
        DescData["'Product details...'"]
    end
    
    Title -->|"build() analyzes"| TitleStack
    Price -->|"build() analyzes"| PriceStack
    Desc -->|"build() analyzes"| DescStack
    
    TitleStack -->|"get_result_similar() extracts"| TitleData
    PriceStack -->|"get_result_similar() extracts"| PriceData
    DescStack -->|"get_result_similar() extracts"| DescData
```

This diagram demonstrates how:

1. AutoScraper converts HTML elements into stack rules during the building phase
2. These rules capture the essential structure to locate similar elements
3. During extraction, the rules are applied to find and extract the corresponding data

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:469-543]()

## Method Reference Table

The table below summarizes the key public methods of the `AutoScraper` class:

| Method | Purpose | Key Parameters | Return Value |
|--------|---------|----------------|--------------|
| `build()` | Learns scraping patterns | `url`, `wanted_list`, `text_fuzz_ratio` | List of extracted items |
| `get_result_similar()` | Flexible extraction | `url`, `html`, `attr_fuzz_ratio` | List or dict of results |
| `get_result_exact()` | Strict extraction | `url`, `html`, `attr_fuzz_ratio` | List or dict of results |
| `get_result()` | Combined extraction | `url`, `html`, `attr_fuzz_ratio` | Tuple of (similar, exact) results |
| `save()` | Saves rules to file | `file_path` | None |
| `load()` | Loads rules from file | `file_path` | None |
| `remove_rules()` | Removes rules | `rules` (list of IDs) | None |
| `keep_rules()` | Keeps only listed rules | `rules` (list of IDs) | None |
| `set_rule_aliases()` | Sets rule aliases | `rule_aliases` (dict) | None |

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:469-669](), [autoscraper/auto_scraper.py:54-94](), [autoscraper/auto_scraper.py:671-719]()

---


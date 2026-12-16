<!-- source: DeepWiki mcp.deepwiki.com · repo alirezamika/autoscraper · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



AutoScraper is a smart, automatic, fast, and lightweight web scraping library for Python. It simplifies web scraping by learning extraction patterns from example data, eliminating the need to manually write complex scraping rules. This page provides a high-level overview of AutoScraper's architecture, workflow, and key components.

For detailed installation instructions, see [Installation](#2). For in-depth usage examples, refer to [Usage Guide](#4).

## Purpose and Key Features

AutoScraper enables users to extract structured data from websites by providing sample data they wish to extract. The library then:

1. Automatically identifies the HTML patterns corresponding to the sample data
2. Creates reusable scraping rules based on these patterns 
3. Applies these rules to extract similar data from the same or different pages
4. Provides options for exact or similar matching based on requirements

The library supports scraping text content, URLs, and attribute values from HTML elements with minimal code.

Sources: [README.md:1-6](), [autoscraper/auto_scraper.py:22-44]()

## System Architecture

AutoScraper follows a modular architecture with distinct components handling different aspects of the scraping process.

```mermaid
flowchart TD
    subgraph "AutoScraper System"
        A["AutoScraper Class"] --> B["HTML Fetcher"]
        A --> C["HTML Parser"]
        A --> D["Rule Builder"]
        A --> E["Rule Applier"]
        A --> F["Result Processor"]
        
        B --> C
        C --> D
        D --> G["stack_list\n(Learned Rules)"]
        G --> E
        E --> F
    end
    
    subgraph "External Dependencies"
        H["requests"] --> B
        I["BeautifulSoup"] --> C
        J["lxml"] --> C
    end
```

**Key Components:**
- **AutoScraper Class**: The main interface that orchestrates the entire process
- **HTML Fetcher**: Retrieves HTML content from URLs
- **HTML Parser**: Converts HTML into a traversable structure using BeautifulSoup
- **Rule Builder**: Identifies patterns and creates scraping rules
- **Rule Applier**: Applies learned rules to extract data
- **Result Processor**: Handles deduplication and result formatting

Sources: [autoscraper/auto_scraper.py:22-44](), [autoscraper/auto_scraper.py:46-53](), [autoscraper/auto_scraper.py:96-122]()

## User Workflow

The typical workflow for using AutoScraper involves three main phases:

```mermaid
sequenceDiagram
    participant User
    participant AutoScraper
    participant Website
    
    Note over User,Website: Learning Phase
    User->>AutoScraper: Initialize AutoScraper()
    User->>AutoScraper: build(url, wanted_list)
    AutoScraper->>Website: Fetch HTML
    AutoScraper->>AutoScraper: Identify patterns
    AutoScraper->>AutoScraper: Create scraping rules
    AutoScraper-->>User: Return matched elements
    
    Note over User,Website: Persistence Phase (Optional)
    User->>AutoScraper: save("model.json")
    User->>AutoScraper: load("model.json")
    
    Note over User,Website: Extraction Phase
    User->>AutoScraper: get_result_similar(new_url)
    AutoScraper->>Website: Fetch HTML from new URL
    AutoScraper->>AutoScraper: Apply scraping rules
    AutoScraper-->>User: Return extracted data
```

1. **Learning Phase**: User provides example data, and AutoScraper learns extraction patterns
2. **Persistence Phase**: Optionally save and load learned rules for reuse
3. **Extraction Phase**: Apply learned rules to extract similar data from new pages

Sources: [README.md:28-101](), [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:469-669]()

## Rule Structure

At the core of AutoScraper is the "stack" system, which represents learned scraping rules.

```mermaid
classDiagram
    class Stack {
        content: List
        wanted_attr: String
        is_full_url: Boolean
        is_non_rec_text: Boolean
        url: String
        hash: String
        stack_id: String
        alias: String
    }
    
    class ContentItem {
        tag_name: String
        attributes: Dict
        index: Integer
    }
    
    Stack o-- ContentItem : contains
```

Each stack contains:
- **content**: A list of HTML elements and their attributes that form a path to the target data
- **wanted_attr**: Which attribute to extract (or None for text content)
- **is_full_url**: Whether to convert relative URLs to absolute URLs
- **is_non_rec_text**: Whether to extract text non-recursively
- **stack_id**: Unique identifier for the rule
- **alias**: Optional user-defined name for the rule

Sources: [autoscraper/auto_scraper.py:258-295]()

## Data Extraction Methods

AutoScraper provides two primary methods for extracting data using learned rules:

1. **Similar Matching**: More flexible, finds elements with similar structure
   - Implemented in `get_result_similar()`
   - Useful when page structure might vary slightly

2. **Exact Matching**: More precise, requires exact structure match
   - Implemented in `get_result_exact()`
   - Best when page structure is consistent

A combined method `get_result()` returns both similar and exact matches.

Sources: [autoscraper/auto_scraper.py:469-669]()

## Rule Management

AutoScraper provides methods to manage the learned rules:

| Method | Purpose |
|--------|---------|
| `save(file_path)` | Saves rules to a JSON file |
| `load(file_path)` | Loads rules from a JSON file |
| `remove_rules(rules)` | Removes specified rules |
| `keep_rules(rules)` | Keeps only specified rules |
| `set_rule_aliases(rule_aliases)` | Sets aliases for rules |

Sources: [autoscraper/auto_scraper.py:54-70](), [autoscraper/auto_scraper.py:71-94](), [autoscraper/auto_scraper.py:671-719]()

## Internal Data Flow

The internal data flow during rule building and application:

```mermaid
flowchart TD
    A["User Input:\nURL + wanted_list"] --> B["Fetch HTML\n_fetch_html()"]
    B --> C["Parse HTML\n_get_soup()"]
    C --> D["Find Elements\n_get_children()"]
    D --> E["Build Stacks\n_build_stack()"]
    E --> F["Store in stack_list"]
    
    G["New URL for Extraction"] --> H["Fetch & Parse HTML"]
    F --> I["Apply Rules\n_get_result_with_stack()"]
    H --> I
    I --> J["Process Results\n_clean_result()"]
    J --> K["Return to User"]
```

This process involves:
1. Finding HTML elements containing the wanted data
2. Building stack representations of the paths to these elements
3. Storing these stacks for future use
4. Applying stacks to new HTML to extract similar data

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:298-357](), [autoscraper/auto_scraper.py:446-467]()

## Integration with Other Systems

AutoScraper can be integrated with other systems:

- **Web APIs**: Create APIs that serve scraped data
- **Data Analysis Pipelines**: Feed scraped data into analysis workflows
- **Monitoring Systems**: Track changes in web content over time
- **Automation Scripts**: Collect data for automated processes

For an example of integrating AutoScraper with Flask to create APIs, see the tutorial referenced in the README.

Sources: [README.md:136-139]()

## Relationship to Other Wiki Pages

This overview provides a foundation for understanding AutoScraper. For more details:

- [Installation](#2): How to install AutoScraper
- [Core Concepts](#3): Detailed explanation of key concepts
- [Usage Guide](#4): Comprehensive examples
- [API Reference](#5): Complete reference of classes and methods
- [Internal Architecture](#6): In-depth technical details

---


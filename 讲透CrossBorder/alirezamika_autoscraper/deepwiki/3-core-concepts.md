<!-- source: DeepWiki mcp.deepwiki.com · repo alirezamika/autoscraper · page 3 Core Concepts · fetched 2026-11-17 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



This page explains the fundamental concepts and terminology used in AutoScraper. Understanding these core concepts is essential for effectively using the library for web scraping tasks. For practical usage examples, see [Usage Guide](#4).

## Rule-Based Scraping Approach

AutoScraper uses a rule-based approach to web scraping. Instead of requiring users to manually define complex CSS selectors or XPath expressions, AutoScraper learns scraping rules automatically by analyzing examples of the data you want to extract.

```mermaid
flowchart TD
    A["User provides examples"] --> B["AutoScraper analyzes HTML"]
    B --> C["AutoScraper creates scraping rules"]
    C --> D["Rules are stored in stack_list"]
    D --> E["Rules are applied to new pages"]
    E --> F["Similar content is extracted"]
```

The main advantages of this approach are:
- No need to understand HTML structure
- Automatic adaptation to different websites
- Resilience to minor website changes

Sources: [autoscraper/auto_scraper.py:22-44](), [README.md:4-6]()

## Stack List

The central data structure in AutoScraper is the `stack_list`. This is a list of scraping rules that the library learns from provided examples.

```mermaid
classDiagram
    class "AutoScraper" {
        +stack_list
        +build()
        +get_result_similar()
        +get_result_exact()
    }
    
    class "stack_list" {
        List of Stack objects
    }
    
    class "Stack" {
        +content
        +wanted_attr
        +is_full_url
        +is_non_rec_text
        +url
        +hash
        +stack_id
        +alias
    }
    
    "AutoScraper" --> "stack_list" : contains
    "stack_list" --> "Stack" : contains
```

Each scraping rule within the `stack_list` is represented as a dictionary (referred to as a "stack") with the following key components:

| Component | Description | Source |
|-----------|-------------|--------|
| `content` | List of HTML tag paths to reach the target element | [auto_scraper.py:260-282]() |
| `wanted_attr` | Attribute to extract (None for text content) | [auto_scraper.py:283-286]() |
| `is_full_url` | Whether to convert relative URLs to absolute | [auto_scraper.py:284-289]() |
| `is_non_rec_text` | Whether to use non-recursive text extraction | [auto_scraper.py:285-289]() |
| `url` | Source URL (only used when is_full_url is True) | [auto_scraper.py:292]() |
| `hash` | Unique hash of the stack for identification | [auto_scraper.py:293]() |
| `stack_id` | Human-readable identifier for the rule | [auto_scraper.py:294]() |
| `alias` | Optional user-defined name for the rule | [auto_scraper.py:248](), [auto_scraper.py:717-719]() |

Sources: [autoscraper/auto_scraper.py:287-295]()

## Stack Structure

A stack represents a path through the HTML document to reach a specific element. The structure is hierarchical and captures both the element hierarchy and positional information.

```mermaid
flowchart TD
    subgraph "Stack Structure"
        A["Stack"] --> B["content: HTML path"]
        A --> C["wanted_attr: Attribute to extract"]
        A --> D["is_full_url: Boolean"]
        A --> E["is_non_rec_text: Boolean"]
        A --> F["Other metadata"]
    end
    
    subgraph "Content Structure"
        B --> G["Parent element (name, attributes)"]
        G --> H["Child element (name, attributes, index)"]
        H --> I["Target element (name, attributes)"]
    end
```

The `content` field is a list of tuples, each representing a node in the HTML path:
1. For non-leaf nodes: `(tag_name, attributes, index)`
2. For the leaf node: `(tag_name, attributes)`

For example, to reach a specific `<span>` inside a `<div>` inside the `<body>`, the content might look like:
```
[('body', {}, 0), ('div', {'class': 'container'}, 2), ('span', {'class': 'price'})]
```

Sources: [autoscraper/auto_scraper.py:258-295]()

## Learning Process

The learning process is implemented in the `build()` method and is how AutoScraper creates rules from examples.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "AutoScraper" as AS
    participant "HTML Parser" as HP
    participant "Rule Builder" as RB

    U->>AS: build(url, wanted_list)
    AS->>HP: _get_soup(url)
    HP->>AS: soup
    
    loop For each wanted item
        AS->>AS: _get_children(soup, wanted_item)
        loop For each matching child
            AS->>RB: _get_result_for_child(child, soup)
            RB->>RB: _build_stack(child)
            RB->>AS: stack
            AS->>AS: Add stack to stack_list
        end
    end
    
    AS->>AS: unique_stack_list(stack_list)
    AS->>U: result_list
```

The learning process follows these steps:
1. Fetch and parse the HTML from the provided URL
2. For each item in the `wanted_list`:
   a. Find all HTML elements containing that text/content
   b. For each match, build a stack representing the path to that element
   c. Store the stack in the `stack_list`
3. Remove duplicate stacks
4. Return the extracted content

Sources: [autoscraper/auto_scraper.py:178-256]()

## Extraction Methods

AutoScraper provides two main methods for extracting data: similar and exact matching.

```mermaid
flowchart TD
    A["AutoScraper with learned rules"] --> B["Choose extraction method"]
    B -->|"Flexible matching"| C["get_result_similar()"]
    B -->|"Strict matching"| D["get_result_exact()"]
    B -->|"Both methods"| E["get_result()"]
    
    C --> F["_get_result_with_stack()"]
    D --> G["_get_result_with_stack_index_based()"]
    E --> C
    E --> D
    
    F --> H["Results"]
    G --> H
```

### Similar Matching
- Uses `_get_result_with_stack()` method
- More flexible approach that finds elements with similar structure
- Better for content that might have minor variations
- Can find multiple matches for each rule

### Exact Matching
- Uses `_get_result_with_stack_index_based()` method
- Strictly follows the index-based path through the HTML
- Better for precise targeting of specific elements
- Works well when HTML structure is consistent

Sources: [autoscraper/auto_scraper.py:469-569](), [autoscraper/auto_scraper.py:611-669]()

## Result Processing

After extraction, results are processed based on user preferences. The processing options include:

```mermaid
flowchart TD
    A["Raw extraction results"] --> B["_clean_result()"]
    
    B -->|"grouped=True"| C["Results grouped by rule_id"]
    B -->|"group_by_alias=True"| D["Results grouped by alias"]
    B -->|"unique=True"| E["Duplicate results removed"]
    B -->|"keep_order=True"| F["Results ordered as on page"]
    
    C --> G["Final processed results"]
    D --> G
    E --> G
    F --> G
```

The main result processing options are:
1. **Grouping**: Results can be grouped by rule ID or alias
2. **Deduplication**: Duplicate results can be removed
3. **Ordering**: Results can be ordered as they appear on the page

Sources: [autoscraper/auto_scraper.py:446-467]()

## Rule Management

AutoScraper provides methods to manage the learned rules:

```mermaid
flowchart TD
    A["AutoScraper with stack_list"] --> B["Rule Management Operations"]
    
    B --> C["save(): Save rules to file"]
    B --> D["load(): Load rules from file"]
    B --> E["remove_rules(): Remove specific rules"]
    B --> F["keep_rules(): Keep only specific rules"]
    B --> G["set_rule_aliases(): Assign aliases to rules"]
    
    C --> H["Persistent storage"]
    D --> A
    E --> A
    F --> A
    G --> A
```

Rule management capabilities allow:
1. **Persistence**: Save and load rules to/from JSON files
2. **Filtering**: Remove unwanted rules or keep only specific ones
3. **Organization**: Assign aliases to rules for better grouping and identification

Sources: [autoscraper/auto_scraper.py:54-94](), [autoscraper/auto_scraper.py:671-719]()

---


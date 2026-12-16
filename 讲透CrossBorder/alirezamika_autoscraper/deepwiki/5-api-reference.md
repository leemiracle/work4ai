<!-- source: DeepWiki mcp.deepwiki.com · repo alirezamika/autoscraper · page 5 API Reference · fetched 2026-11-17 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoscraper/__init__.py](autoscraper/__init__.py)
- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



This document provides a comprehensive reference for the AutoScraper library's public API. It covers all classes, methods, and utility functions available to users building web scraping solutions.

For information about installation, see [Installation](#2), and for basic usage examples, see [Usage Guide](#4).

## Class Diagram

**AutoScraper Main Components and Methods**

```mermaid
classDiagram
    class AutoScraper {
        +stack_list: list
        +request_headers: dict
        +__init__(stack_list=None)
        +build(url, wanted_list, wanted_dict, html, request_args, update, text_fuzz_ratio)
        +get_result_similar(url, html, soup, request_args, grouped, group_by_alias, unique, attr_fuzz_ratio, keep_blank, keep_order, contain_sibling_leaves)
        +get_result_exact(url, html, soup, request_args, grouped, group_by_alias, unique, attr_fuzz_ratio, keep_blank)
        +get_result(url, html, request_args, grouped, group_by_alias, unique, attr_fuzz_ratio)
        +save(file_path)
        +load(file_path)
        +remove_rules(rules)
        +keep_rules(rules)
        +set_rule_aliases(rule_aliases)
    }
```

Sources: [autoscraper/auto_scraper.py:22-723]()

## API Components Relationship

**Relationship Between API Components**

```mermaid
graph TD
    User["Client Code"] -->|"Creates"| A["AutoScraper Instance"]
    A -->|"Contains"| B["stack_list"]
    User -->|"Calls"| C["build()"]
    User -->|"Calls"| D["get_result_similar()"]
    User -->|"Calls"| E["get_result_exact()"]
    User -->|"Calls"| F["get_result()"]
    User -->|"Calls"| G["save()/load()"]
    User -->|"Calls"| H["remove_rules()/keep_rules()"]
    User -->|"Calls"| I["set_rule_aliases()"]
    
    C -->|"Populates"| B
    D -->|"Uses"| B
    E -->|"Uses"| B
    F -->|"Uses"| D
    F -->|"Uses"| E
    G -->|"Persists/Loads"| B
    H -->|"Modifies"| B
    I -->|"Modifies"| B
    
    B -->|"Contains"| J["Rule Objects"]
    J -->|"Has"| K["content"]
    J -->|"Has"| L["wanted_attr"]
    J -->|"Has"| M["stack_id"]
    J -->|"Has"| N["alias"]
```

Sources: [autoscraper/auto_scraper.py:22-723]()

## AutoScraper Class

The `AutoScraper` class is the primary interface for the library. It provides methods for building scraping rules, extracting data, and managing the rule set.

### Constructor

```python
AutoScraper(stack_list=None)
```

Creates a new AutoScraper instance.

Parameters:
- `stack_list` (list, optional): Pre-defined list of scraping rules. Defaults to an empty list.

Sources: [autoscraper/auto_scraper.py:51-52]()

### Attributes

- `stack_list` (list): List of rules learned by AutoScraper
- `request_headers` (dict): Default headers used for HTTP requests

Sources: [autoscraper/auto_scraper.py:30-48]()

### Methods

#### build

```python
build(url=None, wanted_list=None, wanted_dict=None, html=None, 
      request_args=None, update=False, text_fuzz_ratio=1.0)
```

Learns scraping rules based on examples provided in `wanted_list` or `wanted_dict`.

Parameters:
- `url` (str, optional): URL to fetch HTML from. Either `url` or `html` must be provided.
- `wanted_list` (list, optional): List of text items to find in the HTML. Ignored if `wanted_dict` is provided.
- `wanted_dict` (dict, optional): Dictionary mapping aliases to lists of target texts.
- `html` (str, optional): HTML content to analyze instead of fetching from URL.
- `request_args` (dict, optional): Additional arguments for the HTTP request.
- `update` (bool, optional): If True, adds new rules to existing ones. If False, replaces existing rules. Default is False.
- `text_fuzz_ratio` (float, optional): Fuzzy matching ratio (0.0 to 1.0) for text matching. Default is 1.0 (exact match).

Returns:
- List of found items matching the examples.

Sources: [autoscraper/auto_scraper.py:178-256]()

#### get_result_similar

```python
get_result_similar(url=None, html=None, soup=None, request_args=None, 
                  grouped=False, group_by_alias=False, unique=None, 
                  attr_fuzz_ratio=1.0, keep_blank=False, keep_order=False, 
                  contain_sibling_leaves=False)
```

Gets similar results based on previously learned rules, allowing for some flexibility in matching.

Parameters:
- `url` (str, optional): URL to scrape. Either `url` or `html` must be provided.
- `html` (str, optional): HTML content to scrape.
- `soup` (BeautifulSoup, optional): Pre-parsed BeautifulSoup object.
- `request_args` (dict, optional): Additional arguments for the HTTP request.
- `grouped` (bool, optional): If True, returns results grouped by rule ID. Default is False.
- `group_by_alias` (bool, optional): If True, returns results grouped by alias. Default is False.
- `unique` (bool, optional): If True, removes duplicate results. Default is True for non-grouped, False for grouped.
- `attr_fuzz_ratio` (float, optional): Fuzzy matching ratio for attribute matching. Default is 1.0 (exact match).
- `keep_blank` (bool, optional): If True, keeps blank results. Default is False.
- `keep_order` (bool, optional): If True, preserves order of elements as they appear. Default is False.
- `contain_sibling_leaves` (bool, optional): If True, includes sibling leaf elements. Default is False.

Returns:
- List of extracted items, or dictionary if `grouped` or `group_by_alias` is True.

Sources: [autoscraper/auto_scraper.py:469-543]()

#### get_result_exact

```python
get_result_exact(url=None, html=None, soup=None, request_args=None, 
                grouped=False, group_by_alias=False, unique=None, 
                attr_fuzz_ratio=1.0, keep_blank=False)
```

Gets exact results based on previously learned rules, requiring strict matching of HTML structure.

Parameters:
- `url` (str, optional): URL to scrape. Either `url` or `html` must be provided.
- `html` (str, optional): HTML content to scrape.
- `soup` (BeautifulSoup, optional): Pre-parsed BeautifulSoup object.
- `request_args` (dict, optional): Additional arguments for the HTTP request.
- `grouped` (bool, optional): If True, returns results grouped by rule ID. Default is False.
- `group_by_alias` (bool, optional): If True, returns results grouped by alias. Default is False.
- `unique` (bool, optional): If True, removes duplicate results. Default is True for non-grouped, False for grouped.
- `attr_fuzz_ratio` (float, optional): Fuzzy matching ratio for attribute matching. Default is 1.0.
- `keep_blank` (bool, optional): If True, keeps blank results. Default is False.

Returns:
- List of extracted items, or dictionary if `grouped` or `group_by_alias` is True.

Sources: [autoscraper/auto_scraper.py:545-609]()

#### get_result

```python
get_result(url=None, html=None, request_args=None, grouped=False, 
          group_by_alias=False, unique=None, attr_fuzz_ratio=1.0)
```

Gets both similar and exact results based on previously learned rules.

Parameters:
- Same as `get_result_similar` and `get_result_exact` but without some of the specialized parameters.

Returns:
- Tuple of (similar_results, exact_results), each in the format described in their respective methods.

Sources: [autoscraper/auto_scraper.py:611-669]()

#### save

```python
save(file_path)
```

Serializes the stack_list as JSON and saves it to a file.

Parameters:
- `file_path` (str): Path where the rules will be saved.

Sources: [autoscraper/auto_scraper.py:54-70]()

#### load

```python
load(file_path)
```

Loads previously saved rules from a JSON file.

Parameters:
- `file_path` (str): Path to the saved rules file.

Sources: [autoscraper/auto_scraper.py:72-94]()

#### remove_rules

```python
remove_rules(rules)
```

Removes specified rules from the stack_list.

Parameters:
- `rules` (list): List of rule IDs to remove.

Sources: [autoscraper/auto_scraper.py:671-685]()

#### keep_rules

```python
keep_rules(rules)
```

Keeps only the specified rules and removes all others.

Parameters:
- `rules` (list): List of rule IDs to keep.

Sources: [autoscraper/auto_scraper.py:687-701]()

#### set_rule_aliases

```python
set_rule_aliases(rule_aliases)
```

Sets aliases for specified rules.

Parameters:
- `rule_aliases` (dict): Dictionary mapping rule IDs to aliases.

Sources: [autoscraper/auto_scraper.py:703-719]()

## Rule Structure

**Rule (Stack) Data Model**

```mermaid
graph TD
    Stack["Rule (Stack Object)"] --> Content["content: List of tag paths"]
    Stack --> WantedAttr["wanted_attr: Attribute to extract"]
    Stack --> IsFullUrl["is_full_url: Boolean"]
    Stack --> IsNonRecText["is_non_rec_text: Boolean"]
    Stack --> URL["url: Source URL"]
    Stack --> Hash["hash: Unique identifier"]
    Stack --> StackId["stack_id: Rule ID (e.g., rule_xyzw)"]
    Stack --> Alias["alias: User-defined name"]
    
    Content --> TagItem["Tag Item: (name, attributes, index)"]
```

Sources: [autoscraper/auto_scraper.py:258-295]()

## Utility Functions

The AutoScraper library uses several utility functions to support its operations:

| Function | Description |
|----------|-------------|
| `FuzzyText` | Class for fuzzy text matching with a specified ratio threshold |
| `ResultItem` | Class representing a scraped result with text content and positional index |
| `get_non_rec_text` | Extracts text from an HTML element without including text from child elements |
| `get_random_str` | Generates a random string of specified length |
| `normalize` | Normalizes text for consistent matching |
| `text_match` | Matches text with optional fuzzy matching capabilities |
| `unique_hashable` | Removes duplicate items from a list while preserving order |
| `unique_stack_list` | Removes duplicate scraping rules from a stack list while preserving order |

Sources: [autoscraper/auto_scraper.py:10-19]()

## Parameter Tables

### HTTP Request Parameters

The following parameters are common to methods that make HTTP requests:

| Parameter | Type | Description |
|-----------|------|-------------|
| `url` | str | URL of the target web page |
| `html` | str | HTML content as an alternative to fetching from URL |
| `request_args` | dict | Additional parameters for the requests module (e.g., proxies, headers) |

### Result Formatting Parameters

These parameters control how results are formatted and returned:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `grouped` | bool | False | Group results by rule ID |
| `group_by_alias` | bool | False | Group results by rule alias |
| `unique` | bool | Varies | Remove duplicate results |
| `keep_blank` | bool | False | Include blank/empty results |
| `keep_order` | bool | False | Preserve original order of elements |

## Usage Workflow

**Typical AutoScraper API Usage Flow**

```mermaid
sequenceDiagram
    participant User as "Client Code"
    participant AS as "AutoScraper"
    participant Web as "Web Page"
    
    User->>AS: create AutoScraper()
    User->>AS: build(url, wanted_list)
    AS->>Web: fetch HTML
    Web-->>AS: return HTML
    AS->>AS: analyze and build rules
    AS-->>User: return found items
    
    User->>AS: get_result_similar(new_url)
    AS->>Web: fetch HTML
    Web-->>AS: return HTML
    AS->>AS: apply rules with flexibility
    AS-->>User: return extracted data
    
    User->>AS: save("model.json")
    AS-->>User: rules saved
    
    User->>AS: load("model.json")
    User->>AS: get_result_exact(url)
    AS->>Web: fetch HTML
    Web-->>AS: return HTML
    AS->>AS: apply rules strictly
    AS-->>User: return extracted data
```

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:469-609](), [autoscraper/auto_scraper.py:54-94]()

## Example Parameter Combinations

The following table shows common parameter combinations for different scraping scenarios:

| Scenario | Key Parameters | Description |
|----------|----------------|-------------|
| Basic Learning | `url`, `wanted_list` | Learn rules from examples on a web page |
| Aliased Learning | `url`, `wanted_dict` | Learn rules with aliases for different data types |
| Extract from URL | `url` (to get_result_*) | Extract data from a new URL using learned rules |
| Extract from HTML | `html` (to get_result_*) | Extract data from HTML string using learned rules |
| Flexible Matching | `attr_fuzz_ratio` < 1.0 | Allow for some variation in HTML structure |
| Organized Results | `group_by_alias=True` | Get results organized by their category aliases |
| Model Persistence | `save()`, `load()` | Save and restore learned rules between sessions |
| Rule Management | `remove_rules()`, `keep_rules()` | Refine the rule set by removing or keeping specific rules |

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:469-609]()

---


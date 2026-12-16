# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides technical instructions for installing the AutoScraper library, a lightweight web scraping system for Python. For information about how to use AutoScraper after installation, please refer to the [Usage Guide](#4).

## Prerequisites

Before installing AutoScraper, ensure your system meets the following requirements:

- Python 3.6 or higher
- pip package manager (typically included with Python)

Sources: [setup.py:28]()

## Installation Methods

AutoScraper can be installed using one of three methods:

### 1. Install from PyPI

The recommended method for most users, installing the stable release from the Python Package Index:

```bash
pip install autoscraper
```

### 2. Install from GitHub Repository

To install the latest development version directly from the source repository:

```bash
pip install git+https://github.com/alirezamika/autoscraper.git
```

### 3. Install from Source

If you have downloaded or cloned the source code:

```bash
python setup.py install
```

Sources: [README.md:13-26]()

## Installation Workflow

The following diagram illustrates the AutoScraper installation process:

```mermaid
graph TD
    A["Start Installation"] --> B["Check Python Version (>=3.6)"]
    B -->|"Version compatible"| C["Choose Installation Method"]
    C -->|"Method 1"| D["pip install autoscraper"]
    C -->|"Method 2"| E["pip install git+https://github.com/alirezamika/autoscraper.git"]
    C -->|"Method 3"| F["python setup.py install"]
    D --> G["autoscraper Installed"]
    E --> G
    F --> G
```

Sources: [README.md:13-26](), [setup.py:12-29]()

## Dependencies

AutoScraper depends on the following Python libraries, which are automatically installed when using any of the installation methods:

| Dependency | Purpose | Required Version |
|------------|---------|------------------|
| requests   | Making HTTP requests to fetch web pages | Latest |
| bs4 (BeautifulSoup) | Parsing HTML content | Latest |
| lxml | HTML parser backend for BeautifulSoup | Latest |

The diagram below illustrates how the `AutoScraper` class utilizes these dependencies in the codebase:

```mermaid
graph TD
    A["AutoScraper class"] --> B["requests.get()"]
    A --> C["bs4.BeautifulSoup"]
    A --> D["lxml parser"]
    C -->|"uses as parser"| D
    B -->|"fetches"| E["HTML content"]
    E -->|"parsed by"| C
```

Sources: [setup.py:29]()

## Verifying Installation

To verify that AutoScraper has been installed correctly, run the following Python code:

```python
from autoscraper import AutoScraper
scraper = AutoScraper()
print("AutoScraper installed successfully!")
```

If the code executes without errors, the installation was successful.

## Package Information

The current stable version of AutoScraper is 1.1.14. The package is maintained by Alireza Mika and is published under the MIT License.

| Package Attribute | Value |
|-------------------|-------|
| Name | autoscraper |
| Version | 1.1.14 |
| Author | Alireza Mika |
| License | MIT |
| Python Requirement | >=3.6 |

Sources: [setup.py:11-29]()

After installation, you can begin using AutoScraper to create web scraping models. For usage instructions, see the [Usage Guide](#4) and for understanding the core concepts behind AutoScraper, refer to [Core Concepts](#3).

---

# Page: Core Concepts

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

# Page: Scraping Rules

# Scraping Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



Scraping Rules are the core component of AutoScraper that enable automatic data extraction from web pages. This document explains how rules are structured, created, applied, and managed within the AutoScraper system. For information about how rules are organized within stacks, see [Stack Structure](#3.2).

## What are Scraping Rules?

Scraping Rules in AutoScraper are patterns that represent paths to specific elements in an HTML document. They're automatically generated from examples provided by the user and stored in the `stack_list` attribute of the `AutoScraper` class. Each rule contains information about:

1. The HTML path to reach a target element
2. Which attribute to extract from the element
3. Additional metadata to guide the extraction process

Rules allow AutoScraper to identify and extract similar content from different pages without requiring the user to write explicit selectors or XPath expressions.

Sources: [autoscraper/auto_scraper.py:30-31]()

## Rule Structure

Each scraping rule is represented as a dictionary with the following components:

```mermaid
graph TD
    stack["Scraping Rule (Stack)"] --> content["content: List of tag paths"]
    stack --> wanted_attr["wanted_attr: Attribute to extract"]
    stack --> is_full_url["is_full_url: Boolean"]
    stack --> is_non_rec_text["is_non_rec_text: Boolean"]
    stack --> url["url: Source URL"]
    stack --> hash["hash: Unique identifier"]
    stack --> stack_id["stack_id: Rule identifier (e.g., rule_XXXX)"]
    stack --> alias["alias: User-defined name (optional)"]
    
    content --> tagItem["TagItem: {name, attributes, index}"]
```

**Rule Components Explained**

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `content` | List of tag paths from the root to the target element, including tag names, attributes, and indices | [auto_scraper.py:260-295]() |
| `wanted_attr` | The attribute to extract (e.g., `href`, `src`), or `None` for text content | [auto_scraper.py:284]() |
| `is_full_url` | Boolean indicating whether to join relative URLs with the base URL | [auto_scraper.py:285]() |
| `is_non_rec_text` | Boolean indicating whether to extract non-recursive text | [auto_scraper.py:286]() |
| `url` | The source URL (used when `is_full_url` is `True`) | [auto_scraper.py:292]() |
| `hash` | A SHA-256 hash of the rule for uniqueness checking | [auto_scraper.py:294]() |
| `stack_id` | A unique identifier for the rule (e.g., `rule_XXXX`) | [auto_scraper.py:294]() |
| `alias` | Optional user-defined name for grouping results | [auto_scraper.py:248]() |

Sources: [autoscraper/auto_scraper.py:260-295](), [autoscraper/auto_scraper.py:284-294]()

## Rule Creation Process

Rules are automatically created when you call the `build` method with example content you want to extract. The process follows these steps:

```mermaid
flowchart TD
    A["User provides wanted content and URL"] --> B["Fetch and parse HTML"]
    B --> C["Find elements containing wanted content"]
    C --> D["Build stack for each matching element"]
    D --> E["Add rules to stack_list"]
    E --> F["Deduplicate rules"]
    
    subgraph "build method"
        B
        C
        D
        E
        F
    end
    
    subgraph "_build_stack method"
        G["Start with matching element"]
        H["Add element to content list"]
        I["Traverse up to parent"]
        J["Find child index in parent"]
        K["Add parent with index to content"]
        L["Continue until root"]
        M["Create complete stack dictionary"]
    end
    
    D --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> I
    I -- "Reached root" --> L
    L --> M
```

**Key Steps in Rule Creation:**

1. The system parses the HTML document using BeautifulSoup
2. It searches for elements containing the wanted text or matching an attribute value
3. For each match, it creates a stack by traversing up the DOM hierarchy
4. Each node in the path includes:
   - Tag name
   - Relevant attributes (class, style)
   - Index position among siblings
5. Additional metadata like `wanted_attr` and `is_full_url` is added
6. A unique hash and ID are generated for the rule
7. The rule is added to the `stack_list`

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:259-295]()

## How Rules Are Applied

AutoScraper provides two methods for applying rules to extract data:

### Similar Matching (Flexible)

The `get_result_similar` method applies rules more flexibly:

1. For each rule in `stack_list`, it follows the HTML path
2. It finds all elements matching each path segment
3. It retrieves the specified attribute (or text) from matching elements
4. This method is more robust to changes in HTML structure

```mermaid
sequenceDiagram
    participant User
    participant AutoScraper
    participant "_get_result_similar"
    participant "_get_result_with_stack"
    participant BeautifulSoup

    User->>AutoScraper: get_result_similar(url)
    AutoScraper->>BeautifulSoup: Parse HTML
    AutoScraper->>_get_result_similar: For each rule in stack_list
    _get_result_similar->>_get_result_with_stack: Apply rule
    _get_result_with_stack->>BeautifulSoup: Find matching elements
    _get_result_with_stack-->>_get_result_similar: Return matches
    _get_result_similar-->>AutoScraper: Return all results
    AutoScraper-->>User: Return processed results
```

Sources: [autoscraper/auto_scraper.py:469-543](), [autoscraper/auto_scraper.py:328-368]()

### Exact Matching (Strict)

The `get_result_exact` method applies rules more strictly:

1. It follows the exact index path specified in the rule
2. This is more precise but less tolerant of HTML changes
3. Useful when you need exact position-based extraction

```mermaid
sequenceDiagram
    participant User
    participant AutoScraper
    participant "_get_result_exact"
    participant "_get_result_with_stack_index_based"
    participant BeautifulSoup

    User->>AutoScraper: get_result_exact(url)
    AutoScraper->>BeautifulSoup: Parse HTML
    AutoScraper->>_get_result_exact: For each rule in stack_list
    _get_result_exact->>_get_result_with_stack_index_based: Apply rule
    _get_result_with_stack_index_based->>BeautifulSoup: Follow exact path with indices
    _get_result_with_stack_index_based-->>_get_result_exact: Return matches
    _get_result_exact-->>AutoScraper: Return all results
    AutoScraper-->>User: Return processed results
```

Sources: [autoscraper/auto_scraper.py:545-609](), [autoscraper/auto_scraper.py:370-402]()

## Rule Management

AutoScraper provides several methods for managing scraping rules:

### Saving and Loading Rules

Rules can be persistently stored and retrieved for future use:

```mermaid
flowchart LR
    A["AutoScraper instance"] -- "save()" --> B["JSON file"]
    B -- "load()" --> C["New/Existing AutoScraper instance"]
    
    subgraph "save method"
        D["Convert stack_list to JSON"]
        E["Write JSON to file"]
    end
    
    subgraph "load method"
        F["Read JSON from file"]
        G["Parse JSON"]
        H["Set stack_list from JSON"]
    end
    
    A --> D
    D --> E
    
    F --> G
    G --> H
    H --> C
```

Sources: [autoscraper/auto_scraper.py:54-94]()

### Adding and Removing Rules

Rules can be added to an existing `stack_list` using the `build` method with the `update` parameter set to `True`. Specific rules can be removed or kept using their stack IDs:

- `remove_rules([stack_id1, stack_id2, ...])`: Removes the specified rules
- `keep_rules([stack_id1, stack_id2, ...])`: Keeps only the specified rules

Sources: [autoscraper/auto_scraper.py:671-701]()

### Setting Rule Aliases

Rules can be given custom names (aliases) for easier reference and result grouping:

```python
# Example usage
scraper.set_rule_aliases({
    "rule_1234": "product_name",
    "rule_5678": "product_price"
})
```

This allows you to group results by their functional purpose rather than by rule ID.

Sources: [autoscraper/auto_scraper.py:703-719]()

## Rule Creation Parameters

When building rules using the `build` method, several parameters can customize the rule creation process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | str | None | URL to fetch HTML from |
| `wanted_list` | list | None | List of example data to build rules for |
| `wanted_dict` | dict | None | Dictionary mapping aliases to lists of example data |
| `html` | str | None | HTML string instead of URL |
| `update` | bool | False | Whether to add new rules to existing ones |
| `text_fuzz_ratio` | float | 1.0 | Fuzziness ratio for text matching (0.0-1.0) |

Sources: [autoscraper/auto_scraper.py:178-256]()

## Rule Application Parameters

When applying rules using `get_result_similar` or `get_result_exact`, several parameters control the extraction process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | str | None | URL to fetch HTML from |
| `html` | str | None | HTML string instead of URL |
| `grouped` | bool | False | Return results grouped by rule ID |
| `group_by_alias` | bool | False | Return results grouped by rule alias |
| `unique` | bool | None | Remove duplicate results |
| `attr_fuzz_ratio` | float | 1.0 | Fuzziness ratio for attribute matching (0.0-1.0) |
| `keep_blank` | bool | False | Include empty results |
| `keep_order` | bool | False | Maintain order as on the page |
| `contain_sibling_leaves` | bool | False | Include sibling elements (similar only) |

Sources: [autoscraper/auto_scraper.py:469-543](), [autoscraper/auto_scraper.py:545-609]()

## Example Rule Structure

Here's a simplified example of what a scraping rule looks like internally:

```
{
  "content": [
    ["html", {"class": "", "style": ""}, 0],
    ["body", {"class": "", "style": ""}, 0],
    ["div", {"class": "container", "style": ""}, 0],
    ["div", {"class": "product-item", "style": ""}],
    ["span", {"class": "price", "style": ""}]
  ],
  "wanted_attr": null,
  "is_full_url": false,
  "is_non_rec_text": false,
  "url": "",
  "hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "stack_id": "rule_A8f3",
  "alias": "product_price"
}
```

This rule would extract the text content from price spans within product items.

Sources: [autoscraper/auto_scraper.py:260-295]()

## Conclusion

Scraping Rules form the foundation of AutoScraper's ability to automatically extract data from web pages. They are:

1. Created automatically from examples using pattern recognition
2. Structured to represent HTML paths to target elements
3. Applied flexibly or strictly depending on requirements
4. Manageable through saving, loading, and selective retention
5. Customizable with aliases and various extraction parameters

Understanding how rules work is essential for effectively using AutoScraper and troubleshooting extraction issues.

---

# Page: Stack Structure

# Stack Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



## Purpose and Scope

This document explains the Stack Structure used in AutoScraper - a fundamental data structure that represents HTML element paths and extraction rules. A stack in AutoScraper is not a traditional stack data structure but rather a specialized dictionary that encodes how to navigate the HTML DOM tree to reach specific elements. Understanding stack structures is essential for working with AutoScraper's rule system. For information about how these stacks are used as scraping rules, see [Scraping Rules](#3.1).

Sources: [autoscraper/auto_scraper.py:258-295]()

## Stack Structure Overview

A stack in AutoScraper represents a path through the HTML document tree to locate specific content elements. Each stack is implemented as a Python dictionary containing information about HTML tag hierarchy, attributes to extract, and metadata for identification and content processing.

```mermaid
graph TD
    subgraph "Stack Dictionary Structure"
        A["Stack"] --> B["content"]
        A --> C["wanted_attr"]
        A --> D["is_full_url"]
        A --> E["is_non_rec_text"]
        A --> F["url"]
        A --> G["hash"]
        A --> H["stack_id"]
        A --> I["alias"]
        
        B --> J["List of Tag Items"]
        J --> K["Tag Item: name, attributes, index"]
    end
```

Sources: [autoscraper/auto_scraper.py:286-295](), [autoscraper/auto_scraper.py:258-295]()

## Core Components of a Stack

### Content Field

The `content` field is the heart of the stack structure. It contains an ordered list representing the HTML element hierarchy needed to locate a target element, starting from the root and traversing to the target.

Each item in the content list is a tuple containing:
1. HTML tag name
2. Key HTML attributes (class, style)
3. Index position among siblings (except for the target element)

```mermaid
classDiagram
    class TagItem {
        name: String
        attributes: Dictionary
        index: Integer (optional)
    }
    
    class ContentList {
        List~TagItem~
    }
    
    ContentList "1" --> "many" TagItem
```

Sources: [autoscraper/auto_scraper.py:260-282]()

### Metadata Fields

Stacks contain important metadata fields that control how content is extracted:

| Field | Type | Purpose |
|-------|------|---------|
| `wanted_attr` | string or None | Specifies which attribute to extract, or None for text content |
| `is_full_url` | boolean | If True, the extracted attribute will be joined with the base URL |
| `is_non_rec_text` | boolean | If True, uses non-recursive text extraction (excludes text from child elements) |
| `url` | string | Base URL for full URL resolution (only used if `is_full_url` is True) |

Sources: [autoscraper/auto_scraper.py:286-293]()

### Identifier Fields

Each stack has fields that uniquely identify it and provide metadata for management:

| Field | Type | Purpose |
|-------|------|---------|
| `hash` | string | SHA-256 hash of the stack for identification |
| `stack_id` | string | Human-readable rule identifier (e.g., "rule_ab12") |
| `alias` | string | Optional user-defined name for grouping related rules |

Sources: [autoscraper/auto_scraper.py:293-295](), [autoscraper/auto_scraper.py:717-719]()

## Stack Creation Process

Stacks are built through the `_build_stack` class method in AutoScraper. The process follows these steps:

```mermaid
flowchart TD
    A["Start with target element"] --> B["Add target element to content"]
    B --> C["Find parent element"]
    C --> D{"Is parent null?"}
    D -- "Yes" --> H["Add metadata and IDs"]
    D -- "No" --> E["Find target among siblings"]
    E --> F["Record parent and index in content"]
    F --> G["Move up to next parent"]
    G --> C
    H --> I["Return completed stack"]
```

The stack building process walks up the DOM tree, starting from a target element that contains the desired data. For each parent, it records the tag name, attributes, and the index position of the child among its siblings. This creates a top-down path to locate the same element in similar HTML structures.

Sources: [autoscraper/auto_scraper.py:258-295]()

## Internal Representation

When a stack is created, the content field is populated with a list that looks like:

```
content = [
    (parent_tag_name, parent_attributes, child_index),
    (child_tag_name, child_attributes, grandchild_index),
    ...
    (target_tag_name, target_attributes)
]
```

The last tuple in the list doesn't include an index because it represents the target element itself. The indices in other tuples indicate which child to select when multiple children have the same tag name and attributes.

Sources: [autoscraper/auto_scraper.py:258-276]()

## Data Extraction Using Stacks

AutoScraper uses stacks to extract data through two main methods:

1. `_get_result_with_stack`: For similar matching (more flexible)
2. `_get_result_with_stack_index_based`: For exact matching (more precise)

```mermaid
flowchart TD
    A["Begin with HTML soup"] --> B["Initialize parent list with soup"]
    B --> C["For each level in stack content"]
    C --> D["Find all matching children for current parents"]
    D --> E["Update parents list with found children"]
    E --> F{"Last level?"}
    F -- "No" --> C
    F -- "Yes" --> G["Extract data using wanted_attr"]
    G --> H["Return extracted data as ResultItems"]
```

When extracting data, AutoScraper follows the path defined in the stack's content field, traversing from the HTML root to the target elements. The extraction method then uses the `wanted_attr` field to determine what data to extract (text content or a specific attribute).

Sources: [autoscraper/auto_scraper.py:327-402]()

## Stack Collections and Management

Stacks are collected in the `stack_list` attribute of the AutoScraper class. This list represents all the learned rules for extracting data. AutoScraper provides methods to manage these rules:

| Method | Purpose |
|--------|---------|
| `save` | Serializes stack_list to a JSON file |
| `load` | Loads stack_list from a JSON file |
| `remove_rules` | Removes specific rules from stack_list |
| `keep_rules` | Keeps only specified rules, removing others |
| `set_rule_aliases` | Assigns aliases to specific rules |

Sources: [autoscraper/auto_scraper.py:54-70](), [autoscraper/auto_scraper.py:671-719]()

## Stack Creation Example

The following diagram illustrates how a stack gets created for a specific HTML element:

```mermaid
graph TD
    subgraph "HTML Structure"
        HTML["html"] --> BODY["body"]
        BODY --> DIV1["div.container"]
        DIV1 --> DIV2["div.row"]
        DIV2 --> DIV3["div.col"]
        DIV3 --> SPAN["span.price"]
    end
    
    subgraph "Resulting Stack"
        STACK["Stack Dictionary"] --> CONTENT["content = [
            ('body', {}, 0),
            ('div', {'class': 'container'}, 0),
            ('div', {'class': 'row'}, 0),
            ('div', {'class': 'col'}, 0),
            ('span', {'class': 'price'})
        ]"]
        STACK --> ATTR["wanted_attr = None"]
        STACK --> OTHER["Other metadata..."]
    end
```

The stack represents a path from the root of the document to the target element. Each step records the tag name, relevant attributes, and the index position to navigate when multiple elements match the same criteria.

Sources: [autoscraper/auto_scraper.py:258-295]()

## Practical Application

In practice, the stack structure enables AutoScraper to:

1. Learn rules by example - creating stacks for elements containing desired data
2. Apply these rules to similar HTML structures - following the stored paths
3. Extract consistent data - using the specified attributes or text content
4. Manage and refine extraction rules - through stack manipulation

This structure is what allows AutoScraper to work without requiring explicit XPath or CSS selectors, making it more accessible for users without detailed HTML knowledge.

Sources: [autoscraper/auto_scraper.py:177-256](), [autoscraper/auto_scraper.py:469-669]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



This document provides a comprehensive guide on how to use AutoScraper to extract data from websites. It covers everything from basic usage to advanced techniques for customizing the scraping process. For details about the underlying architecture, see [Internal Architecture](#6).

## 1. Overview of AutoScraper Usage

AutoScraper follows a simple yet powerful workflow: 

1. Create an instance
2. Build a model by providing examples of the data you want to extract
3. Use the model to extract similar data from the same or other pages
4. Optionally save the model for later use

```mermaid
graph TD
    A["Initialize AutoScraper"] --> B["Build model with examples"]
    B --> C["Extract data from websites"]
    C --> D["Save model (optional)"]
    
    E["Load saved model"] --> C
```

Sources: [autoscraper/auto_scraper.py:46-51](), [README.md:28-42]()

## 2. Creating and Building Models

### 2.1 Basic Model Building

The core function of AutoScraper is to learn extraction rules from examples. You provide a URL and a list of texts that you want to extract, and AutoScraper identifies patterns to find similar content.

```python
from autoscraper import AutoScraper

# Initialize
scraper = AutoScraper()

# Provide URL and examples of data to extract
url = 'https://stackoverflow.com/questions/2081586/web-scraping-with-python'
wanted_list = ["What are metaclasses in Python?"]

# Build the model
result = scraper.build(url, wanted_list)
```

Sources: [README.md:34-45](), [autoscraper/auto_scraper.py:178-256]()

### 2.2 Advanced Model Building

The `build()` method offers several options for customization:

```mermaid
classDiagram
    class "build()" {
        +url: str
        +wanted_list: list
        +wanted_dict: dict
        +html: str
        +request_args: dict
        +update: bool
        +text_fuzz_ratio: float
        +returns: List of extracted results
    }
```

Sources: [autoscraper/auto_scraper.py:178-256]()

#### 2.2.1 Using HTML Content Instead of URL

You can pass HTML content directly instead of a URL:

```python
html_content = '<html>...</html>'
result = scraper.build(html=html_content, wanted_list=wanted_list)
```

Sources: [autoscraper/auto_scraper.py:192-207](), [README.md:80-81]()

#### 2.2.2 Using Aliases with Wanted Dictionary

Instead of a simple list, you can provide a dictionary with aliases:

```python
wanted_dict = {
    "titles": ["What are metaclasses in Python?"],
    "urls": ["https://stackoverflow.com/questions/100003/what-are-metaclasses-in-python"]
}
result = scraper.build(url=url, wanted_dict=wanted_dict)
```

Sources: [autoscraper/auto_scraper.py:234-250]()

#### 2.2.3 Request Customization

You can pass additional parameters to the underlying `requests` call:

```python
proxies = {
    "http": 'http://127.0.0.1:8001',
    "https": 'https://127.0.0.1:8001',
}
headers = {'User-Agent': 'Custom User Agent'}

request_args = {
    'proxies': proxies,
    'headers': headers,
    'timeout': 10
}

result = scraper.build(url=url, wanted_list=wanted_list, request_args=request_args)
```

Sources: [README.md:86-94](), [autoscraper/auto_scraper.py:96-111]()

## 3. Extracting Data Using Built Models

AutoScraper provides three main methods for extracting data:

```mermaid
flowchart TD
    A["get_result()"] --> B["get_result_similar()"]
    A --> C["get_result_exact()"]
    
    B --> D["Flexible matching:\nFinds similar elements"]
    C --> E["Exact matching:\nFollows stricter structural paths"]
```

Sources: [autoscraper/auto_scraper.py:469-669]()

### 3.1 Getting Similar Results

The `get_result_similar()` method applies built rules with some flexibility to accommodate minor HTML structure changes:

```python
# Extract similar data from a new page
results = scraper.get_result_similar('https://stackoverflow.com/questions/606191/convert-bytes-to-a-string')
```

Sources: [README.md:62-65](), [autoscraper/auto_scraper.py:469-543]()

### 3.2 Getting Exact Results

The `get_result_exact()` method follows the exact structure learned during model building:

```python
# Extract data using exact matching
results = scraper.get_result_exact('https://finance.yahoo.com/quote/MSFT/')
```

Sources: [README.md:97-101](), [autoscraper/auto_scraper.py:545-609]()

### 3.3 Getting Both Similar and Exact Results

The `get_result()` method returns both similar and exact matches:

```python
similar_results, exact_results = scraper.get_result('https://finance.yahoo.com/quote/AAPL/')
```

Sources: [autoscraper/auto_scraper.py:611-669]()

### 3.4 Result Organization Options

All extraction methods support various organization options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `grouped` | bool | False | Returns results grouped by rule ID |
| `group_by_alias` | bool | False | Returns results grouped by rule alias |
| `unique` | bool | Varies | Removes duplicates from results |
| `attr_fuzz_ratio` | float | 1.0 | Fuzziness ratio for matching HTML attributes |
| `keep_order` | bool | False | Maintains the order of elements as they appear |

```python
# Group results by the rule aliases
results = scraper.get_result_similar(
    'https://github.com/alirezamika/autoscraper',
    grouped=False,
    group_by_alias=True
)
# Results: {'titles': [...], 'stars': [...], 'issues_url': [...]}
```

Sources: [autoscraper/auto_scraper.py:487-526](), [autoscraper/auto_scraper.py:573-594]()

## 4. Saving and Loading Models

AutoScraper allows you to save and load models for reuse:

```mermaid
sequenceDiagram
    participant User
    participant AutoScraper
    participant "FileSystem"
    
    User->>AutoScraper: scraper.build(url, wanted_list)
    User->>AutoScraper: scraper.save("model.json")
    AutoScraper->>FileSystem: Save to model.json
    
    User->>AutoScraper: new_scraper = AutoScraper()
    User->>AutoScraper: new_scraper.load("model.json")
    AutoScraper->>FileSystem: Load from model.json
    User->>AutoScraper: new_scraper.get_result_similar(url)
```

### 4.1 Saving a Model

```python
# After building the model
scraper.save('stackoverflow-topics')
```

Sources: [README.md:126-127](), [autoscraper/auto_scraper.py:54-70]()

### 4.2 Loading a Model

```python
# Create a new scraper and load the saved model
new_scraper = AutoScraper()
new_scraper.load('stackoverflow-topics')

# Use the loaded model
results = new_scraper.get_result_similar('https://stackoverflow.com/questions/tagged/python')
```

Sources: [README.md:132-133](), [autoscraper/auto_scraper.py:72-94]()

## 5. Advanced Usage

### 5.1 Rule Management

AutoScraper provides methods to manage the rules that have been learned:

```mermaid
classDiagram
    class "AutoScraper" {
        +stack_list: list
        +remove_rules(rules)
        +keep_rules(rules)
        +set_rule_aliases(rule_aliases)
    }
```

Sources: [autoscraper/auto_scraper.py:671-719]()

#### 5.1.1 Removing Rules

You can remove specific rules from the model:

```python
# Remove specific rules by their IDs
scraper.remove_rules(['rule_1234', 'rule_5678'])
```

Sources: [autoscraper/auto_scraper.py:671-685]()

#### 5.1.2 Keeping Only Specific Rules

You can keep only specific rules and remove all others:

```python
# Keep only these rules
scraper.keep_rules(['rule_1234', 'rule_5678'])
```

Sources: [autoscraper/auto_scraper.py:687-701]()

#### 5.1.3 Setting Rule Aliases

You can assign meaningful names to rules for better organization:

```python
# Assign aliases to rules
rule_aliases = {
    'rule_1234': 'product_title',
    'rule_5678': 'product_price'
}
scraper.set_rule_aliases(rule_aliases)

# Now you can group results by these aliases
results = scraper.get_result_similar(url, group_by_alias=True)
# Results: {'product_title': [...], 'product_price': [...]}
```

Sources: [autoscraper/auto_scraper.py:703-719]()

### 5.2 Handling Dynamic Content

For websites with dynamic content that changes frequently:

1. Use a more relaxed `attr_fuzz_ratio` to accommodate minor changes:

```python
results = scraper.get_result_similar(url, attr_fuzz_ratio=0.8)
```

2. Regularly update your model with new examples:

```python
# Update existing model with new examples
scraper.build(url, new_wanted_list, update=True)
```

Sources: [autoscraper/auto_scraper.py:178-232](), [autoscraper/auto_scraper.py:512-513]()

### 5.3 Extracting Multiple Types of Data

To extract different types of data from a single page:

```python
# Scraping multiple types of data from GitHub repo page
url = 'https://github.com/alirezamika/autoscraper'
wanted_list = [
    'A Smart, Automatic, Fast and Lightweight Web Scraper for Python',  # Description
    '6.2k',  # Stars
    'https://github.com/alirezamika/autoscraper/issues'  # Issues URL
]

scraper.build(url, wanted_list)
results = scraper.get_result_exact(url)
# Results will be in the same order as the wanted_list
```

Sources: [README.md:105-116]()

## 6. Common Patterns and Best Practices

### 6.1 Data Selection Strategy

When building models, choose unique and stable text elements:

1. Prefer specific content over generic text (e.g., "What are metaclasses in Python?" vs "View")
2. Include enough examples to cover the pattern variations (2-3 examples is often sufficient)
3. Combine exact and similar matching for the most robust results

### 6.2 Error Handling

AutoScraper may return empty results if it can't find matches. Handle this gracefully:

```python
results = scraper.get_result_similar(url)
if not results:
    # Try with more flexible matching
    results = scraper.get_result_similar(url, attr_fuzz_ratio=0.7)
    if not results:
        # Log or handle the failure
        print("Failed to extract data from:", url)
```

### 6.3 Performance Optimization

For large-scale scraping:

1. Save and load models rather than rebuilding them for each session
2. Use `unique=True` to avoid processing duplicate results
3. Use exact matching (`get_result_exact()`) when possible as it's typically faster

Sources: [autoscraper/auto_scraper.py:446-467]()

## 7. Complete Usage Examples

### 7.1 Scraping Product Information from E-commerce Site

```python
from autoscraper import AutoScraper

# Initialize
scraper = AutoScraper()

# Build model
url = 'https://example-shop.com/products/123'
wanted_dict = {
    'title': ['Example Product Name'],
    'price': ['$99.99'],
    'rating': ['4.5 out of 5 stars']
}

scraper.build(url, wanted_dict=wanted_dict)

# Extract from other product pages
other_product_url = 'https://example-shop.com/products/456'
results = scraper.get_result_similar(other_product_url, group_by_alias=True)

# Save for later use
scraper.save('product-scraper.json')
```

### 7.2 Extracting Articles from News Site

```python
from autoscraper import AutoScraper

# Initialize and build
scraper = AutoScraper()
url = 'https://example-news.com/technology'
wanted_list = ['Example headline about technology']

scraper.build(url, wanted_list)

# Extract headlines from different categories
tech_headlines = scraper.get_result_similar('https://example-news.com/technology')
business_headlines = scraper.get_result_similar('https://example-news.com/business')

# All results
print("Technology headlines:", tech_headlines)
print("Business headlines:", business_headlines)
```

Sources: [README.md:30-61]()

---

# Page: Building Models

# Building Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



This document explains how to create scraping models in AutoScraper. Building a model is the process of teaching AutoScraper to identify and extract specific data patterns from web pages based on example data you provide. For information about extracting data using built models, see [Extracting Data](#4.2); for saving and loading models, see [Saving and Loading Models](#4.3).

## Overview of the Model Building Process

AutoScraper's model building process works by analyzing HTML structure to find patterns that match your example data. When you provide sample data (text, URLs, or attribute values) that you want to extract, AutoScraper identifies the HTML elements containing that data and creates rules (stacks) that describe how to find similar data in other pages with the same structure.

```mermaid
flowchart TD
    A["Initialize AutoScraper"] --> B["Provide URL/HTML"]
    B --> C["Specify wanted data examples"]
    C --> D["Call build() method"]
    D --> E["HTML fetching & parsing"]
    E --> F["Pattern identification"]
    F --> G["Rule generation"]
    G --> H["Return similar results"]
    H --> I["Optional: Save model"]

    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
    style H stroke-width:1px
    style I stroke-width:1px
```

Sources: [autoscraper/auto_scraper.py:178-256](), [README.md:35-45]()

## The `build()` Method

The core of model building is the `build()` method of the `AutoScraper` class. This method analyzes the HTML structure of a webpage and generates scraping rules based on your provided examples.

### Signature and Parameters

```
build(url=None, wanted_list=None, wanted_dict=None, html=None, request_args=None, update=False, text_fuzz_ratio=1.0)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `url` | str | URL of the target web page (optional if html is provided) |
| `wanted_list` | list | List of example data items to scrape (text, URLs, attributes) |
| `wanted_dict` | dict | Dictionary with aliases as keys and lists of example data as values |
| `html` | str | HTML content of the page (optional if URL is provided) |
| `request_args` | dict | Additional parameters for requests (e.g., proxies, headers) |
| `update` | bool | If True, adds new rules to existing ones; otherwise replaces them |
| `text_fuzz_ratio` | float | The fuzziness ratio (0-1) for matching wanted content |

Sources: [autoscraper/auto_scraper.py:178-187](), [autoscraper/auto_scraper.py:188-222]()

### How Rules Are Generated

```mermaid
flowchart TD
    A["build() called"] --> B["Fetch & parse HTML"]
    B --> C["Process wanted items"]
    C --> D["For each wanted item"]
    D --> E["Find HTML elements containing the item"]
    E --> F["For each matching element"]
    F --> G["Build stack (HTML path)"]
    G --> H["Store in stack_list"]
    H --> I["Return matched results"]
    
    subgraph "Stack Creation Detail"
        G1["Analyze element"] --> G2["Get element attributes"]
        G2 --> G3["Find parent elements"]
        G3 --> G4["Calculate element indices"]
        G4 --> G5["Create stack dictionary"]
        G5 --> G6["Generate unique hash & ID"]
    end
    
    G -.-> G1
    G6 -.-> H
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
    style H stroke-width:1px
    style I stroke-width:1px
```

Sources: [autoscraper/auto_scraper.py:226-256](), [autoscraper/auto_scraper.py:258-295]()

## Basic Model Building

The simplest way to build a model is to provide a URL and a list of example data items that you want to scrape.

### Example: Scraping Post Titles

```python
from autoscraper import AutoScraper

url = 'https://stackoverflow.com/questions/2081586/web-scraping-with-python'
wanted_list = ["What are metaclasses in Python?"]

scraper = AutoScraper()
result = scraper.build(url, wanted_list)
print(result)
```

In this example:

1. We initialize an `AutoScraper` instance
2. We provide a Stack Overflow URL and a sample question title we want to match
3. The `build()` method analyzes the page and returns similar elements (other question titles)
4. The `scraper` object now contains rules (in `stack_list`) that can be used to extract similar data from other pages

Sources: [README.md:34-46](), [autoscraper/auto_scraper.py:178-256]()

### Stack Structure

When `build()` is called, it creates a list of "stacks" (rules) that define how to locate elements similar to your examples. Each stack contains:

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
        name: String
        attributes: Dict
        index: Integer
    }
    
    Stack "1" --> "*" ContentItem : contains
```

Sources: [autoscraper/auto_scraper.py:258-295]()

## Advanced Model Building

### Using Aliases with `wanted_dict`

Instead of using a simple list, you can use a dictionary to assign aliases to different types of data you want to extract:

```python
url = 'https://github.com/alirezamika/autoscraper'
wanted_dict = {
    'title': ['A Smart, Automatic, Fast and Lightweight Web Scraper for Python'],
    'stars': ['6.2k'],
    'issues_url': ['https://github.com/alirezamika/autoscraper/issues']
}

scraper = AutoScraper()
scraper.build(url, wanted_dict=wanted_dict)
```

This makes it easier to retrieve different types of data separately when using the model later.

Sources: [autoscraper/auto_scraper.py:234-250](), [README.md:106-116]()

### Using Custom Request Arguments

You can customize the HTTP request by providing additional arguments through the `request_args` parameter:

```python
proxies = {
    "http": 'http://127.0.0.1:8001',
    "https": 'https://127.0.0.1:8001',
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

scraper.build(url, wanted_list, request_args={'proxies': proxies, 'headers': headers})
```

Sources: [README.md:86-95](), [autoscraper/auto_scraper.py:96-111]()

### Updating Existing Models

By default, calling `build()` replaces any existing rules. If you want to add new rules to an existing model, set `update=True`:

```python
# First build with initial examples
scraper.build(url, ['Example 1', 'Example 2'])

# Add more rules without discarding existing ones
scraper.build(url, ['Example 3', 'Example 4'], update=True)
```

Sources: [autoscraper/auto_scraper.py:231-232]()

## How AutoScraper Identifies Matching Elements

When you provide example data, AutoScraper searches the HTML for elements containing that data and analyzes the structure.

```mermaid
flowchart TD
    A["HTML Document"] --> B["Parse with BeautifulSoup"]
    B --> C["Find all children elements"]
    C --> D["Filter elements containing wanted text"]
    
    subgraph "Text Matching Strategies"
        D1["Direct text content match"]
        D2["Non-recursive text match"]
        D3["Attribute value match"]
        D4["URL attribute match"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    
    D1 --> E["Build element stack"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["Calculate element path"]
    F --> G["Create rule"]
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
```

Sources: [autoscraper/auto_scraper.py:137-168](), [autoscraper/auto_scraper.py:171-176]()

## Best Practices for Model Building

### Choosing Good Example Data

1. **Be specific**: Choose unique, identifiable examples that clearly represent what you want to extract
2. **Include multiple examples**: Providing multiple examples helps AutoScraper learn more robust patterns
3. **Consider structure**: Examples should have the same HTML structure as other items you want to extract

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| **Too many results** | Use more specific examples or filter results afterward |
| **Missing results** | Try using multiple diverse examples or adjust `text_fuzz_ratio` |
| **Wrong element extraction** | Provide clearer examples or use specific aliases via `wanted_dict` |
| **Dynamic content issues** | Ensure your page is fully loaded before scraping; consider using a browser automation tool first |

### Using Appropriate Fuzziness

The `text_fuzz_ratio` parameter (default=1.0) controls how strictly AutoScraper matches text:

- `1.0`: Exact matching only
- Lower values (e.g., `0.9`): Allow for slight variations in text

For sites with minor text variations, reducing this value can help capture more similar items.

Sources: [autoscraper/auto_scraper.py:188-222]()

## Relationship Between Code and Scraping Model

AutoScraper's model building connects your example data with the HTML structure and creates rules:

```mermaid
flowchart TD
    A["User Example Data"] --> B["build() Method"]
    C["HTML Document"] --> B
    
    B --> D["HTML Parser"]
    D --> E["Element Finder"]
    E --> F["Stack Builder"]
    F --> G["stack_list"]
    
    subgraph "Code Components"
        B1["AutoScraper.build()"]
        D1["_get_soup()"]
        E1["_get_children()"]
        E2["_child_has_text()"]
        F1["_build_stack()"]
        F2["_get_result_for_child()"]
        G1["AutoScraper.stack_list"]
    end
    
    B -.-> B1
    D -.-> D1
    E -.-> E1
    E -.-> E2
    F -.-> F1
    F -.-> F2
    G -.-> G1
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
```

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:114-133](), [autoscraper/auto_scraper.py:171-176](), [autoscraper/auto_scraper.py:258-295]()

## Summary

Building models in AutoScraper involves providing example data that you want to extract and letting the library automatically learn the rules to find similar data. The key steps are:

1. Initialize an `AutoScraper` instance
2. Call the `build()` method with a URL and examples
3. The library generates rules based on your examples
4. These rules can be used to extract similar data from other pages or saved for later use

Once you've built a model, you can proceed to [Extracting Data](#4.2) or [Saving and Loading Models](#4.3) to learn how to use and persist your model.

---

# Page: Extracting Data

# Extracting Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



This document explains how to extract data using AutoScraper after you have built a scraping model. For information about creating scraping models, see [Building Models](#4.1). For information about saving and loading models, see [Saving and Loading Models](#4.3).

## Overview of Data Extraction Methods

AutoScraper provides three primary methods for extracting data from web pages using previously built models:

1. `get_result_similar()` - Extracts data using fuzzy matching that's more flexible but less precise
2. `get_result_exact()` - Extracts data using strict position-based matching for high precision
3. `get_result()` - Combines both methods, returning both similar and exact results

```mermaid
flowchart TD
    A["Input: URL or HTML"] --> B["AutoScraper Instance with Rules"]
    B --> C1["get_result_similar()"]
    B --> C2["get_result_exact()"]
    B --> C3["get_result()"]
    C1 --> D1["Flexible Pattern Matching"]
    C2 --> D2["Strict Position Matching"]
    C3 --> D1
    C3 --> D2
    D1 --> E["Output Results"]
    D2 --> E
```

Sources: [autoscraper/auto_scraper.py:469-669]()

## Basic Data Extraction

After building a model with the `build()` method, you can immediately extract data from the same or other pages that have similar structure.

### Using get_result_similar()

The `get_result_similar()` method is best for extracting data that may have slight variations in structure or position. It's more flexible and can find elements even if the page structure has slightly changed.

```python
# Extract similar elements from a new page
results = scraper.get_result_similar('https://example.com/new-page')

# Or from HTML content
results = scraper.get_result_similar(html=html_content)
```

Sources: [autoscraper/auto_scraper.py:469-543]()

### Using get_result_exact()

The `get_result_exact()` method provides precise extraction based on the exact positions of elements in the HTML structure. This is useful when you need to extract specific elements with high precision.

```python
# Extract exact matched elements from a new page
results = scraper.get_result_exact('https://example.com/new-page')
```

Sources: [autoscraper/auto_scraper.py:545-609]()

### Using get_result()

The `get_result()` method combines both similar and exact extraction methods, giving you both sets of results.

```python
# Get both similar and exact results
similar_results, exact_results = scraper.get_result('https://example.com/new-page')
```

Sources: [autoscraper/auto_scraper.py:611-669]()

## Extraction Parameters

All extraction methods share common parameters that allow you to customize how data is retrieved and processed.

```mermaid
classDiagram
    class "Extraction Parameters" {
        +url: str
        +html: str
        +request_args: dict
        +grouped: bool
        +group_by_alias: bool
        +unique: bool
        +attr_fuzz_ratio: float
    }
    class "get_result_similar() Additional" {
        +keep_blank: bool
        +keep_order: bool
        +contain_sibling_leaves: bool
    }
    class "get_result_exact() Additional" {
        +keep_blank: bool
    }
    
    "Extraction Parameters" <|-- "get_result_similar() Additional"
    "Extraction Parameters" <|-- "get_result_exact() Additional"
```

Sources: [autoscraper/auto_scraper.py:469-609]()

### Common Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | str | None | URL of the target web page |
| `html` | str | None | HTML content instead of URL |
| `request_args` | dict | None | Additional request parameters (proxies, headers) |
| `grouped` | bool | False | Return results grouped by rule ID |
| `group_by_alias` | bool | False | Return results grouped by rule alias |
| `unique` | bool | Depends | Remove duplicates from results |
| `attr_fuzz_ratio` | float | 1.0 | Fuzziness ratio for matching HTML attributes (0.0-1.0) |

Sources: [autoscraper/auto_scraper.py:469-656]()

### Special Parameters for get_result_similar()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `keep_blank` | bool | False | Include empty strings in results |
| `keep_order` | bool | False | Order results as they appear on the page |
| `contain_sibling_leaves` | bool | False | Include sibling elements in results |

Sources: [autoscraper/auto_scraper.py:469-527]()

## Result Formats

The extraction methods can return results in different formats based on the parameters provided.

### Simple List Results

By default, all extraction methods return a simple list of extracted values:

```python
results = scraper.get_result_similar('https://example.com/page')
# Output: ['value1', 'value2', 'value3', ...]
```

Sources: [autoscraper/auto_scraper.py:446-457]()

### Grouped Results

Using `grouped=True` returns results organized by rule ID:

```python
results = scraper.get_result_similar('https://example.com/page', grouped=True)
# Output: {'rule_xxxx': ['value1', 'value2'], 'rule_yyyy': ['value3', 'value4'], ...}
```

Sources: [autoscraper/auto_scraper.py:459-467]()

### Aliased Results

Using `group_by_alias=True` returns results organized by rule aliases:

```python
results = scraper.get_result_similar('https://example.com/page', group_by_alias=True)
# Output: {'title': ['title1', 'title2'], 'price': ['$10', '$20'], ...}
```

Sources: [autoscraper/auto_scraper.py:459-467]()

```mermaid
flowchart TD
    A["Extraction Result"] --> B{"grouped or\ngroup_by_alias?"}
    B -->|"No"| C["Simple List\n['data1', 'data2', ...]"]
    B -->|"Yes"| D{"group_by_alias?"}
    D -->|"No"| E["Rule-based Dictionary\n{'rule_xxxx': ['data1'], ...}"]
    D -->|"Yes"| F["Alias-based Dictionary\n{'title': ['data1'], ...}"]
```

Sources: [autoscraper/auto_scraper.py:446-467]()

## The Extraction Process

Understanding how AutoScraper internally processes extraction requests can help you optimize your usage.

```mermaid
sequenceDiagram
    participant User
    participant "AutoScraper" as AS
    participant "_get_result_by_func()" as GRF
    participant "_get_soup()" as GS
    participant "_get_result_with_stack()" as GRWS
    participant "_get_result_with_stack_index_based()" as GRWSIB
    participant "_clean_result()" as CR

    User->>AS: get_result_similar(url, ...)
    AS->>GRF: _get_result_by_func()
    GRF->>GS: _get_soup()
    GS-->>GRF: BeautifulSoup object
    
    loop For each stack in stack_list
        GRF->>GRWS: _get_result_with_stack()
        GRWS-->>GRF: Results
    end
    
    GRF->>CR: _clean_result()
    CR-->>GRF: Cleaned results
    GRF-->>AS: Final results
    AS-->>User: Return results

    User->>AS: get_result_exact(url, ...)
    AS->>GRF: _get_result_by_func()
    GRF->>GS: _get_soup()
    GS-->>GRF: BeautifulSoup object
    
    loop For each stack in stack_list
        GRF->>GRWSIB: _get_result_with_stack_index_based()
        GRWSIB-->>GRF: Results
    end
    
    GRF->>CR: _clean_result()
    CR-->>GRF: Cleaned results
    GRF-->>AS: Final results
    AS-->>User: Return results
```

Sources: [autoscraper/auto_scraper.py:404-467]()

## Similar vs. Exact Extraction: How They Work

### Similar Extraction Mechanism

The `get_result_similar()` method uses the `_get_result_with_stack()` function to traverse the HTML tree using the rules learned during model building. It works by:

1. Finding all matching elements based on tag names and attributes
2. Traversing the HTML tree following the path stored in the stack
3. Allowing fuzzy matching for attribute values when `attr_fuzz_ratio < 1.0`
4. Extracting the requested attribute or text content from matching elements

Sources: [autoscraper/auto_scraper.py:328-368]()

### Exact Extraction Mechanism

The `get_result_exact()` method uses the `_get_result_with_stack_index_based()` function which enforces strict position-based matching:

1. Follows the exact index of each element in the HTML tree
2. Requires elements to be at the same position as during model building
3. More precise but less tolerant to changes in the page structure

Sources: [autoscraper/auto_scraper.py:370-402]()

## Advanced Usage Examples

### Custom HTTP Request Parameters

You can customize requests with additional parameters like headers or proxies:

```python
proxies = {
    "http": 'http://127.0.0.1:8001',
    "https": 'https://127.0.0.1:8001',
}

headers = {
    "User-Agent": "Custom User Agent"
}

results = scraper.get_result_similar(
    'https://example.com/page',
    request_args={"proxies": proxies, "headers": headers}
)
```

Sources: [autoscraper/auto_scraper.py:46-49](), [autoscraper/auto_scraper.py:96-106]()

### Using Fuzzy Attribute Matching

For pages with slight variations in HTML attributes, you can use fuzzy matching:

```python
# Match attributes with 80% similarity
results = scraper.get_result_similar('https://example.com/page', attr_fuzz_ratio=0.8)
```

Sources: [autoscraper/auto_scraper.py:318-326]()

### Preserving Order of Elements

To maintain the original order of elements as they appear on the page:

```python
results = scraper.get_result_similar('https://example.com/page', keep_order=True)
```

Sources: [autoscraper/auto_scraper.py:452-454]()

## Data Extraction Workflow

This diagram shows the complete workflow for extracting data using AutoScraper:

```mermaid
flowchart TD
    A["Start"] --> B["Load AutoScraper with Rules\n(Built or Loaded Model)"]
    B --> C{"Choose Extraction Method"}
    
    C -->|"Flexible Matching"| D["get_result_similar()"]
    C -->|"Precise Matching"| E["get_result_exact()"]
    C -->|"Both Methods"| F["get_result()"]
    
    D --> G{"Configure Parameters"}
    E --> G
    F --> G
    
    G -->|"Simple List"| H1["unique=True\ngrouped=False\ngroup_by_alias=False"]
    G -->|"Rule-grouped Dict"| H2["grouped=True\ngroup_by_alias=False"]
    G -->|"Alias-grouped Dict"| H3["group_by_alias=True"]
    
    H1 --> I["Process HTML/URL"]
    H2 --> I
    H3 --> I
    
    I --> J["Apply Rules from stack_list"]
    J --> K["Clean and Format Results"]
    K --> L["Return Data to User"]
```

Sources: [autoscraper/auto_scraper.py:404-467](), [autoscraper/auto_scraper.py:469-669]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| No results returned | Check if the page structure has changed significantly; rebuild the model if needed |
| Different results from similar/exact | Use `get_result()` to compare both methods and choose the appropriate one |
| Too many duplicate results | Set `unique=True` to remove duplicates |
| Need to maintain specific order | Use `keep_order=True` with `get_result_similar()` |
| Results missing some values | Try `keep_blank=True` to include empty values |
| Inconsistent results | Try decreasing `attr_fuzz_ratio` for more flexibility or increasing for more precision |

Sources: [autoscraper/auto_scraper.py:469-669]()

## Summary

The data extraction capabilities of AutoScraper provide flexible options for scraping data from web pages with similar structures:

1. Use `get_result_similar()` when you need flexibility to handle minor changes in page structure
2. Use `get_result_exact()` when you need precision and the page structure is stable
3. Use `get_result()` when you want to compare both approaches
4. Configure parameters like `grouped`, `group_by_alias`, and `unique` to control result formatting
5. Use advanced options like `attr_fuzz_ratio` and `keep_order` to fine-tune extraction behavior

For more advanced usage of AutoScraper, see [Advanced Usage](#4.4).

Sources: [autoscraper/auto_scraper.py:469-669]()

---

# Page: Saving and Loading Models

# Saving and Loading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



This page documents the model persistence functionality in AutoScraper, which allows you to save scraping rules to disk and reload them later. For information about how to build models, see [Building Models](#4.1), and for information about using models to extract data, see [Extracting Data](#4.2).

## Overview

AutoScraper allows you to save the scraping rules (often referred to as "models") learned during the `build()` process to a file and load them back later. This enables you to:

1. Reuse scraping rules without having to rebuild them each time
2. Share models between different applications
3. Version control your scraping models
4. Deploy models in production environments

Sources: [autoscraper/auto_scraper.py:54-94](), [README.md:121-134]()

## Model Persistence Workflow

```mermaid
flowchart LR
    subgraph "Build Phase"
        A["build(url, wanted_list)"] --> B["Learned Rules in stack_list"]
    end
    
    subgraph "Persistence"
        B --> |"save(file_path)"| C["JSON File"]
        C --> |"load(file_path)"| D["Restored stack_list"]
    end
    
    subgraph "Usage Phase"
        D --> E["get_result_similar()"]
        D --> F["get_result_exact()"]
    end
```

Sources: [autoscraper/auto_scraper.py:54-94](), [README.md:121-134]()

## What Gets Saved

When you save an AutoScraper model, you're saving the `stack_list` attribute, which contains all the learned scraping rules. Each rule (or "stack") in the list contains information about:

- The HTML path to reach target elements
- Which attributes to extract
- Additional metadata for matching

```mermaid
classDiagram
    class "AutoScraper" {
        +stack_list
        +save(file_path)
        +load(file_path)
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
    
    class "Content Item" {
        +tag_name
        +attributes
        +index
    }
    
    "AutoScraper" o-- "Stack" : contains many
    "Stack" o-- "Content Item" : contains many
```

Sources: [autoscraper/auto_scraper.py:51-52](), [autoscraper/auto_scraper.py:286-295]()

## Saving Models

To save a model, use the `save()` method of the `AutoScraper` class. This method serializes the `stack_list` into JSON format and saves it to the specified file path.

### Method Signature

```
save(file_path)
```

- `file_path`: String path where the model will be saved

### Example Usage

```python
from autoscraper import AutoScraper

# Create and build the scraper
scraper = AutoScraper()
scraper.build('https://example.com', ['example text to scrape'])

# Save the model
scraper.save('my_scraper_model.json')
```

Sources: [autoscraper/auto_scraper.py:54-70](), [README.md:126-128]()

## Loading Models

To load a previously saved model, use the `load()` method of the `AutoScraper` class. This method reads the JSON file and populates the `stack_list` with the saved rules.

### Method Signature

```
load(file_path)
```

- `file_path`: String path of the saved model file

### Example Usage

```python
from autoscraper import AutoScraper

# Initialize a new scraper
scraper = AutoScraper()

# Load the saved model
scraper.load('my_scraper_model.json')

# Use the loaded model
results = scraper.get_result_similar('https://example.com/new-page')
```

Sources: [autoscraper/auto_scraper.py:72-94](), [README.md:132-134]()

## Implementation Details

### Save Method Implementation

The `save()` method:
1. Creates a dictionary with `stack_list` as a key
2. Opens the specified file path in write mode
3. Dumps the dictionary as JSON to the file

The implementation is simple and straightforward:

```python
def save(self, file_path):
    data = dict(stack_list=self.stack_list)
    with open(file_path, "w") as f:
        json.dump(data, f)
```

Sources: [autoscraper/auto_scraper.py:54-70]()

### Load Method Implementation

The `load()` method:
1. Opens the specified file in read mode
2. Loads the JSON data from the file
3. Handles backward compatibility for older saved models
4. Sets the `stack_list` attribute with the loaded data

```python
def load(self, file_path):
    with open(file_path, "r") as f:
        data = json.load(f)

    # for backward compatibility
    if isinstance(data, list):
        self.stack_list = data
        return

    self.stack_list = data["stack_list"]
```

Sources: [autoscraper/auto_scraper.py:72-94]()

## Serialization Format

The model is saved as a JSON file with the following structure:

```json
{
  "stack_list": [
    {
      "content": [
        ["tag_name", {"class": "...", "style": "..."}, index],
        ...
      ],
      "wanted_attr": "attribute_name",
      "is_full_url": false,
      "is_non_rec_text": false,
      "url": "source_url",
      "hash": "unique_hash",
      "stack_id": "rule_xxxx",
      "alias": "optional_alias"
    },
    ...
  ]
}
```

Sources: [autoscraper/auto_scraper.py:286-295](), [autoscraper/auto_scraper.py:68-70]()

## Backward Compatibility

The `load()` method includes handling for backward compatibility. In older versions of AutoScraper, the saved data was just the `stack_list` array directly, not wrapped in a dictionary. The current implementation checks if the loaded data is a list (older format) or a dictionary (newer format) and handles it accordingly.

Sources: [autoscraper/auto_scraper.py:90-94]()

## Best Practices

### File Naming

- Use descriptive names that indicate what the model is for: `amazon_product_scraper.json`
- Include version information if iterating on models: `stack_overflow_topics_v2.json`

### Storage Location

- Consider storing models in a specific directory such as `models/` or `scrapers/`
- In production environments, consider using a central storage location accessible by all instances

### Error Handling

It's good practice to implement error handling when saving and loading models:

```python
try:
    scraper.load('my_model.json')
except FileNotFoundError:
    # Handle file not found
    print("Model file not found, building new model...")
    scraper.build(url, wanted_list)
    scraper.save('my_model.json')
except json.JSONDecodeError:
    # Handle corrupt file
    print("Model file is corrupted, building new model...")
    scraper.build(url, wanted_list)
    scraper.save('my_model.json')
```

Sources: [autoscraper/auto_scraper.py:54-94]()

## Complete Usage Example

Here's a complete example demonstrating the build-save-load-use workflow:

```python
from autoscraper import AutoScraper

# Initial setup and training
url = 'https://github.com/alirezamika/autoscraper'
wanted_list = [
    'A Smart, Automatic, Fast and Lightweight Web Scraper for Python',
    '6.2k',
    'https://github.com/alirezamika/autoscraper/issues'
]

# Create and train the scraper
scraper = AutoScraper()
results = scraper.build(url, wanted_list)
print("Initial results:", results)

# Save the model
scraper.save('github_repo_scraper.json')
print("Model saved.")

# In a different session or application:
new_scraper = AutoScraper()
new_scraper.load('github_repo_scraper.json')
print("Model loaded.")

# Use the loaded model on a different repository
new_url = 'https://github.com/psf/requests'
scraped_data = new_scraper.get_result_similar(new_url)
print("Scraped data from new URL:", scraped_data)
```

Sources: [README.md:107-134]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



This page covers the advanced features and customization options of AutoScraper that go beyond basic scraping. It explores rule management, advanced extraction techniques, result processing, and request customization. For basic usage patterns, see [Building Models](#4.1) and [Extracting Data](#4.2).

## Rule Management

After building a model, AutoScraper creates a set of rules (called "stacks") that describe how to find and extract data from web pages. Advanced users can manage these rules to improve scraping performance and accuracy.

### Rule Structure

Each rule in AutoScraper's `stack_list` contains the following key components:

```mermaid
graph TD
    Stack["Stack (Rule)"] --> Content["content: HTML path"]
    Stack --> WantedAttr["wanted_attr: Attribute to extract"]
    Stack --> IsFullUrl["is_full_url: Boolean"]
    Stack --> IsNonRecText["is_non_rec_text: Boolean"]
    Stack --> URL["url: Source URL"]
    Stack --> Hash["hash: Unique hash"]
    Stack --> StackId["stack_id: Rule identifier (e.g., rule_1a2b)"]
    Stack --> Alias["alias: User-defined name"]
    
    Content --> TagPath["List of tag items:"]
    TagPath --> TagItem["Tag item: {name, attributes, index}"]
```

Sources: [autoscraper/auto_scraper.py:258-295]()

### Filtering Rules

You can keep only specific rules or remove unwanted rules to improve precision:

```python
# Remove specific rules by their IDs
scraper.remove_rules(['rule_1a2b', 'rule_3c4d'])

# Keep only specific rules, removing all others
scraper.keep_rules(['rule_5e6f', 'rule_7g8h'])
```

Sources: [autoscraper/auto_scraper.py:671-701]()

### Rule Aliases

Rules can be given aliases for easier reference and organization:

```python
# Assign aliases to rules
scraper.set_rule_aliases({
    'rule_1a2b': 'product_name',
    'rule_3c4d': 'price',
    'rule_5e6f': 'description'
})
```

This is particularly useful when grouping results by alias (see [Result Grouping](#result-grouping)).

Sources: [autoscraper/auto_scraper.py:703-719]()

## Advanced Extraction Options

AutoScraper provides two main extraction methods with numerous customization options:

```mermaid
flowchart TD
    A["Extraction Methods"] --> B["get_result_similar()"]
    A --> C["get_result_exact()"]
    A --> D["get_result() (combines both)"]
    
    B --> E["Fuzzy Matching"]
    B --> F["Result Organization"]
    B --> G["Special Options"]
    
    C --> E
    C --> F
    
    E --> H["attr_fuzz_ratio: Controls attribute matching fuzziness"]
    
    F --> I["grouped: Group by rule ID"]
    F --> J["group_by_alias: Group by rule alias"]
    F --> K["unique: Deduplicate results"]
    F --> L["keep_order: Preserve original page order"]
    
    G --> M["keep_blank: Include missing values"]
    G --> N["contain_sibling_leaves: Include sibling elements"]
```

Sources: [autoscraper/auto_scraper.py:469-669]()

### Similarity vs. Exactness

AutoScraper offers two extraction approaches:

1. **Similar Extraction** (`get_result_similar()`): More flexible, handles variations in HTML structure
2. **Exact Extraction** (`get_result_exact()`): Stricter, index-based matching for precise targeting

For most use cases, similar extraction is preferred. However, exact extraction can be useful when dealing with highly structured and consistent HTML.

```python
# Similar extraction (more flexible)
results_similar = scraper.get_result_similar(url)

# Exact extraction (more precise)
results_exact = scraper.get_result_exact(url)

# Get both similar and exact results
results_similar, results_exact = scraper.get_result(url)
```

Sources: [autoscraper/auto_scraper.py:469-669]()

### Fuzzy Matching

Control the fuzziness of attribute matching using the `attr_fuzz_ratio` parameter (value between 0 and 1):

```python
# Strict attribute matching (default)
results = scraper.get_result_similar(url, attr_fuzz_ratio=1.0)

# More flexible attribute matching
results = scraper.get_result_similar(url, attr_fuzz_ratio=0.8)
```

Lower values of `attr_fuzz_ratio` are useful when the target page has minor variations in HTML attributes.

Sources: [autoscraper/auto_scraper.py:318-326](), [autoscraper/auto_scraper.py:338-341]()

## Result Processing

### Result Grouping

Results can be grouped by rule ID or alias:

```python
# Group results by rule ID
results = scraper.get_result_similar(url, grouped=True)
# Returns: {'rule_1a2b': ['item1', 'item2'], 'rule_3c4d': ['item3', 'item4']}

# Group results by rule alias
results = scraper.get_result_similar(url, group_by_alias=True) 
# Returns: {'product_name': ['product1', 'product2'], 'price': ['$10', '$20']}
```

This is particularly useful when scraping multiple types of data simultaneously.

Sources: [autoscraper/auto_scraper.py:436-439](), [autoscraper/auto_scraper.py:445-467]()

### Result Deduplication and Ordering

Control deduplication and ordering of results:

```python
# Keep duplicates (unique=False)
results = scraper.get_result_similar(url, unique=False)

# Preserve original page order
results = scraper.get_result_similar(url, keep_order=True)
```

By default, `unique` is `True` for non-grouped results and `False` for grouped results.

Sources: [autoscraper/auto_scraper.py:444-467]()

### Special Extraction Options

```python
# Include missing/blank values as empty strings
results = scraper.get_result_similar(url, keep_blank=True)

# Include sibling elements of matched targets
results = scraper.get_result_similar(url, contain_sibling_leaves=True)
```

The `contain_sibling_leaves` option is useful when you need to capture additional elements at the same level as your target elements.

Sources: [autoscraper/auto_scraper.py:346-348](), [autoscraper/auto_scraper.py:366-368]()

## Customizing HTTP Requests

AutoScraper allows customization of HTTP requests through the `request_args` parameter:

```mermaid
flowchart LR
    A["request_args Dictionary"] --> B["proxies: Proxy configuration"]
    A --> C["headers: Custom HTTP headers"]
    A --> D["auth: HTTP authentication"]
    A --> E["timeout: Request timeout"]
    A --> F["verify: SSL verification"]
    A --> G["cookies: HTTP cookies"]
    A --> H["Other requests parameters"]
```

Sources: [autoscraper/auto_scraper.py:98-106]()

### Examples of Request Customization

```python
# Using proxies
proxies = {
    "http": "http://10.10.1.10:3128",
    "https": "http://10.10.1.10:1080",
}
results = scraper.get_result_similar(url, request_args={"proxies": proxies})

# Custom headers
headers = {
    "User-Agent": "Custom User Agent",
    "Referer": "https://example.com"
}
results = scraper.get_result_similar(url, request_args={"headers": headers})

# Setting timeout
results = scraper.get_result_similar(url, request_args={"timeout": 10})
```

All parameters supported by the Python `requests` library can be passed through `request_args`.

Sources: [autoscraper/auto_scraper.py:98-106]()

## Advanced Scraping Workflow

The complete advanced scraping workflow combines multiple features:

```mermaid
sequenceDiagram
    participant User
    participant AutoScraper
    participant Website
    
    User->>AutoScraper: Initialize and build model
    AutoScraper->>AutoScraper: Create initial rules
    
    User->>AutoScraper: Filter rules (remove_rules/keep_rules)
    User->>AutoScraper: Add aliases (set_rule_aliases)
    
    User->>AutoScraper: get_result_similar() with custom parameters
    AutoScraper->>Website: HTTP Request with custom request_args
    Website-->>AutoScraper: HTML Response
    
    AutoScraper->>AutoScraper: Apply rules with fuzzy matching
    AutoScraper->>AutoScraper: Process results (group/deduplicate/order)
    AutoScraper-->>User: Return formatted results
```

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:404-467]()

## End-to-End Example

Here's a comprehensive example demonstrating several advanced features:

```python
from autoscraper import AutoScraper

# Initialize and build the model
scraper = AutoScraper()
scraper.build(
    url="https://example.com/products",
    wanted_dict={
        "name": ["Product 1", "Product 2"],
        "price": ["$10.99", "$24.99"]
    }
)

# Keep only specific rules
rule_ids = [stack["stack_id"] for stack in scraper.stack_list]
important_rules = rule_ids[:4]  # Keep just the first 4 rules
scraper.keep_rules(important_rules)

# Add custom aliases
scraper.set_rule_aliases({
    important_rules[0]: "product_name",
    important_rules[1]: "product_price",
    important_rules[2]: "product_description",
    important_rules[3]: "product_rating"
})

# Get results with advanced options
results = scraper.get_result_similar(
    url="https://example.com/more-products",
    group_by_alias=True,
    keep_order=True,
    attr_fuzz_ratio=0.9,
    request_args={
        "timeout": 10,
        "headers": {"Referer": "https://example.com"}
    }
)

# Work with the grouped results
for category, items in results.items():
    print(f"{category}: {items}")
```

This example shows how to:
1. Build a model with categorized wanted items
2. Filter rules to keep only the most important ones
3. Add aliases for better organization
4. Use advanced extraction options
5. Customize the HTTP request
6. Work with grouped results

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:671-719](), [autoscraper/auto_scraper.py:469-543]()

## Performance Considerations

When working with advanced features, keep these performance tips in mind:

1. **Rule Filtering**: Fewer rules generally means faster extraction
2. **Fuzzy Matching**: Lower `attr_fuzz_ratio` values increase processing time
3. **Grouping**: Group results only when necessary, as it adds processing overhead
4. **Unique Option**: Disabling deduplication with `unique=False` can improve performance
5. **Containing Siblings**: The `contain_sibling_leaves` option can significantly increase result size

By balancing these factors, you can optimize AutoScraper for your specific use case.

---

# Page: API Reference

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

# Page: AutoScraper Class

# AutoScraper Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



## Purpose and Scope

This page documents the `AutoScraper` class, which is the central component of the AutoScraper library. The `AutoScraper` class provides an intelligent web scraping solution that automatically learns scraping patterns from example data, eliminating the need for manual rule construction. For information about utility functions used by this class, see [Utility Functions](#5.2).

Sources: [autoscraper/auto_scraper.py:22-45]()

## Class Overview

The `AutoScraper` class implements a pattern recognition system that analyzes HTML content to identify and extract similar data elements. It maintains a collection of learned scraping rules (called "stacks") that can be applied to extract data from web pages with similar structures.

### Key Features

- Automatic rule generation from examples
- Flexible matching with similar/exact result options
- Rule persistence with save/load functionality
- Rule management (adding, removing, filtering)
- Support for rule aliasing

### Class Structure Diagram

```mermaid
classDiagram
    class "AutoScraper" {
        +stack_list: list
        +request_headers: dict
        +__init__(stack_list=None)
        +build(url, wanted_list, wanted_dict, html, request_args, update, text_fuzz_ratio)
        +get_result_similar(url, html, soup, request_args, grouped, group_by_alias, unique, attr_fuzz_ratio)
        +get_result_exact(url, html, soup, request_args, grouped, group_by_alias, unique, attr_fuzz_ratio)
        +get_result(url, html, request_args, grouped, group_by_alias, unique, attr_fuzz_ratio)
        +save(file_path)
        +load(file_path)
        +remove_rules(rules)
        +keep_rules(rules)
        +set_rule_aliases(rule_aliases)
        -_get_soup(url, html, request_args)
        -_build_stack(child, url)
        -_get_children(soup, text, url, text_fuzz_ratio)
        -_get_result_with_stack(stack, soup, url, attr_fuzz_ratio)
        -_clean_result(result_list, grouped_result, grouped, group_by_alias, unique, keep_order)
    }
```

Sources: [autoscraper/auto_scraper.py:22-723]()

## Initialization

The `AutoScraper` class can be initialized with an optional list of pre-defined rules.

```python
def __init__(self, stack_list=None):
    self.stack_list = stack_list or []
```

Sources: [autoscraper/auto_scraper.py:51-52]()

## Workflow Diagram

```mermaid
flowchart TD
    subgraph "Learning Phase"
        A["build()"] --> B["_get_soup()"]
        B --> C["_get_children()"]
        C --> D["_build_stack()"]
        D --> E["Update stack_list"]
    end
    
    subgraph "Extraction Phase"
        F["get_result_similar()"] --> G["_get_soup()"]
        F --> H["_get_result_with_stack()"]
        H --> I["_fetch_result_from_child()"]
        I --> J["_clean_result()"]
        
        K["get_result_exact()"] --> L["_get_soup()"]
        K --> M["_get_result_with_stack_index_based()"]
        M --> N["_fetch_result_from_child()"]
        N --> O["_clean_result()"]
    end
    
    subgraph "Model Management"
        P["save()"] --> Q["JSON file"]
        R["load()"] --> Q
        S["remove_rules()"] --> T["Modified stack_list"]
        U["keep_rules()"] --> T
        V["set_rule_aliases()"] --> T
    end
```

Sources: [autoscraper/auto_scraper.py:178-719]()

## Core Methods

### Building Scraping Rules

The `build()` method is the core of AutoScraper's learning process. It automatically constructs rules to extract data from web pages based on example data provided in `wanted_list` or `wanted_dict`.

```python
def build(self, url=None, wanted_list=None, wanted_dict=None, html=None, 
          request_args=None, update=False, text_fuzz_ratio=1.0):
    # Returns a list of similar results found based on the examples
```

#### Parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `url` | str, optional | Target web page URL |
| `wanted_list` | list, optional | Examples of content to scrape |
| `wanted_dict` | dict, optional | Examples with aliases as keys |
| `html` | str, optional | HTML string instead of URL |
| `request_args` | dict, optional | Additional request parameters |
| `update` | bool, optional | Whether to update existing rules |
| `text_fuzz_ratio` | float, optional | Fuzziness ratio for matching |

Sources: [autoscraper/auto_scraper.py:178-256]()

### Stack Building Process Diagram

```mermaid
flowchart TD
    A["HTML Element"] --> B["_build_stack()"]
    B --> C["Extract Element Name"]
    B --> D["Extract Element Attributes"]
    B --> E["Find Parent Elements"]
    
    subgraph "Stack Construction"
        F["Create Content List"] --> G["Add Element Details"]
        F --> H["Add Parent Details"]
        F --> I["Add Indexes for Siblings"]
    end
    
    B --> J["Add Metadata"]
    J --> K["wanted_attr"]
    J --> L["is_full_url"]
    J --> M["is_non_rec_text"]
    J --> N["url"]
    J --> O["hash"]
    J --> P["stack_id"]
    
    B --> Q["Return Complete Stack"]
```

Sources: [autoscraper/auto_scraper.py:258-295]()

### Extracting Results

AutoScraper provides multiple methods to extract data from web pages using previously learned rules:

#### 1. Similar Matching

`get_result_similar()` uses a more flexible matching approach to find elements similar to those in the training examples.

```python
def get_result_similar(self, url=None, html=None, soup=None, request_args=None,
                      grouped=False, group_by_alias=False, unique=None,
                      attr_fuzz_ratio=1.0, keep_blank=False, keep_order=False,
                      contain_sibling_leaves=False):
    # Returns list or dict of similar results
```

Sources: [autoscraper/auto_scraper.py:469-543]()

#### 2. Exact Matching

`get_result_exact()` uses a stricter, index-based approach for more precise matching.

```python
def get_result_exact(self, url=None, html=None, soup=None, request_args=None,
                    grouped=False, group_by_alias=False, unique=None,
                    attr_fuzz_ratio=1.0, keep_blank=False):
    # Returns list or dict of exact results
```

Sources: [autoscraper/auto_scraper.py:545-609]()

#### 3. Combined Results

`get_result()` returns both similar and exact results.

```python
def get_result(self, url=None, html=None, request_args=None, grouped=False,
              group_by_alias=False, unique=None, attr_fuzz_ratio=1.0):
    # Returns pair of (similar, exact) results
```

Sources: [autoscraper/auto_scraper.py:611-669]()

### Result Extraction Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | str | None | Target web page URL |
| `html` | str | None | HTML string instead of URL |
| `soup` | BeautifulSoup | None | Pre-parsed BeautifulSoup object |
| `request_args` | dict | None | Additional request parameters |
| `grouped` | bool | False | Group results by rule IDs |
| `group_by_alias` | bool | False | Group results by rule aliases |
| `unique` | bool | None | Remove duplicates from results |
| `attr_fuzz_ratio` | float | 1.0 | Fuzziness ratio for attribute matching |
| `keep_blank` | bool | False | Keep blank results in output |
| `keep_order` | bool | False | Maintain original page order |
| `contain_sibling_leaves` | bool | False | Include sibling elements |

Sources: [autoscraper/auto_scraper.py:469-609]()

## Stack Structure

The "stack" is the core data structure representing a scraping rule in AutoScraper. Each stack contains information about how to navigate HTML to reach target elements and what to extract.

```mermaid
flowchart TD
    Stack["Stack (Rule)"] --> Content["content: List of HTML paths"]
    Stack --> WantedAttr["wanted_attr: Attribute to extract"]
    Stack --> IsFullUrl["is_full_url: Boolean flag"]
    Stack --> IsNonRecText["is_non_rec_text: Boolean flag"]
    Stack --> URL["url: Source URL"]
    Stack --> Hash["hash: Unique hash identifier"]
    Stack --> StackId["stack_id: Rule identifier"]
    Stack --> Alias["alias: User-defined name"]
    
    Content --> PathItem["Path Item: (tag_name, attributes, index)"]
```

Sources: [autoscraper/auto_scraper.py:258-295]()

## Model Persistence

AutoScraper provides methods to save and load learned rules for future use.

### Saving Rules

```python
def save(self, file_path):
    # Saves the stack_list to a JSON file
```

Sources: [autoscraper/auto_scraper.py:54-70]()

### Loading Rules

```python
def load(self, file_path):
    # Loads the stack_list from a JSON file
```

Sources: [autoscraper/auto_scraper.py:72-94]()

## Rule Management

### Removing Rules

```python
def remove_rules(self, rules):
    # Removes specified rules from stack_list
```

Sources: [autoscraper/auto_scraper.py:671-685]()

### Keeping Rules

```python
def keep_rules(self, rules):
    # Keeps only specified rules in stack_list
```

Sources: [autoscraper/auto_scraper.py:687-701]()

### Setting Rule Aliases

```python
def set_rule_aliases(self, rule_aliases):
    # Sets aliases for rules based on rule_id
```

Sources: [autoscraper/auto_scraper.py:703-719]()

## Internal Helper Methods

The `AutoScraper` class includes several private methods that support its core functionality:

- `_fetch_html`: Retrieves HTML content from a URL
- `_get_soup`: Creates a BeautifulSoup object from URL or HTML
- `_get_valid_attrs`: Extracts valid attributes from HTML elements
- `_child_has_text`: Checks if an element contains specific text
- `_get_children`: Finds HTML elements containing wanted text
- `_build_stack`: Constructs a stack (rule) for an HTML element
- `_get_result_for_child`: Gets results and builds a stack for an element
- `_fetch_result_from_child`: Extracts data from an HTML element
- `_get_fuzzy_attrs`: Prepares attributes for fuzzy matching
- `_get_result_with_stack`: Extracts data using a rule stack
- `_get_result_with_stack_index_based`: Index-based data extraction
- `_get_result_by_func`: Generic result extraction function
- `_clean_result`: Post-processes extracted results

Sources: [autoscraper/auto_scraper.py:96-467]()

## Internal Data Flow Diagram

```mermaid
flowchart TD
    A["Web Page"] --> B["_fetch_html()"]
    B --> C["HTML Content"]
    C --> D["_get_soup()"]
    D --> E["BeautifulSoup Object"]
    
    subgraph "Rule Learning"
        E --> F["_get_children()"]
        F --> G["Matching Elements"]
        G --> H["_build_stack()"]
        H --> I["Stack Object (Rule)"]
    end
    
    subgraph "Data Extraction"
        E --> J["Apply Rules"]
        I --> J
        J --> K["_get_result_with_stack()"]
        J --> L["_get_result_with_stack_index_based()"]
        K --> M["Raw Results"]
        L --> M
        M --> N["_clean_result()"]
        N --> O["Final Results"]
    end
```

Sources: [autoscraper/auto_scraper.py:96-467]()

## Summary

The `AutoScraper` class provides a comprehensive solution for automatic web scraping by learning patterns from examples. Its ability to build, manage, and apply scraping rules without requiring extensive HTML knowledge or rule crafting makes it a powerful tool for data extraction tasks. The class's modular design with separate methods for building rules, extracting data, and managing rules provides flexibility while maintaining a simple interface for users.

Sources: [autoscraper/auto_scraper.py:22-723]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoscraper/utils.py](autoscraper/utils.py)

</details>



## Purpose and Scope

This document provides a technical reference for the utility functions and supporting classes in AutoScraper. These utilities are responsible for text processing, deduplication, fuzzy matching, and result handling that underpin the core scraping functionality. For information about the main AutoScraper class, see [AutoScraper Class](#5.1).

## Overview of Utility Components

AutoScraper's utility functions are organized in the `utils.py` file and provide essential supporting functionality for the main scraping engine. These utilities handle common tasks that occur throughout the scraping process.

```mermaid
graph TD
    subgraph "Utility Functions"
        A["unique_stack_list()"] --> D["Stack Deduplication"]
        B["unique_hashable()"] --> D
        C["normalize()"] --> E["Text Processing"]
        F["text_match()"] --> E
        G["get_non_rec_text()"] --> E
        H["get_random_str()"] --> I["String Generation"]
    end
    
    subgraph "Utility Classes"
        J["ResultItem"] --> K["Result Handling"]
        L["FuzzyText"] --> M["Fuzzy Matching"]
    end
    
    D --> N["Core AutoScraper"]
    E --> N
    I --> N
    K --> N
    M --> N
```

Sources: [autoscraper/utils.py:1-67]()

## Deduplication Functions

### unique_stack_list

Removes duplicate stacks from a list of stacks based on their hash values while preserving order.

**Parameters:**
- `stack_list`: A list of stack dictionaries containing scraping rules

**Returns:**
- A deduplicated list of stacks

**Implementation:**
[autoscraper/utils.py:10-19]()

### unique_hashable

Removes duplicates from a list of hashable items while preserving their original order.

**Parameters:**
- `hashable_items`: A list of hashable items (e.g., strings, numbers)

**Returns:**
- A deduplicated list with original order preserved

**Implementation:**
[autoscraper/utils.py:22-24]()

```mermaid
graph LR
    A["Stack List"] --> B["unique_stack_list()"]
    C["Hashable Items"] --> D["unique_hashable()"]
    B --> E["Deduplicated Stack List"]
    D --> F["Deduplicated Items"]
    
    subgraph "Internal Process"
        G["Track Seen Hashes"] --> B
        H["OrderedDict.fromkeys()"] --> D
    end
```

Sources: [autoscraper/utils.py:10-24]()

## Text Processing Functions

### normalize

Normalizes a string using Unicode normalization (NFKD) and removes leading/trailing whitespace.

**Parameters:**
- `item`: String to normalize or any other type (returned as-is if not a string)

**Returns:**
- Normalized string or original item if not a string

**Implementation:**
[autoscraper/utils.py:36-39]()

### text_match

Compares two text values with support for regular expressions and fuzzy matching.

**Parameters:**
- `t1`: First text or a regex pattern
- `t2`: Second text to compare against
- `ratio_limit`: Similarity threshold (1.0 for exact match, lower for fuzzy matching)

**Returns:**
- Boolean indicating whether the texts match

**Implementation:**
[autoscraper/utils.py:42-47]()

### get_non_rec_text

Extracts all direct text nodes from an element without recursing into child elements.

**Parameters:**
- `element`: BeautifulSoup element

**Returns:**
- Combined string of all direct text nodes, stripped of whitespace

**Implementation:**
[autoscraper/utils.py:32-33]()

```mermaid
graph TD
    A["Input Text"] --> B["normalize()"]
    B --> C["Normalized Text"]
    
    D["Text 1"] --> E["text_match()"]
    F["Text 2"] --> E
    G["Ratio Limit"] --> E
    E --> H["Match Result (Boolean)"]
    
    I["BeautifulSoup Element"] --> J["get_non_rec_text()"]
    J --> K["Direct Text Content"]
    
    subgraph "Used In"
        L["Rule Building"]
        M["Result Extraction"]
        N["HTML Parsing"]
    end
    
    C --> L
    C --> M
    H --> L
    H --> M
    K --> N
```

Sources: [autoscraper/utils.py:32-47]()

## Miscellaneous Functions

### get_random_str

Generates a random string of specified length using lowercase letters and digits.

**Parameters:**
- `n`: Length of the random string to generate

**Returns:**
- Random string of length `n`

**Implementation:**
[autoscraper/utils.py:27-29]()

Sources: [autoscraper/utils.py:27-29]()

## Utility Classes

### ResultItem

A simple wrapper class for text results that preserves both the extracted text and its index position.

**Attributes:**
- `text`: The extracted text content
- `index`: Index position of the result

**Methods:**
- `__str__()`: Returns the text value for string representation

**Implementation:**
[autoscraper/utils.py:50-56]()

### FuzzyText

A class that encapsulates fuzzy text matching functionality.

**Attributes:**
- `text`: Base text to compare against
- `ratio_limit`: Similarity threshold for matches

**Methods:**
- `search(text)`: Checks if the provided text matches the base text based on the similarity ratio

**Implementation:**
[autoscraper/utils.py:59-66]()

```mermaid
classDiagram
    class ResultItem {
        +text: str
        +index: int
        +__str__(): str
    }
    
    class FuzzyText {
        +text: str
        +ratio_limit: float
        +match: Any
        +search(text: str): bool
    }
    
    class AutoScraper {
        +get_result_similar()
        +get_result_exact()
    }
    
    AutoScraper --> ResultItem: returns
    AutoScraper --> FuzzyText: uses
```

Sources: [autoscraper/utils.py:50-66]()

## Integration with AutoScraper

The utility functions support the AutoScraper class throughout the scraping process. Here's how they are integrated:

```mermaid
graph TD
    subgraph "AutoScraper Process"
        A["HTML Fetching"] --> B["HTML Parsing"]
        B --> C["Rule Building"]
        C --> D["Rule Storage"]
        D --> E["Data Extraction"]
        E --> F["Result Processing"]
    end
    
    subgraph "Utility Functions"
        G["get_non_rec_text()"] --> B
        H["normalize()"] --> C
        H --> E
        I["text_match()"] --> C
        I --> E
        J["unique_stack_list()"] --> D
        K["unique_hashable()"] --> F
        L["ResultItem"] --> F
        M["FuzzyText"] --> E
        N["get_random_str()"] --> D
    end
```

Sources: [autoscraper/utils.py:1-67]()

## Usage Examples

### Deduplication

Stack lists are deduplicated during model building and when rules are modified:

```python
# When building a model
stack_list = [stack1, stack2, stack1]  # stack1 appears twice
unique_stacks = unique_stack_list(stack_list)  # Returns [stack1, stack2]

# For general hashable items
items = ["apple", "banana", "apple", "cherry"]
unique_items = unique_hashable(items)  # Returns ["apple", "banana", "cherry"]
```

### Text Processing

Text normalization and matching are essential for both rule building and data extraction:

```python
# Normalize text from HTML
normalized_text = normalize(raw_html_text)

# Compare texts with fuzzy matching
is_match = text_match("Product Name", "product name", 0.8)  # Returns True

# Extract direct text from an element
direct_text = get_non_rec_text(soup_element)
```

### Result Handling

The `ResultItem` class is used to return extraction results with position information:

```python
# Creating a result item
result = ResultItem("Extracted Text", 3)
print(result)  # Outputs: "Extracted Text"
print(result.index)  # Outputs: 3
```

Sources: [autoscraper/utils.py:1-67]()

---

# Page: Internal Architecture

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

# Page: HTML Processing

# HTML Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)

</details>



This document covers how AutoScraper handles HTML acquisition, parsing, and traversal to extract content from web pages. It explains the internal HTML processing pipeline that powers both the rule learning (build) and data extraction (get_result) processes.

## Overview

AutoScraper's HTML processing consists of several key steps: fetching HTML from URLs, parsing it into a navigable object structure, traversing the DOM to identify elements, building extraction rules (stacks), and extracting content. The system is designed to handle various challenges in web scraping, including dynamic content, inconsistent structure, and URL variations.

Sources: [autoscraper/auto_scraper.py:97-122](), [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:469-669]()

## HTML Processing Pipeline

```mermaid
flowchart TD
    subgraph "HTML Acquisition"
        A["URL"] -->|"_fetch_html()"| B["Raw HTML"]
        C["HTML String"] --> B
    end
    
    subgraph "HTML Parsing"
        B -->|"_get_soup()"| D["BeautifulSoup Object"]
    end
    
    subgraph "Element Selection"
        D -->|"_get_children()"| E["Candidate Elements"]
        E -->|"_child_has_text()"| F["Matched Elements"]
    end
    
    subgraph "Path Building"
        F -->|"_build_stack()"| G["Element Stacks"]
    end
    
    subgraph "Data Extraction"
        D -->|"_get_result_with_stack()"| H["Similar Results"]
        D -->|"_get_result_with_stack_index_based()"| I["Exact Results"]
        H --> J["Final Results"]
        I --> J
    end
```

Sources: [autoscraper/auto_scraper.py:97-122](), [autoscraper/auto_scraper.py:171-176](), [autoscraper/auto_scraper.py:259-295](), [autoscraper/auto_scraper.py:328-368](), [autoscraper/auto_scraper.py:370-402]()

## HTML Acquisition

The HTML acquisition phase is responsible for obtaining HTML content either from a URL or directly from a string provided by the user.

### URL-based Acquisition

When a URL is provided, AutoScraper uses the `_fetch_html` method to retrieve the HTML content:

```mermaid
sequenceDiagram
    participant Client as "AutoScraper"
    participant Requests as "requests library"
    participant Web as "Web Server"
    
    Client->>Client: Prepare headers
    Client->>Client: Set Host header from URL
    Client->>Client: Merge user-defined headers
    Client->>Requests: requests.get(url, headers, **request_args)
    Requests->>Web: HTTP GET Request
    Web-->>Requests: HTTP Response
    Requests-->>Client: Response object
    Client->>Client: Check encoding
    Client->>Client: Fix encoding if needed
    Client->>Client: Extract text content
```

The `_fetch_html` method handles:
- Configuring request headers with a default User-Agent
- Setting the Host header based on the target URL
- Merging user-provided headers and request arguments
- Handling encoding detection and adjustment
- Extracting the text content from the response

Sources: [autoscraper/auto_scraper.py:97-111]()

## HTML Parsing

Once the HTML content is acquired, it needs to be parsed into a structured format that can be easily traversed and queried.

### Parsing with BeautifulSoup

AutoScraper uses the BeautifulSoup library with the lxml parser to transform raw HTML into a navigable object structure:

```mermaid
flowchart LR
    A["Raw HTML"] -->|"normalize()"| B["Normalized HTML"]
    B -->|"unescape()"| C["Unescaped HTML"]
    C -->|"BeautifulSoup(html, 'lxml')"| D["BeautifulSoup Object"]
```

Key operations in this phase:
- HTML normalization to standardize format
- HTML unescaping to handle character entities
- Parsing with the lxml parser which offers good performance

Sources: [autoscraper/auto_scraper.py:114-122]()

## Element Selection

After parsing, AutoScraper needs to identify elements that match the user's criteria during rule building or apply existing rules during extraction.

### Text-based Element Matching

During rule building, AutoScraper finds elements containing the text specified in the `wanted_list`:

```mermaid
flowchart TD
    A["BeautifulSoup Object"] -->|"findChildren()"| B["All Child Elements"]
    B -->|"_child_has_text()"| C["Elements Containing Target Text"]
    
    subgraph "_child_has_text comparison methods"
        D["Direct Text Content Match"]
        E["Non-recursive Text Match"]
        F["Attribute Value Match"]
        G["URL Attribute Match"]
    end
    
    C --> H["Candidate Elements for Rule Building"]
```

The `_child_has_text` method checks multiple aspects of an element:
1. The element's full text content
2. Non-recursive text (text directly in the element, excluding child elements)
3. Attribute values, especially class, style, href, and src
4. Full URLs constructed from relative paths in href/src attributes

Sources: [autoscraper/auto_scraper.py:137-169](), [autoscraper/auto_scraper.py:171-176]()

## Path Building (Stack Construction)

For each matched element, AutoScraper builds a "stack" that represents the path from the root of the document to the target element. This stack is the core of AutoScraper's rule system.

### Stack Structure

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
    
    Stack --> ContentItem: contains
```

The stack contains:
- A list of content items describing the path (tag names, attributes, and sibling indexes)
- The attribute to extract (wanted_attr)
- Flags for special handling (is_full_url, is_non_rec_text)
- Metadata (url, hash, stack_id, alias)

### Building Process

```mermaid
flowchart TD
    A["Selected Element"] --> B["Create Initial Content Item"]
    B --> C["Find Parent Element"]
    C --> D{"Is Parent\nNull?"}
    D -->|"No"| E["Find Element's Position Among Siblings"]
    E --> F["Add Parent to Stack Content"]
    F --> C
    D -->|"Yes"| G["Complete Stack Construction"]
    G --> H["Add Metadata (wanted_attr, URL, hash, etc.)"]
```

The process:
1. Start with the matched element
2. Traverse upward through parents
3. For each parent, record its tag, attributes, and the index of its child in the path
4. Add metadata about what to extract and how

Sources: [autoscraper/auto_scraper.py:259-295]()

## Data Extraction

With stacks/rules in place, AutoScraper can extract data from new pages by following these paths through the HTML structure.

### Extraction Methods

AutoScraper offers two primary extraction approaches:

1. **Similar Extraction** (`_get_result_with_stack`): More flexible matching that finds elements with similar paths
2. **Exact Extraction** (`_get_result_with_stack_index_based`): Strict matching that requires exact path matches

```mermaid
flowchart TD
    A["BeautifulSoup Object"] --> B{"Extraction\nMethod?"}
    
    B -->|"Similar"| C["_get_result_with_stack()"]
    B -->|"Exact"| D["_get_result_with_stack_index_based()"]
    
    subgraph "Similar Extraction Process"
        C --> C1["Find Parents Matching First Tag"]
        C1 --> C2["For Each Parent, Find Children Matching Next Tag"]
        C2 --> C3["Continue Until Leaf Elements Found"]
    end
    
    subgraph "Exact Extraction Process"
        D --> D1["Start with Top Element"]
        D1 --> D2["Find Child at Specific Index"]
        D2 --> D3["Continue Following Exact Path"]
    end
    
    C3 --> E["Extract Data from Elements"]
    D3 --> E
    E --> F["Return Result Items"]
```

### Content Extraction

Once target elements are located, the `_fetch_result_from_child` method extracts the desired content:

```mermaid
flowchart TD
    A["Target Element"] --> B{"wanted_attr\nDefined?"}
    
    B -->|"No"| C{"is_non_rec_text?"}
    C -->|"Yes"| D["Extract Non-recursive Text"]
    C -->|"No"| E["Extract Full Text Content"]
    
    B -->|"Yes"| F["Extract Attribute Value"]
    F --> G{"is_full_url?"}
    G -->|"Yes"| H["Convert to Absolute URL"]
    G -->|"No"| I["Use Raw Attribute Value"]
    
    D --> J["ResultItem"]
    E --> J
    H --> J
    I --> J
```

Sources: [autoscraper/auto_scraper.py:303-315](), [autoscraper/auto_scraper.py:328-368](), [autoscraper/auto_scraper.py:370-402]()

## Advanced Features

### Fuzzy Attribute Matching

AutoScraper supports fuzzy matching of HTML attributes to handle minor variations between pages:

```mermaid
flowchart LR
    A["HTML Attributes"] --> B{"attr_fuzz_ratio < 1.0?"}
    B -->|"Yes"| C["Convert to FuzzyText Objects"]
    B -->|"No"| D["Use Exact Matching"]
    C --> E["Apply to Element Search"]
    D --> E
```

When `attr_fuzz_ratio` is less than 1.0, the `_get_fuzzy_attrs` method converts attribute values to `FuzzyText` objects that perform approximate string matching rather than exact matching.

Sources: [autoscraper/auto_scraper.py:318-326]()

### URL Processing

AutoScraper handles both relative and absolute URLs in element attributes:

```mermaid
flowchart TD
    A["URL Attribute (href/src)"] --> B{"Relative URL?"}
    B -->|"Yes"| C["urljoin(base_url, relative_url)"]
    B -->|"No"| D["Use as-is"]
    C --> E["Absolute URL"]
    D --> E
```

During both rule building and data extraction, AutoScraper can:
- Detect URL attributes (href, src)
- Convert relative URLs to absolute URLs using the base URL
- Flag these conversions in the stack with `is_full_url`

Sources: [autoscraper/auto_scraper.py:137-169](), [autoscraper/auto_scraper.py:303-315]()

## Integration with Rule Learning and Data Extraction

HTML processing is central to both the rule learning and data extraction phases of AutoScraper:

```mermaid
flowchart TD
    subgraph "Rule Learning (build method)"
        A1["URL/HTML"] --> B1["Parse HTML"]
        B1 --> C1["Find Elements Matching wanted_list"]
        C1 --> D1["Build Stacks"]
        D1 --> E1["Store in stack_list"]
    end
    
    subgraph "Data Extraction (get_result methods)"
        A2["URL/HTML"] --> B2["Parse HTML"]
        B2 --> C2["Apply Stored Stacks"]
        C2 --> D2["Extract Matching Content"]
        D2 --> E2["Process and Return Results"]
    end
    
    E1 -.->|"Persisted Rules"| C2
```

The HTML processing components work together to enable:
1. Discovery of patterns in the learning phase
2. Application of those patterns in the extraction phase
3. Flexible matching to handle variations in HTML structure

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:469-669]()

## Summary

HTML processing in AutoScraper is a sophisticated pipeline that handles the entire lifecycle of web content - from acquisition and parsing to traversal and extraction. The system is designed to be both flexible (handling variations in HTML structure) and precise (extracting exactly the desired content).

The key innovations in AutoScraper's HTML processing include:
- Building normalized paths (stacks) through HTML documents
- Supporting both exact and similar matching strategies
- Handling special cases like relative URLs and non-recursive text
- Providing fuzzy matching capabilities for HTML attributes

By understanding these components, developers can better leverage AutoScraper's capabilities and troubleshoot extraction issues when they arise.

---

# Page: Text Matching

# Text Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)
- [autoscraper/utils.py](autoscraper/utils.py)

</details>



This document describes the text matching system in AutoScraper, which is a critical component responsible for comparing and matching text content from web pages during the scraping process. Text matching is used both during rule creation (learning phase) and data extraction (scraping phase) to identify relevant elements and extract the desired information.

For information about how extracted results are processed after matching, see [Result Processing](#6.3).

## Overview

The text matching system in AutoScraper enables flexible and accurate identification of target elements in HTML pages by providing several matching mechanisms:

1. Exact text matching
2. Fuzzy text matching
3. Regular expression matching
4. Text normalization
5. Non-recursive text extraction

These mechanisms work together to ensure robust scraping even when webpage content varies slightly across different pages or over time.

Sources: [autoscraper/utils.py:36-47]()

## Text Matching Architecture

```mermaid
flowchart TB
    subgraph "Text Matching System"
        direction TB
        A["normalize()"] --> B["text_match()"]
        C["FuzzyText class"] --> B
        D["get_non_rec_text()"] --> E["_child_has_text()"]
        B --> E
    end

    subgraph "Rule Building"
        F["build()"] --> G["_get_children()"]
        G --> E
    end

    subgraph "Data Extraction"
        H["get_result_similar()"] --> I["_get_result_with_stack()"]
        J["_get_fuzzy_attrs()"] --> I
        C --> J
    end

    E --> F
    J --> H
```

Sources: [autoscraper/utils.py:32-47](), [autoscraper/utils.py:59-66](), [autoscraper/auto_scraper.py:137-169]()

## Text Normalization

Before matching text content, AutoScraper normalizes the text to ensure consistent comparison. Normalization is performed using Unicode's NFKD (Normalization Form Compatibility Decomposition) which helps handle accented characters and special symbols correctly.

```mermaid
flowchart LR
    A["HTML Text"] --> B["normalize()"]
    B --> C["Strip whitespace"]
    C --> D["Apply Unicode NFKD normalization"]
    D --> E["Normalized Text"]
```

The normalization function is implemented as:

Sources: [autoscraper/utils.py:36-39]()

## Text Matching Methods

AutoScraper employs three different text matching methods based on the requirements:

| Method | Implementation | Usage Scenario | Parameters |
|--------|---------------|----------------|------------|
| Exact Matching | Direct string comparison | When perfect matches are required | ratio_limit = 1.0 |
| Fuzzy Matching | SequenceMatcher from difflib | When flexibility is needed for small variations | ratio_limit < 1.0 |
| Regex Matching | Python's re module | When pattern matching is needed | Input with fullmatch attribute |

The primary text matching function checks which type of matching to perform:

Sources: [autoscraper/utils.py:42-47]()

### Fuzzy Text Matching

For approximate text matching, AutoScraper uses Python's `SequenceMatcher` which calculates the similarity ratio between two strings. The `FuzzyText` class encapsulates this functionality:

```mermaid
classDiagram
    class "FuzzyText" {
        +text: str
        +ratio_limit: float
        +match: any
        +search(text: str): bool
    }
    
    class "SequenceMatcher" {
        +ratio(): float
    }
    
    "FuzzyText" --> "SequenceMatcher": uses
```

The fuzzy matching is controlled by a ratio threshold that determines how similar texts need to be to be considered a match. This enables flexibility when scraping content that might have minor variations.

Sources: [autoscraper/utils.py:59-66]()

## Non-recursive Text Extraction

In addition to normal text extraction (`element.getText()`), which gets all the text from an element and its children, AutoScraper provides non-recursive text extraction. This extracts only the direct text within an element, excluding text from child elements:

```mermaid
flowchart LR
    A["HTML Element"] --> B["get_non_rec_text()"]
    B --> C["Find all text=True, recursive=False"]
    C --> D["Join text fragments"]
    D --> E["Strip whitespace"]
    E --> F["Direct Text Only"]
```

This is particularly useful when trying to match specific text without being affected by content in nested elements.

Sources: [autoscraper/utils.py:32-33]()

## Text Matching in Rule Building

During the rule building phase, AutoScraper uses text matching to identify elements that contain the desired content. The `_child_has_text` method checks for matches in various aspects of an element:

```mermaid
flowchart TD
    A["Target Text"] --> B["_child_has_text()"]
    B --> C{"Check element's text"}
    C -->|"Match"| D["Set wanted_attr = None"]
    C -->|"No Match"| E{"Check non-recursive text"}
    E -->|"Match"| F["Set is_non_rec_text = True"]
    E -->|"No Match"| G{"Check each attribute"}
    G -->|"Match"| H["Set wanted_attr = matched_key"]
    G -->|"No Match"| I{"Check URL attributes"}
    I -->|"Match"| J["Set wanted_attr = key, is_full_url = True"]
    I -->|"No Match"| K["Return False"]
    D --> L["Return True"]
    F --> L
    H --> L
    J --> L
```

This process determines how and where the target text appears in the HTML element, which is crucial for building effective scraping rules.

Sources: [autoscraper/auto_scraper.py:137-169](), [autoscraper/auto_scraper.py:171-176]()

## Text Matching in Data Extraction

When extracting data using previously built rules, AutoScraper applies similar text matching techniques but with a focus on finding elements that match the structure and attributes identified during rule building:

```mermaid
flowchart LR
    A["HTML Page"] --> B["_get_result_with_stack()"]
    C["Stack Rules"] --> B
    B --> D{"Need fuzzy attribute matching?"}
    D -->|"Yes"| E["_get_fuzzy_attrs()"]
    E --> F["Apply FuzzyText to attributes"]
    F --> G["Find matching elements"]
    D -->|"No"| G
    G --> H["Extract content based on wanted_attr"]
```

The attribute fuzzy matching capability is particularly important when scraping similar pages where class names or other attributes might have slight variations.

Sources: [autoscraper/auto_scraper.py:317-326](), [autoscraper/auto_scraper.py:328-368]()

## User Parameters for Text Matching

AutoScraper provides two main parameters that users can adjust to control the text matching behavior:

| Parameter | Description | Default | Used In |
|-----------|-------------|---------|---------|
| text_fuzz_ratio | Controls fuzzy matching threshold for initial rule building | 1.0 (exact match) | `build()` method |
| attr_fuzz_ratio | Controls fuzzy matching threshold for HTML attributes during extraction | 1.0 (exact match) | `get_result_similar()`, `get_result_exact()` methods |

Setting these values below 1.0 enables more flexible matching, which can be useful when:
- The content has minor variations across pages
- The HTML structure changes slightly over time
- You want to capture similar items despite small differences

Examples of setting these parameters:

- Strict matching: `scraper.build(url, wanted_list, text_fuzz_ratio=1.0)`
- Moderate flexibility: `scraper.get_result_similar(url, attr_fuzz_ratio=0.9)`
- High flexibility: `scraper.get_result_similar(url, attr_fuzz_ratio=0.7)`

Sources: [autoscraper/auto_scraper.py:178-226](), [autoscraper/auto_scraper.py:469-543]()

## Text Matching Workflow

The following diagram illustrates how text matching flows through the AutoScraper system, from initial rule building to data extraction:

```mermaid
sequenceDiagram
    participant User
    participant "AutoScraper" as AS
    participant "build()" as Build
    participant "_child_has_text()" as CHT
    participant "text_match()" as TM
    participant "get_result_similar()" as GRS
    participant "_get_fuzzy_attrs()" as GFA

    User->>AS: Initialize with wanted texts
    AS->>Build: build(url, wanted_list, text_fuzz_ratio)
    Build->>CHT: Find elements containing wanted text
    CHT->>TM: Compare with text_fuzz_ratio
    TM-->>CHT: Return match result
    CHT-->>Build: Return matching elements
    Build-->>AS: Create stack rules
    
    User->>AS: Request similar results
    AS->>GRS: get_result_similar(url, attr_fuzz_ratio)
    GRS->>GFA: Apply fuzzy matching to attributes
    GFA-->>GRS: Return elements with matching structure
    GRS-->>AS: Extract and return data
    AS-->>User: Return scraped content
```

Sources: [autoscraper/auto_scraper.py:178-256](), [autoscraper/auto_scraper.py:469-543](), [autoscraper/utils.py:42-47]()

## Integration with HTML Processing

Text matching is closely integrated with the HTML processing system in AutoScraper. After HTML is fetched and parsed into a BeautifulSoup object, the text matching system is used to:

1. Identify elements containing the wanted content during rule building
2. Match HTML structures based on previously identified patterns during extraction

This integration ensures that the text matching can operate efficiently on the parsed HTML structure.

Sources: [autoscraper/auto_scraper.py:97-122](), [autoscraper/auto_scraper.py:137-176]()

## Performance Considerations

Text matching, especially fuzzy matching, can be computationally intensive. Here are some performance considerations:

1. **Normalization overhead**: Text normalization is applied to all compared text, which adds some processing overhead but ensures consistent matching.

2. **Fuzzy matching cost**: Fuzzy text matching using `SequenceMatcher` is more expensive than exact matching. The lower the `ratio_limit`, the more potential matches must be evaluated.

3. **Balance between precision and recall**: Higher `text_fuzz_ratio` and `attr_fuzz_ratio` values (closer to 1.0) provide more precise matches but may miss similar content. Lower values increase recall but may include unwanted matches.

4. **Regular expression efficiency**: When using regular expressions for matching, their complexity affects performance.

Sources: [autoscraper/utils.py:42-47](), [autoscraper/utils.py:59-66]()

## Common Usage Patterns

Text matching in AutoScraper typically follows these patterns:

1. **Build with exact matching, extract with fuzzy matching**:
   ```python
   scraper.build(url, wanted_list, text_fuzz_ratio=1.0)
   results = scraper.get_result_similar(new_url, attr_fuzz_ratio=0.9)
   ```

2. **Build with fuzzy matching for more flexible rules**:
   ```python
   scraper.build(url, wanted_list, text_fuzz_ratio=0.9)
   results = scraper.get_result_similar(new_url)
   ```

3. **Extract with exact matching for high precision**:
   ```python
   results = scraper.get_result_exact(new_url, attr_fuzz_ratio=1.0)
   ```

The choice between these patterns depends on the consistency of the target websites and the specific scraping requirements.

Sources: [autoscraper/auto_scraper.py:178-226](), [autoscraper/auto_scraper.py:469-543]()

---

# Page: Result Processing

# Result Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoscraper/auto_scraper.py](autoscraper/auto_scraper.py)
- [autoscraper/utils.py](autoscraper/utils.py)

</details>



This document details how AutoScraper processes, organizes, and formats the data extracted from web pages. It covers the result processing pipeline, including result collection, deduplication, grouping, and output formatting. For information about how text is matched and normalized before processing, see [Text Matching](#6.2).

## Introduction to Result Processing

In AutoScraper, result processing refers to the set of operations performed on the raw data extracted from web pages before returning it to the user. This includes:

1. Converting extracted elements into a standardized format
2. Applying filters to remove unwanted or empty results
3. Deduplicating results when needed
4. Grouping results by rule ID or alias
5. Ordering results according to their original position in the document
6. Formatting the final output according to user preferences

Result processing happens after the scraping rules have been applied to the HTML content and raw data has been extracted.

Sources: [autoscraper/auto_scraper.py:442-467](), [autoscraper/auto_scraper.py:469-669]()

## Result Processing Flow

```mermaid
flowchart TD
    A["Raw HTML"] --> B["Apply Scraping Rules"]
    B --> C["Extract Raw Results as ResultItem objects"]
    C --> D["Filter Results (remove blanks if keep_blank=False)"]
    D --> E{{"grouped or\ngroup_by_alias?"}}
    E -- "Yes" --> F["Group Results by rule_id/alias"]
    E -- "No" --> G["Keep as flat list"]
    F --> H{{"unique=True?"}}
    G --> I{{"unique=True?"}}
    H -- "Yes" --> J["Deduplicate Within Groups"]
    H -- "No" --> K["Keep Duplicates"]
    I -- "Yes" --> L["Deduplicate List"]
    I -- "No" --> M["Keep Duplicates"]
    J --> N["Return Dictionary of Results"]
    K --> N
    L --> O["Return List of Results"]
    M --> O
    P["keep_order=True?"] -- "Yes" --> Q["Sort Results by Document Order"]
    P -.-> J
    P -.-> L
```

Sources: [autoscraper/auto_scraper.py:446-467](), [autoscraper/auto_scraper.py:404-443]()

## Result Item Structure

The foundation of result processing is the `ResultItem` class, which stores individual extracted elements along with their position in the document.

```mermaid
classDiagram
    class ResultItem {
        +text: str|None
        +index: int
        +__str__() str
    }
```

The `ResultItem` class serves as a container for:
- `text`: The extracted text or attribute value
- `index`: The position of the element in the document, used for preserving original order

When results are returned to the user, the `text` values are extracted from these objects, and the `index` values are only used internally for sorting when `keep_order=True`.

Sources: [autoscraper/utils.py:50-56]()

## Result Collection

Results are collected by applying scraping rules to the HTML content. AutoScraper provides two methods for collecting results:

1. **Similar matching**: Uses the `_get_result_with_stack` method to get results that match the rule structure but may have variations.
2. **Exact matching**: Uses the `_get_result_with_stack_index_based` method to get results that exactly match the rule structure and position.

```mermaid
flowchart TD
    A["HTML Content"] --> B["Scraping Rules (stack_list)"]
    B --> C{"Result Type"}
    C -- "Similar" --> D["_get_result_with_stack()"]
    C -- "Exact" --> E["_get_result_with_stack_index_based()"]
    D --> F["ResultItem Collection"]
    E --> F
    F --> G["_get_result_by_func()"]
    G --> H["_clean_result()"]
    H --> I["Final Results"]
```

The `_get_result_by_func` method serves as a coordinator for result collection, applying the appropriate collection function and then passing the results to `_clean_result` for processing.

Sources: [autoscraper/auto_scraper.py:328-402](), [autoscraper/auto_scraper.py:404-443]()

## Result Cleaning and Processing

The core of result processing is the `_clean_result` method, which transforms raw `ResultItem` collections into the final output format based on user parameters.

```mermaid
flowchart TD
    A["Raw ResultItems"] --> B["_clean_result()"]
    B --> C{"grouped or grouped_by_alias?"}
    C -- "Yes" --> D["Create Dictionary Structure"]
    C -- "No" --> E["Create Flat List"]
    D --> F["Process each group"]
    F --> G{"keep_order=True?"}
    G -- "Yes" --> H["Sort by index"]
    G -- "No" --> I["Keep original order"]
    H --> J["Extract text values"]
    I --> J
    J --> K{"unique=True?"}
    K -- "Yes" --> L["Apply unique_hashable()"]
    K -- "No" --> M["Keep all values"]
    L --> N["Return Dictionary"]
    M --> N
    E --> O{"keep_order=True?"}
    O -- "Yes" --> P["Sort by index"]
    O -- "No" --> Q["Keep original order"]
    P --> R["Extract text values"]
    Q --> R
    R --> S{"unique=True?"}
    S -- "Yes" --> T["Apply unique_hashable()"]
    S -- "No" --> U["Keep all values"]
    T --> V["Return List"]
    U --> V
```

The method handles two primary output formats:
1. **Flat list**: All results in a single list (when `grouped=False` and `group_by_alias=False`)
2. **Dictionary**: Results grouped by rule ID or alias (when `grouped=True` or `group_by_alias=True`)

Additional processing options include:
- `unique`: Removes duplicate results (default is `True` for flat lists, `False` for grouped results)
- `keep_order`: Sorts results by their original position in the document

Sources: [autoscraper/auto_scraper.py:446-467]()

## Deduplication System

AutoScraper provides deduplication functionality through the `unique_hashable` function in `utils.py`. This function removes duplicate items while preserving the original order of items.

```mermaid
flowchart LR
    A["List with duplicates"] --> B["unique_hashable() function"]
    B --> C["Create OrderedDict.fromkeys()"]
    C --> D["Convert back to list"]
    D --> E["Deduplicated list (original order preserved)"]
```

For example, if the original list is `['apple', 'banana', 'apple', 'orange', 'banana']`, the deduplicated result will be `['apple', 'banana', 'orange']`.

Deduplication is applied:
- To the entire result list when using flat output format and `unique=True`
- Within each group when using dictionary output format and `unique=True`

Sources: [autoscraper/utils.py:22-24]()

## Result Formatting Options

AutoScraper provides several options for formatting the final results, controlled through parameters to the `get_result_similar`, `get_result_exact`, and `get_result` methods:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `grouped` | bool | `False` | If `True`, returns a dictionary with rule IDs as keys |
| `group_by_alias` | bool | `False` | If `True`, returns a dictionary with rule aliases as keys |
| `unique` | bool | Varies | If `True`, removes duplicate results |
| `keep_order` | bool | `False` | If `True`, maintains original document order |
| `keep_blank` | bool | `False` | If `True`, includes empty/blank results |
| `contain_sibling_leaves` | bool | `False` | If `True`, includes sibling leaves of target elements |

The table below shows the possible output formats based on the combinations of these parameters:

| `grouped` | `group_by_alias` | Output Format |
|-----------|-----------------|---------------|
| `False` | `False` | List of extracted text values |
| `True` | `False` | Dictionary with rule IDs as keys and lists of text values as values |
| `False` | `True` | Dictionary with rule aliases as keys and lists of text values as values |
| `True` | `True` | Dictionary with rule aliases as keys (takes precedence over rule IDs) |

Sources: [autoscraper/auto_scraper.py:469-543](), [autoscraper/auto_scraper.py:545-609](), [autoscraper/auto_scraper.py:611-669]()

## Example Result Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant AutoScraper
    participant Internal as "Internal Processing"
    
    User->>AutoScraper: get_result_similar(url, grouped=True, unique=True)
    AutoScraper->>Internal: _get_soup()
    Internal->>Internal: Apply scraping rules
    Internal->>Internal: Create ResultItem objects
    Internal->>Internal: Group by rule ID
    Internal->>Internal: Deduplicate within groups
    Internal->>AutoScraper: Processed results
    AutoScraper->>User: Dictionary of results
    
    User->>AutoScraper: get_result_exact(url, keep_order=True)
    AutoScraper->>Internal: _get_soup()
    Internal->>Internal: Apply scraping rules precisely
    Internal->>Internal: Create ResultItem objects
    Internal->>Internal: Sort by document position
    Internal->>Internal: Extract text values
    Internal->>Internal: Deduplicate
    Internal->>AutoScraper: Processed results
    AutoScraper->>User: List of results
```

Sources: [autoscraper/auto_scraper.py:529-543](), [autoscraper/auto_scraper.py:597-609]()

## Integration with Rule System

Result processing is closely integrated with AutoScraper's rule system. Each rule in the `stack_list` can have an optional `alias` attribute, which is used when grouping results with `group_by_alias=True`.

The `set_rule_aliases` method allows users to set aliases for rules after they have been created:

```mermaid
flowchart TD
    A["AutoScraper.set_rule_aliases(rule_aliases)"] --> B["Map rule_id to stack in stack_list"]
    B --> C["Iterate through rule_aliases dictionary"]
    C --> D["Set alias attribute for each matched rule"]
    D --> E["Rules now have custom aliases"]
    E --> F["group_by_alias=True will use these aliases"]
```

When results are processed with `group_by_alias=True`, the aliases are used as keys in the output dictionary instead of the automatically generated rule IDs.

Sources: [autoscraper/auto_scraper.py:703-719]()

## Common Processing Patterns

Here are some common patterns for result processing in AutoScraper:

1. **Simple list with deduplication**:
   ```python
   results = scraper.get_result_similar(url)
   # Returns: ['item1', 'item2', 'item3', ...]
   ```

2. **Grouped by rule ID**:
   ```python
   results = scraper.get_result_similar(url, grouped=True)
   # Returns: {'rule_abc1': ['item1', 'item2'], 'rule_xyz2': ['item3', 'item4'], ...}
   ```

3. **Grouped by alias with order preserved**:
   ```python
   scraper.set_rule_aliases({'rule_abc1': 'product_name', 'rule_xyz2': 'product_price'})
   results = scraper.get_result_similar(url, group_by_alias=True, keep_order=True)
   # Returns: {'product_name': ['item1', 'item2'], 'product_price': ['item3', 'item4'], ...}
   ```

4. **Both similar and exact results**:
   ```python
   similar, exact = scraper.get_result(url, unique=True)
   # Returns: (['similar1', 'similar2', ...], ['exact1', 'exact2', ...])
   ```

These patterns demonstrate the flexibility of AutoScraper's result processing system, allowing users to customize the output format to suit their specific needs.

Sources: [autoscraper/auto_scraper.py:469-669]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [autoscraper/__init__.py](autoscraper/__init__.py)
- [setup.py](setup.py)

</details>



This page provides essential information for developers who want to contribute to the AutoScraper library. It covers the project structure, development environment setup, and contribution workflow. For information about using AutoScraper in your projects, see [Usage Guide](#4) or [API Reference](#5).

## Project Structure

AutoScraper follows a simple, lightweight project structure that's easy to understand and modify.

```mermaid
graph TD
    subgraph "Root Project Structure"
        A["autoscraper/"] -->|"Main package"| A1["__init__.py"]
        A -->|"Core implementation"| A2["auto_scraper.py"]
        A -->|"Helper functions"| A3["utils.py"]
        B["setup.py"] -->|"Package configuration"| B1["Dependencies and metadata"]
        C[".gitignore"] -->|"Git configuration"| C1["Files to exclude"]
        D["README.md"] -->|"Documentation"| D1["Usage examples"]
    end
```

The main code is concentrated in two primary files:
- `auto_scraper.py`: Contains the `AutoScraper` class with core functionality
- `utils.py`: Contains utility functions for text processing and HTML manipulation

Sources: [autoscraper/__init__.py](), [setup.py](), [.gitignore]()

## Development Environment Setup

Setting up a development environment for AutoScraper is straightforward:

1. **Clone the repository**
   ```bash
   git clone https://github.com/alirezamika/autoscraper.git
   cd autoscraper
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies in development mode**
   ```bash
   pip install -e .
   ```

   This will install these dependencies as specified in [setup.py:29]():
   - requests
   - bs4 (BeautifulSoup)
   - lxml

4. **Additional development dependencies** (recommended)
   ```bash
   pip install pytest flake8 black
   ```

Sources: [setup.py]()

## Components Architecture for Developers

When developing features for AutoScraper, it's important to understand how the components interact. The following diagram outlines the key classes and their relationships:

```mermaid
graph TD
    subgraph "Code Entity Architecture"
        AS["AutoScraper class"] -->|"uses"| Utils["utils.py functions"]
        AS -->|"creates"| Stack["Stack objects"]
        AS -->|"stores"| StackList["stack_list"]
        AS -->|"uses"| ReqHeaders["request_headers"]
        
        Stack -->|"contains"| Content["content (tag paths)"]
        Stack -->|"contains"| WantedAttr["wanted_attr"]
        Stack -->|"contains"| Metadata["metadata (ids, hash)"]
        
        Utils -->|"defines"| TextNorm["normalize()"]
        Utils -->|"defines"| TextMatch["text_match()"]
        Utils -->|"defines"| UniqueStack["unique_stack_list()"]
        Utils -->|"defines"| GetNonRec["get_non_rec_text()"]
    end
```

### Development Flow

When implementing new features, this diagram shows how data flows through the code:

```mermaid
flowchart TD
    subgraph "Development Flow: Build Process"
        Build["build() method"] -->|"calls"| GetSoup["_get_soup()"]
        GetSoup -->|"returns"| Soup["BeautifulSoup object"]
        Build -->|"searches for"| WantedData["wanted_list matches"]
        WantedData -->|"for each match"| BuildStack["_build_stack()"]
        BuildStack -->|"creates"| Stack["Stack objects"]
        Stack -->|"added to"| StackList["stack_list"]
    end

    subgraph "Development Flow: Extraction Process"
        GetResult["get_result_similar()/get_result_exact()"] -->|"calls"| GetSoup2["_get_soup()"]
        GetSoup2 -->|"returns"| Soup2["BeautifulSoup object"]
        GetResult -->|"iterates through"| StoredStacks["stack_list"]
        StoredStacks -->|"applies each"| ResultWithStack["_get_result_with_stack()"]
        ResultWithStack -->|"produces"| Results["extracted data"]
        Results -->|"processed by"| CleanResult["_clean_result()"]
    end
```

Sources: [autoscraper/__init__.py]()

## Modifying Core Functionality

The `AutoScraper` class contains several methods that you might want to modify when contributing:

| Method | Purpose | Considerations |
|--------|---------|----------------|
| `build()` | Creates scraping rules from examples | Core learning algorithm |
| `get_result_similar()` | Extracts data using fuzzy matching | Performance-sensitive |
| `get_result_exact()` | Extracts data using exact matching | Precision-sensitive |
| `_build_stack()` | Creates the HTML path representation | Core algorithm component |
| `_get_result_with_stack()` | Applies rules to extract data | Performance-sensitive |

### Rule (Stack) Structure

Understanding the stack structure is crucial when developing new features:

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
        name: String
        attrs: Dictionary
        idx: Integer
    }
    
    Stack "1" *-- "many" ContentItem: contains
```

Sources: [autoscraper/__init__.py]()

## Contribution Workflow

When contributing to AutoScraper, follow these steps:

1. **Fork the repository** on GitHub
2. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes** ensuring they follow the code style
4. **Test your changes** thoroughly
5. **Commit your changes** with descriptive commit messages
6. **Push to your fork** and submit a pull request

### Code Style Guidelines

AutoScraper doesn't have strict style requirements documented, but following these practices is recommended:

- Use [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guidelines
- Write docstrings for new functions and classes
- Add comments for complex code
- Maintain the existing code structure pattern

## Testing

While the repository doesn't include a formal test suite, you should test any changes thoroughly:

1. **Manual testing**: Test your changes with various websites and data patterns
2. **Edge cases**: Consider how your changes handle unusual HTML structures
3. **Performance**: Check for any impact on scraping performance
4. **Backwards compatibility**: Ensure existing functionality remains intact

## Building and Distributing

AutoScraper uses `setuptools` for packaging and distribution. The package configuration is defined in [setup.py]().

### Building the Package

To build a distribution package:

```bash
python setup.py sdist bdist_wheel
```

### Version Management

When updating the version:

1. Update the version number in [setup.py:13]()
2. Update any relevant documentation
3. Create a new release on GitHub with release notes

The current version format is `MAJOR.MINOR.PATCH` (e.g., 1.1.14).

Sources: [setup.py]()

## Dependencies

AutoScraper depends on the following libraries:

| Library | Purpose | Usage in Code |
|---------|---------|---------------|
| `requests` | HTTP requests | Fetching webpage content |
| `bs4` (BeautifulSoup) | HTML parsing | Parsing and navigating HTML |
| `lxml` | XML/HTML processing | Used by BeautifulSoup as a parser |

Sources: [setup.py:29]()

## Package Distribution Information

AutoScraper is distributed on PyPI with the following metadata:

- **Name**: autoscraper
- **Current Version**: 1.1.14 (as of latest provided data)
- **Description**: A Smart, Automatic, Fast and Lightweight Web Scraper for Python
- **Python Requirement**: >=3.6

Sources: [setup.py:11-30]()
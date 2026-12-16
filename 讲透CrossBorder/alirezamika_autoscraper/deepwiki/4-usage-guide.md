<!-- source: DeepWiki mcp.deepwiki.com · repo alirezamika/autoscraper · page 4 Usage Guide · fetched 2026-11-17 -->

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


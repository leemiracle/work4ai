<!-- source: DeepWiki mcp.deepwiki.com · repo alirezamika/autoscraper · page 7 Development · fetched 2026-11-17 -->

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
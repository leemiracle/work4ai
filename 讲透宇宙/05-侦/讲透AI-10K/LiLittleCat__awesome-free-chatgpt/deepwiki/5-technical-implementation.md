<!-- source: DeepWiki mcp.deepwiki.com · repo LiLittleCat/awesome-free-chatgpt · page 5 Technical Implementation · fetched 2026-11-19 -->

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convert.py](convert.py)
- [urls.json](urls.json)

</details>



This document explains the technical architecture and implementation details of the Awesome Free ChatGPT repository. It covers how the repository is structured and the automated systems that maintain the URL collection. For specific details about the URL processing system, see [URL Processing System](#5.1), and for information about contributing to the repository, see [Contributing to the Repository](#5.2).

## Repository Architecture

The Awesome Free ChatGPT repository employs a straightforward but effective technical implementation centered around content curation and URL management. At its core, the repository organizes hundreds of free ChatGPT mirrors and alternatives through a centralized content management approach.

```mermaid
flowchart TD
    subgraph "Content Sources"
        README["README.md"]
        README_EN["README_en.md"]
    end

    subgraph "Processing"
        CONVERT["convert.py"]
    end

    subgraph "Generated Output"
        URLS_JSON["urls.json"]
    end

    README -- "Source of URLs" --> CONVERT
    CONVERT -- "Extract, clean, deduplicate" --> URLS_JSON
    README -- "Translated to" --> README_EN

    class README,CONVERT,URLS_JSON highlight;
```

The repository uses a simple content pipeline that processes manually curated entries in README.md into a machine-readable format. This design allows both human browsing and programmatic access to the mirror site URLs.

Sources: [convert.py:1-29](), [urls.json:1]()

## Core Components

The repository has three main technical components:

1. **Content Files**: Markdown files containing manually curated lists of ChatGPT mirrors and alternatives
2. **URL Processing Script**: Python script that extracts and processes URLs
3. **Generated URL Database**: JSON file containing clean, deduplicated URLs

```mermaid
classDiagram
    class README {
        +Markdown content
        +URL listings with categories
        +Mirror classifications
    }
    
    class ConvertScript {
        +extract_urls()
        +remove_trailing_slashes()
        +deduplicate_urls()
        +save_to_json()
    }
    
    class URLsJSON {
        +Array of unique URLs
    }
    
    README --> ConvertScript : provides raw URLs
    ConvertScript --> URLsJSON : generates
```

Sources: [convert.py:1-29](), [urls.json:1]()

## URL Processing Workflow

The repository maintains a collection of ChatGPT mirror URLs through a semi-automated process. URLs are first manually added to README.md with appropriate classification tags, then automatically extracted and processed by the conversion script.

```mermaid
flowchart LR
    A["Manual URL\nAddition to README.md"] --> B["convert.py\nExecution"]
    B --> C["URL Extraction\nvia Regex"]
    C --> D["URL Processing"]
    D --> E["Deduplication"]
    E --> F["urls.json\nGeneration"]
    
    subgraph "URL Processing"
        D1["Remove trailing /"]
        D2["Standardize format"]
        D --> D1
        D --> D2
    end
```

The script [convert.py]() performs several key operations:

1. Reads content from README.md until it reaches the section for defunct URLs (`### 🚫 已失效`)
2. Extracts URLs using regex pattern matching
3. Processes each URL by removing trailing slashes
4. Deduplicates the URL list
5. Writes the final list to urls.json in JSON array format

Sources: [convert.py:7-12](), [convert.py:14-15](), [convert.py:19-23](), [convert.py:27-28]()

## Technical Implementation Details

### URL Extraction Process

The URL extraction relies on regular expressions to identify valid URLs in the README.md file:

```mermaid
flowchart TD
    A["Read README.md content"] --> B["Split at '### 🚫 已失效'"]
    B --> C["Apply regex pattern to extract URLs"]
    C --> D["Process each URL"]
    D --> E["Generate urls.json"]
    
    subgraph "Regex URL Extraction"
        C1["Match http/https URLs"]
        C2["Stop at closing bracket"]
        C --> C1
        C --> C2
    end
```

The regex pattern used for URL extraction captures HTTP and HTTPS URLs up to the closing bracket:

```
http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+(?=\])
```

This ensures that only properly formatted URLs within Markdown links are captured.

Sources: [convert.py:14-15]()

### URL Deduplication Algorithm

The URL processing implements a simple but effective deduplication strategy:

```mermaid
flowchart LR
    A["Extract URL"] --> B["Remove trailing /"]
    B --> C{"URL in\nunique_urls?"}
    C -- "No" --> D["Add to unique_urls"]
    C -- "Yes" --> E["Skip URL"]
    D --> F["Next URL"]
    E --> F
```

This process ensures that each URL appears only once in the final JSON output, even if it appears multiple times in the README with different formatting or trailing slashes.

Sources: [convert.py:19-23]()

## File Structure

The repository has a minimal technical footprint with just a few key files:

| File | Purpose | Technical Role |
|------|---------|----------------|
| README.md | Primary content repository | Source of URL data in Chinese |
| README_en.md | English version of content | Alternative language interface |
| urls.json | Machine-readable URL collection | Programmatic access point |
| convert.py | URL extraction and processing | Automation script |

The repository intentionally maintains a simple structure to focus on content curation rather than complex technical implementation.

Sources: [convert.py:1-29](), [urls.json:1]()

## Data Structure

The `urls.json` file contains a straightforward JSON array of string URLs:

```
[
  "https://poe.com",
  "https://huggingface.co/chat",
  "https://chat.lmsys.org",
  ...
]
```

This simple data structure makes it easy for developers to consume the URL list programmatically for various applications, such as creating aggregators, testing tools, or alternative interfaces.

Sources: [urls.json:1]()

## Maintenance Workflow

The technical maintenance of the repository follows this workflow:

```mermaid
flowchart TB
    A["Contributor adds\nnew URL to README.md"] --> B["Pull Request Created"]
    B --> C["Maintainer Reviews"]
    C --> D["PR Merged"]
    D --> E["convert.py run\nmanually or via CI"]
    E --> F["urls.json updated"]
    
    G["URLs become inactive"] --> H["Moved to\n'已失效' section"]
    H --> I["These URLs\nno longer extracted"]
```

The repository relies on community contributions for discovery of new mirror sites, with technical processes to maintain the quality and accessibility of the URL collection.

Sources: [convert.py:10-11]()

## Integration with Other Systems

While the repository itself has minimal technical components, it serves as an integration point for various external systems:

```mermaid
flowchart LR
    A["Awesome Free ChatGPT\nRepository"] --> B["urls.json"]
    
    B --> C["External Consumers"]
    
    subgraph "External Consumers"
        C1["API Integrations"]
        C2["Browser Extensions"]
        C3["Mirror Aggregators"]
        C4["Availability Checkers"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

The repository provides a standardized data source that can be integrated into various tools and services requiring access to free ChatGPT mirrors.

Sources: [urls.json:1]()

## Technical Limitations

The current implementation has a few technical limitations:

1. URL extraction relies on specific Markdown formatting patterns
2. The conversion process is not automatically triggered on README updates
3. No automated validation of URL accessibility or functionality
4. Limited metadata about each URL beyond the URL itself

These limitations reflect the repository's focus on simple content curation rather than complex technical infrastructure.

Sources: [convert.py:14-15]()

## Summary

The Awesome Free ChatGPT repository employs a straightforward technical implementation focused on content curation and URL management. The system uses a manual content creation process combined with automated URL extraction to maintain a comprehensive collection of ChatGPT mirrors in both human-readable and machine-readable formats.

---


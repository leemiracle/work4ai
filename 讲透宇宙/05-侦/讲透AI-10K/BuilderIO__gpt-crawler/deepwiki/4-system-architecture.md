<!-- source: DeepWiki mcp.deepwiki.com · repo BuilderIO/gpt-crawler · page 4 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/core.ts](src/core.ts)
- [src/main.ts](src/main.ts)

</details>



This document provides a comprehensive overview of the GPT Crawler system architecture, detailing the core components, data flow, and deployment options. It explains how the different parts of the system work together to crawl websites and generate knowledge files for use with OpenAI's custom GPTs or assistants.

For information about configuration options, see [Configuration](#2.2). For details on deployment methods, see [Deployment Options](#3).

## System Overview

GPT Crawler is structured as a modular system built around a core crawling engine and data processor. The architecture follows a pipeline pattern where web content is crawled, processed, and formatted into suitable output files.

```mermaid
graph TD
    subgraph "Core Components"
        GPTCrawlerCore["GPTCrawlerCore"]
        Configuration["Configuration System"]
        Crawler["PlaywrightCrawler"]
        Writer["Output Writer"]
    end
    
    subgraph "Entry Points"
        CLI["Command Line Interface"]
        API["API Server"]
        Docker["Docker Container"]
    end
    
    subgraph "External Systems"
        Web["Websites"]
        OpenAI["OpenAI Custom GPT"]
    end
    
    CLI --> GPTCrawlerCore
    API --> GPTCrawlerCore
    Docker --> GPTCrawlerCore
    
    Configuration --> GPTCrawlerCore
    GPTCrawlerCore --> Crawler
    GPTCrawlerCore --> Writer
    
    Crawler <--> Web
    Writer --> OpenAI
```

Sources: [src/core.ts:243-266](). [package.json:5-7](), [src/main.ts:1-6]()

## Core Components

### GPTCrawlerCore Class

The `GPTCrawlerCore` class serves as the main interface for the crawling functionality. It encapsulates both crawling and writing operations and provides a simple API for other components to use.

```mermaid
classDiagram
    class GPTCrawlerCore {
        +Config config
        +constructor(Config config)
        +crawl() Promise~void~
        +write() Promise~PathLike~
    }
    
    GPTCrawlerCore --> "crawl()" : calls
    GPTCrawlerCore --> "write()" : calls
```

Sources: [src/core.ts:243-266]()

### Crawling Engine

The crawling engine is built on top of Crawlee's `PlaywrightCrawler`. It handles:
- Web page navigation and content extraction
- URL queue management
- Applying configuration options (selectors, matching, exclusion)
- Resource optimization through request filtering

The crawler processes each page according to the configuration provided, extracting content using CSS or XPath selectors and enqueueing additional links for crawling.

Sources: [src/core.ts:51-159]()

### Output Writer

The output writer processes the crawled data and generates JSON files that can be used with OpenAI's custom GPTs. Key features include:
- File size management to respect constraints
- Token counting to ensure outputs fit within model context limits
- Batching and splitting of content across multiple files when necessary

Sources: [src/core.ts:161-241]()

## Data Flow Architecture

The data flow in GPT Crawler follows a sequential pipeline pattern, from web crawling to output generation.

```mermaid
flowchart LR
    config["Configuration"] --> crawler["Crawler"]
    crawler --> web["Web Pages"]
    web --> extraction["Content Extraction"]
    extraction --> storage["Dataset Storage"]
    storage --> processing["Data Processing"]
    processing --> output["Output JSON Files"]
    output --> openai["OpenAI Platform"]
    
    subgraph "Web Crawling Phase"
        crawler
        web
        extraction
    end
    
    subgraph "Data Processing Phase"
        storage
        processing
        output
    end
```

Sources: [src/core.ts:51-159](), [src/core.ts:161-241]()

### Detailed Crawling Flow

```mermaid
flowchart TD
    start["Initialize Crawler"] --> config["Parse Configuration"]
    config --> setup["Setup PlaywrightCrawler"]
    setup --> urlCheck{"Is URL a Sitemap?"}
    
    urlCheck -->|Yes| downloadUrls["Download List of URLs"]
    urlCheck -->|No| addUrl["Add Initial URL"]
    
    downloadUrls --> addRequests["Add URLs to Request Queue"]
    addUrl --> runCrawler["Run Crawler"]
    addRequests --> runCrawler
    
    runCrawler --> processPage["Process Each Page"]
    
    subgraph "Page Processing"
        processPage --> waitSelector["Wait for Selector"]
        waitSelector --> extractHtml["Extract HTML Content"]
        extractHtml --> storeData["Store Data"]
        storeData --> customHandler["Execute Custom Handler"]
        customHandler --> enqueueLinks["Enqueue New Links"]
    end
```

Sources: [src/core.ts:51-159]()

### Output Generation Flow

```mermaid
flowchart TD
    start["Start Writing Process"] --> findFiles["Find JSON Files"]
    findFiles --> loopFiles["Process Each File"]
    
    subgraph "File Processing Loop"
        loopFiles --> readFile["Read File Content"]
        readFile --> checkSize["Check Size and Token Count"]
        checkSize -->|"Within Limits"| addToResults["Add to Current Results"]
        checkSize -->|"Exceeds Limits"| writeToFile["Write Batch to File"]
        writeToFile --> resetResults["Reset Current Results"]
        addToResults --> continueLoop["Continue to Next File"]
        resetResults --> continueLoop
    end
    
    loopFiles --> checkRemaining["Check Remaining Data"]
    checkRemaining -->|"Data Exists"| writeFinal["Write Final Batch"]
    checkRemaining -->|"No Data"| finish["Finish"]
    writeFinal --> finish
```

Sources: [src/core.ts:161-241]()

## Component Interactions

The following diagram illustrates how the different components interact during the crawling and writing process:

```mermaid
sequenceDiagram
    participant EntryPoint as "Entry Point (CLI/Server/Docker)"
    participant Core as "GPTCrawlerCore"
    participant Crawler as "PlaywrightCrawler"
    participant Web as "Web Pages"
    participant Storage as "Dataset Storage"
    participant Writer as "Output Writer"
    
    EntryPoint->>Core: Initialize with config
    EntryPoint->>Core: Call crawl()
    Core->>Crawler: Configure and start
    
    loop For each URL
        Crawler->>Web: Request page
        Web-->>Crawler: Return HTML
        Crawler->>Crawler: Extract content
        Crawler->>Storage: Store page data
    end
    
    EntryPoint->>Core: Call write()
    Core->>Writer: Process data
    Writer->>Storage: Read stored data
    Storage-->>Writer: Return datasets
    Writer->>Writer: Process and format
    Writer-->>Core: Return output file path
    Core-->>EntryPoint: Return output file path
```

Sources: [src/core.ts:243-266](), [src/main.ts:1-6]()

## Code Structure and Implementation Details

### Core Module

The `src/core.ts` file contains the main functionality of GPT Crawler, implementing:

1. The `GPTCrawlerCore` class - a wrapper around the main crawling and writing functions
2. The `crawl` function - configures and runs the PlaywrightCrawler
3. The `write` function - processes stored data and outputs formatted JSON files
4. Helper functions like `getPageHtml` and `waitForXPath`

The core module validates configuration against a schema and uses Playwright for browser automation.

Sources: [src/core.ts:1-267]()

### Entry Points

GPT Crawler provides multiple entry points:

1. **Command Line Interface (CLI)**: Allows users to run the crawler from the command line
2. **API Server**: Exposes crawler functionality via HTTP endpoints
3. **Direct Import**: The `GPTCrawlerCore` class can be imported and used programmatically
4. **Main Script**: Simple script that runs the crawler with default configuration

The simplest entry point is the main script that demonstrates the basic usage:

```mermaid
graph LR
    Main["main.ts"] -->|imports| DefaultConfig["defaultConfig"]
    Main -->|calls| Crawl["crawl()"]
    Main -->|calls| Write["write()"]
```

Sources: [src/main.ts:1-6](), [package.json:5-7](), [package.json:43-56]()

## Dependencies and External Systems

GPT Crawler relies on several key dependencies:

1. **Playwright**: For headless browser automation
2. **Crawlee**: For web crawling infrastructure
3. **gpt-tokenizer**: For calculating token counts
4. **Express**: For the API server implementation
5. **Commander**: For CLI argument parsing

```mermaid
graph TD
    subgraph "GPT Crawler"
        Core["GPTCrawlerCore"]
        CLI["CLI Interface"]
        Server["API Server"]
    end
    
    subgraph "External Dependencies"
        Playwright["Playwright Browser"]
        Crawlee["Crawlee Framework"]
        Express["Express Framework"]
        Commander["Commander.js"]
        Tokenizer["gpt-tokenizer"]
    end
    
    Core --> Crawlee
    Core --> Playwright
    Core --> Tokenizer
    CLI --> Commander
    Server --> Express
```

Sources: [package.json:9-22]()

## Deployment Architecture

GPT Crawler supports three primary deployment methods, each with its own architecture pattern:

1. **Local CLI Usage**: Running the crawler locally via the npm CLI command
2. **Docker Container**: Running the crawler in an isolated Docker environment
3. **API Server**: Running the crawler as a server that accepts HTTP requests

```mermaid
graph TD
    subgraph "Deployment Options"
        CLI["Local CLI Usage"]
        Docker["Docker Container"]
        Server["API Server"]
    end
    
    subgraph "Underlying System"
        Core["GPT Crawler Core"]
    end
    
    CLI --> Core
    Docker --> Core
    Server --> Core
    
    User["User"] --> CLI
    User --> Docker
    User --> Server
    
    Core --> Output["JSON Output Files"]
    Output --> OpenAI["OpenAI Platform"]
```

Sources: [package.json:43-56]()

## Configuration System

The configuration system is central to GPT Crawler's functionality. It controls the behavior of both the crawler and the output writer:

```mermaid
graph TD
    ConfigSchema["configSchema"] --> Config["Config Type"]
    UserConfig["User-provided Config"] --> Validation["Schema Validation"]
    DefaultConfig["defaultConfig"] --> GPTCrawlerCore["GPTCrawlerCore"]
    Validation --> GPTCrawlerCore
    
    GPTCrawlerCore --> Crawler["Web Crawler"]
    GPTCrawlerCore --> Writer["Output Writer"]
    
    Crawler --> CrawlerOptions["Crawler Options"]
    Writer --> WriterOptions["Writer Options"]
    
    subgraph "Configuration Options"
        CrawlerOptions
        WriterOptions
    end
```

Key configuration options include:
- URL and crawling patterns
- Page selectors for content extraction
- Resource exclusions
- Crawling limits (max pages)
- Output size and token limits
- Custom handlers

Sources: [src/core.ts:51-52](), [src/main.ts:1]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo BuilderIO/gpt-crawler · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)

</details>



GPT Crawler is a specialized web crawling tool designed to extract content from websites and generate knowledge files for creating custom GPTs or Assistants on the OpenAI platform. This document provides a high-level introduction to the system, its architecture, and its primary workflow.

## What is GPT Crawler?

GPT Crawler is a Node.js application that crawls specified websites, extracts content using configurable selectors, and produces a structured JSON output that can be uploaded to OpenAI to create custom GPTs or Assistants with domain-specific knowledge.

Sources: 
- [package.json:2-8]()
- [README.md:1-4]()
- [README.md:8-20]()

## System Architecture

The following diagram illustrates the high-level architecture of GPT Crawler:

```mermaid
graph TD
    subgraph "Core Components"
        Core["GPTCrawlerCore"]
        Config["Configuration (src/config.ts)"]
        Crawler["PlaywrightCrawler"]
        Writer["Output Writer"]
    end
    
    subgraph "User Interfaces"
        CLI["CLI (src/cli.js)"]
        Server["API Server (src/server.js)"]
        Docker["Docker Container (containerapp)"]
    end
    
    subgraph "External Systems"
        Web["Target Websites"]
        OpenAI["OpenAI Platform"]
    end
    
    CLI --> Core
    Server --> Core
    Docker --> Core
    
    Core --> Config
    Core --> Crawler
    Core --> Writer
    
    Crawler --> Web
    Writer --> Output["output.json"]
    Output --> OpenAI
```

GPT Crawler is built around a core engine that handles the crawling process, content extraction, and output generation. Users can interact with the system through three different interfaces: a command-line interface, an API server, or a Docker container.

Sources:
- [package.json:6-7]()
- [package.json:47-50]()
- [README.md:33-37]()
- [README.md:94-115]()

## Data Flow

The following diagram shows how data flows through the GPT Crawler system:

```mermaid
flowchart LR
    Configure["Configure (config.ts)"] --> Run["Run Crawler"]
    Run --> Crawl["Crawl Websites"]
    Crawl --> Extract["Extract Content"]
    Extract --> Generate["Generate output.json"]
    Generate --> Upload["Upload to OpenAI"]
    Upload --> Create["Create GPT/Assistant"]
```

1. **Configure**: Set up the crawler by editing the configuration file to specify URLs, selectors, and crawling parameters
2. **Run**: Execute the crawler using one of the available interfaces
3. **Crawl**: The system visits web pages according to the configured parameters
4. **Extract**: Content is extracted from each page using the specified selectors
5. **Generate**: An `output.json` file is created containing the structured content
6. **Upload**: The output file is uploaded to OpenAI
7. **Create**: A custom GPT or Assistant is created using the uploaded knowledge

Sources:
- [README.md:52-64]()
- [README.md:117-145]()

## Configuration Options

GPT Crawler is highly configurable through its configuration file. Key options include:

| Option | Description |
|--------|-------------|
| `url` | Starting URL for the crawl |
| `match` | Pattern to match against links for crawling |
| `selector` | CSS selector to extract content |
| `maxPagesToCrawl` | Limit on the number of pages to crawl |
| `resourceExclusions` | File types to exclude from crawling |
| `maxFileSize` | Maximum size of the output file |
| `maxTokens` | Maximum number of tokens in the output |

Sources:
- [README.md:66-90]()

## Deployment Options

GPT Crawler can be deployed and used in three primary ways:

1. **Local CLI Usage**: Run directly via command line using `npm start`
2. **Docker Container**: Run in a containerized environment using the provided Docker configuration
3. **API Server**: Run as an API server and interact with it through the `/crawl` endpoint

For more details on deployment options, see [Deployment Options](#3).

Sources:
- [README.md:33-49]()
- [README.md:94-115]()
- [package.json:43-56]()

## Example Use Case

An example use case is the [Builder.io assistant](https://chat.openai.com/g/g-kywiqipmR-builder-io-assistant), which was created by crawling the Builder.io documentation using GPT Crawler. This custom GPT can answer specific questions about how to use and integrate Builder.io, demonstrating how GPT Crawler can transform website content into a specialized AI assistant.

Sources:
- [README.md:22-31]()

## Next Steps

To start using GPT Crawler, refer to [Getting Started](#2) for installation and basic usage instructions. For more detailed information about specific aspects of the system, see:

- [Purpose and Features](#1.1): Core functionality and key features
- [Installation](#1.2): Installation and setup instructions
- [Configuration](#2.2): Detailed configuration options
- [Output Format](#2.3): Structure of output files and how to use them with OpenAI
- [System Architecture](#4): In-depth technical architecture

---


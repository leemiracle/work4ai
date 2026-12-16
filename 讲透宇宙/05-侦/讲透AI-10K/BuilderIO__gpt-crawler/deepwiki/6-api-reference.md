<!-- source: DeepWiki mcp.deepwiki.com · repo BuilderIO/gpt-crawler · page 6 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/core.ts](src/core.ts)
- [src/server.ts](src/server.ts)
- [swagger.js](swagger.js)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the programmable interfaces of the GPT Crawler system. It covers all the available APIs that developers can use to interact with the system programmatically, whether through direct code integration, HTTP requests, or command-line interactions.

For information about how to configure the crawler, see [Configuration](#2.2). For deployment options, see [Deployment Options](#3).

## API Components Overview

The GPT Crawler system offers three main interfaces for programmatic interaction:

```mermaid
graph TD
    subgraph "API Surface"
        CoreAPI["GPTCrawlerCore Class"]
        ServerAPI["REST API Server"]
        CLIAPI["Command Line Interface"]
    end
    
    subgraph "Implementation"
        CoreAPI -->|"implements"| CoreFunctions["crawl() & write()"]
        ServerAPI -->|"exposes"| Endpoint["/crawl Endpoint"]
        CLIAPI -->|"provides"| Options["CLI Options"]
    end
    
    Endpoint -->|"uses"| CoreAPI
    Options -->|"calls"| CoreFunctions
    
    User1["Programmatic User"] -->|"instantiates"| CoreAPI
    User2["API Client"] -->|"HTTP POST"| Endpoint
    User3["Terminal User"] -->|"commands"| CLIAPI
```

Sources: [src/core.ts:243-266](). [src/server.ts:1-44](). [src/cli.ts:1-97]().

## Core API

The Core API is the fundamental programmatic interface for the GPT Crawler system, implemented as the `GPTCrawlerCore` class.

### GPTCrawlerCore Class

This class provides the main functionality for crawling websites and generating output files.

```mermaid
classDiagram
    class GPTCrawlerCore {
        +Config config
        +constructor(config: Config)
        +crawl() Promise~void~
        +write() Promise~PathLike~
    }
    
    class Config {
        +string url
        +string|string[] match
        +string selector
        +number maxPagesToCrawl
        +string outputFileName
        +... other options
    }
    
    GPTCrawlerCore --* Config : contains
```

Sources: [src/core.ts:243-266]().

#### Constructor

```typescript
constructor(config: Config)
```

Creates a new instance of the GPTCrawlerCore with the specified configuration.

**Parameters:**
- `config`: A configuration object that follows the Config schema

**Example Usage:**
```javascript
import GPTCrawlerCore from './core.js';

const crawler = new GPTCrawlerCore({
  url: 'https://example.com',
  match: '**/*.html',
  selector: 'body',
  maxPagesToCrawl: 50,
  outputFileName: 'output.json'
});
```

Sources: [src/core.ts:246-248]().

#### Methods

##### crawl()

```typescript
async crawl(): Promise<void>
```

Initiates the crawling process according to the configuration provided to the constructor.

**Returns:** A Promise that resolves when crawling is complete.

**Example Usage:**
```javascript
await crawler.crawl();
```

Sources: [src/core.ts:250-252]().

##### write()

```typescript
async write(): Promise<PathLike>
```

Processes the crawled data and writes it to an output file.

**Returns:** A Promise that resolves with the path to the output file.

**Example Usage:**
```javascript
const outputFilePath = await crawler.write();
console.log(`Output written to: ${outputFilePath}`);
```

Sources: [src/core.ts:254-263]().

### Utility Functions

In addition to the GPTCrawlerCore class, the core API includes several utility functions:

#### getPageHtml()

```typescript
function getPageHtml(page: Page, selector = "body"): Promise<string>
```

Extracts text content from a page based on a CSS selector or XPath.

**Parameters:**
- `page`: A Playwright Page object
- `selector`: CSS selector or XPath (default: "body")

**Returns:** A Promise that resolves to the extracted text.

Sources: [src/core.ts:13-32]().

#### waitForXPath()

```typescript
async function waitForXPath(page: Page, xpath: string, timeout: number): Promise<void>
```

Waits for an element matching the specified XPath to appear in the page.

**Parameters:**
- `page`: A Playwright Page object
- `xpath`: The XPath expression to match
- `timeout`: Maximum time to wait in milliseconds

Sources: [src/core.ts:34-49]().

#### crawl()

```typescript
async function crawl(config: Config): Promise<void>
```

Standalone function that performs the crawling operation.

**Parameters:**
- `config`: A configuration object that follows the Config schema

Sources: [src/core.ts:51-159]().

#### write()

```typescript
async function write(config: Config): Promise<PathLike>
```

Standalone function that processes crawled data and writes it to output files.

**Parameters:**
- `config`: A configuration object that follows the Config schema

**Returns:** The path to the output file.

Sources: [src/core.ts:161-241]().

## Server API

The Server API provides HTTP endpoints for interacting with the GPT Crawler system.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Server as "Express Server"
    participant Core as "GPTCrawlerCore"
    participant Storage as "Data Storage"
    
    Client->>Server: POST /crawl (with config JSON)
    Server->>Server: Validate config
    Server->>Core: new GPTCrawlerCore(config)
    Server->>Core: crawler.crawl()
    Core->>Storage: Store crawled data
    Server->>Core: crawler.write()
    Core->>Storage: Read stored data
    Core-->>Server: Return output file path
    Server->>Storage: Read output file
    Server-->>Client: Return JSON response
```

Sources: [src/server.ts:1-44]().

### Server Setup

The API server is implemented using Express and runs on port 3000 by default. It includes Swagger documentation available at the `/api-docs` endpoint.

```typescript
// Server configuration
const port = Number(process.env.API_PORT) || 3000;
const hostname = process.env.API_HOST || "localhost";
```

Sources: [src/server.ts:14-16](), [src/server.ts:40-42]().

### Endpoints

#### POST /crawl

Accepts a configuration object, runs the crawler, and returns the crawled data.

**Request Format:**
- Content-Type: `application/json`
- Body: A JSON object conforming to the Config schema

**Response Format:**
- Content-Type: `application/json`
- Body: The JSON output file containing the crawled data

**Example Request:**
```json
{
  "url": "https://example.com",
  "match": "**/*.html",
  "selector": "body",
  "maxPagesToCrawl": 50,
  "outputFileName": "output.json"
}
```

**Status Codes:**
- `200 OK`: Successfully crawled and returned data
- `500 Internal Server Error`: Error occurred during crawling

Sources: [src/server.ts:23-38]().

## CLI Options

The Command Line Interface provides a terminal-based way to interact with the GPT Crawler system.

```mermaid
flowchart LR
    subgraph "CLI Flow"
        Start["gpt-crawler Command"] --> ParseOptions["Parse CLI Options"]
        ParseOptions --> CheckRequired{"Required Options\nProvided?"}
        CheckRequired -->|"Yes"| ConfigObj["Create Config Object"]
        CheckRequired -->|"No"| Interactive["Interactive Prompt"]
        Interactive --> ConfigObj
        ConfigObj --> CallCrawl["Call crawl()"]
        CallCrawl --> CallWrite["Call write()"]
    end
```

Sources: [src/cli.ts:1-97]().

### Available Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--url <string>` | `-u` | The first URL of the website to crawl | "" |
| `--match <string>` | `-m` | The URL pattern to match | "" |
| `--selector <string>` | `-s` | The CSS selector to match | "" |
| `--maxPagesToCrawl <number>` | `-m` | The maximum number of pages to crawl | "50" |
| `--outputFileName <string>` | `-o` | The name of the output file | "output.json" |

Sources: [src/cli.ts:85-95]().

### Interactive Mode

If the required options (`url`, `match`, or `selector`) are not provided, the CLI enters interactive mode and prompts the user for the missing information.

**Example Interactive Prompts:**
```
What is the first URL of the website you want to crawl?
What is the URL pattern you want to match?
What is the CSS selector you want to match?
```

Sources: [src/cli.ts:41-74]().

### Command Execution

After gathering all the required configuration options, the CLI:

1. Creates a Config object
2. Calls the `crawl()` function
3. Calls the `write()` function to process and save the results

Sources: [src/cli.ts:76-77]().

## API Integration Patterns

The following diagram illustrates how the different API components interact with each other and can be integrated into various applications:

```mermaid
graph TD
    subgraph "API Components"
        Core["GPTCrawlerCore Class"]
        Server["Express API Server"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Integration Options"
        NodeApp["Node.js Application"]
        WebApp["Web Application"]
        Terminal["Terminal"]
        Container["Docker Container"]
    end
    
    NodeApp -->|"import/require"| Core
    WebApp -->|"HTTP POST"| Server
    Terminal -->|"command"| CLI
    Container -->|"executes"| Core
    
    Core -->|"crawl()"| Crawling["Crawling Process"]
    Core -->|"write()"| Output["Output Generation"]
    Server -->|"instantiates"| Core
    CLI -->|"calls functions"| Core
    
    Output -->|"produces"| JSON["output.json"]
    JSON -->|"uploaded to"| OpenAI["OpenAI Platform"]
```

Sources: [src/core.ts:243-266](), [src/server.ts:23-38](), [src/cli.ts:76-77]().

This reference provides a comprehensive guide to programmatically interacting with the GPT Crawler system through its various interfaces. For more specific details about each component, refer to the appropriate subsections.

---


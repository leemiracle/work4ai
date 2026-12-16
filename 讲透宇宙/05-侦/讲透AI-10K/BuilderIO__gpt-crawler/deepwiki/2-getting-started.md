<!-- source: DeepWiki mcp.deepwiki.com · repo BuilderIO/gpt-crawler · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.ts](config.ts)
- [src/main.ts](src/main.ts)

</details>



This document provides a comprehensive entry point for users to start using GPT Crawler, a tool for crawling websites and generating knowledge files for custom GPTs. It covers installation, basic configuration, and running your first crawl. For detailed usage instructions, see [Basic Usage](#2.1). For advanced configuration options, see [Configuration](#2.2). For information about the output format and how to use it with OpenAI, see [Output Format](#2.3).

## Installation

Before using GPT Crawler, ensure you have Node.js version 16 or higher installed on your system.

### Local Installation

1. Clone the repository:
   ```sh
   git clone https://github.com/builderio/gpt-crawler
   ```

2. Install dependencies:
   ```sh
   npm i
   ```

Sources: [README.md:36-48]()

## Quick Start

The fastest way to get started with GPT Crawler is to modify the default configuration file and run the crawler:

1. Open `config.ts` and edit the following properties:
   - `url`: The starting URL for your crawl
   - `match`: Pattern to match for links to crawl
   - `maxPagesToCrawl`: Maximum number of pages to crawl

   Example configuration:
   ```ts
   export const defaultConfig: Config = {
     url: "https://www.builder.io/c/docs/developers",
     match: "https://www.builder.io/c/docs/**",
     maxPagesToCrawl: 50,
     outputFileName: "output.json",
   };
   ```

2. Run the crawler:
   ```sh
   npm start
   ```

3. Once the crawl is complete, you'll find the generated knowledge base in `output.json` at the root of the project.

Sources: [README.md:50-64](), [config.ts:3-9]()

## Core Concepts

### GPT Crawler Execution Flow

```mermaid
flowchart TD
    subgraph "Configuration"
        defaultConfig["defaultConfig (config.ts)"] -->|"imported by"| mainTS["main.ts"]
    end
    
    subgraph "Execution Flow"
        mainTS -->|"calls"| crawlFunc["crawl() (core.ts)"]
        crawlFunc -->|"configures"| crawler["PlaywrightCrawler"]
        crawler -->|"visits"| websites["Target Websites"]
        websites -->|"content extracted via"| selectors["CSS/XPath selectors"]
        selectors -->|"data stored in"| dataset["Dataset Storage"]
        
        mainTS -->|"calls after crawling"| writeFunc["write() (core.ts)"]
        dataset -->|"read by"| writeFunc
        writeFunc -->|"generates"| outputJSON["output.json"]
    end
    
    outputJSON -->|"uploaded to"| openai["OpenAI Platform"]
    openai -->|"creates"| customGPT["Custom GPT/Assistant"]
```

Sources: [src/main.ts:1-5](), [config.ts:3-9]()

### System Components Interaction

```mermaid
flowchart TD
    subgraph "Entry Points"
        cli["CLI (npm start)"] -->|"executes"| mainTS["main.ts"]
        docker["Docker Container"] -->|"executes"| containerMain["containerapp/main.ts"]
        api["API Server"] -->|"handles"| crawlEndpoint["/crawl endpoint"]
    end
    
    subgraph "Core Components"
        mainTS -->|"calls"| crawlFunc["crawl() function"]
        containerMain -->|"calls"| crawlFunc
        crawlEndpoint -->|"calls"| crawlFunc
        
        crawlFunc -->|"uses"| configObj["Config object"]
        configObj -->|"defines"| crawlParams["Crawl parameters: url, match, selector, maxPagesToCrawl"]
        
        crawlFunc -->|"creates"| playwrightCrawler["PlaywrightCrawler instance"]
        playwrightCrawler -->|"crawls"| websites["Target Websites"]
        
        mainTS -->|"calls"| writeFunc["write() function"]
        containerMain -->|"calls"| writeFunc
        crawlEndpoint -->|"calls"| writeFunc
        
        writeFunc -->|"reads from"| storage["Dataset Storage"]
        writeFunc -->|"creates"| outputJSON["output.json"]
    end
```

Sources: [src/main.ts:1-5]()

## Running Options

GPT Crawler can be run in three different ways, depending on your needs:

### Running Option Comparison

| Method | Use Case | Command | Configuration |
|--------|----------|---------|---------------|
| CLI | Local development, simple crawls | `npm start` | Edit `config.ts` |
| Docker | Isolated environment, CI/CD | `docker-compose up` | Edit `containerapp/config.ts` |
| API Server | Remote access, integration with other services | `npm run start:server` | POST to `/crawl` endpoint |

### 1. Command Line Interface

The simplest method is to run GPT Crawler locally via the command line:

```sh
npm start
```

This executes `src/main.ts` which:
1. Imports the default configuration from `config.ts`
2. Calls the `crawl()` function to perform the web crawling
3. Calls the `write()` function to generate the output.json file

Sources: [src/main.ts:1-5](), [README.md:93-97]()

### 2. Docker Container

For running in a containerized environment:

```sh
cd containerapp
# Edit containerapp/config.ts as needed
docker-compose up
```

The output will be generated in the `data` folder within the containerapp directory.

Sources: [README.md:101-103]()

### 3. API Server

To run GPT Crawler as an API server:

```sh
npm run start:server
```

This starts an Express server on port 3000 (by default) with a `/crawl` endpoint that accepts configuration as a JSON payload.

You can access the API documentation at `/api-docs` which is served using Swagger.

Sources: [README.md:105-115]()

## Next Steps: Using the Output

After successfully generating your `output.json` file, you can use it to create a custom GPT or assistant:

### Creating a Custom GPT

1. Go to [https://chat.openai.com/](https://chat.openai.com/)
2. Click your name in the bottom left corner
3. Choose "My GPTs" in the menu
4. Choose "Create a GPT"
5. Choose "Configure"
6. Under "Knowledge" choose "Upload a file" and upload your generated output.json

### Creating a Custom Assistant

1. Go to [https://platform.openai.com/assistants](https://platform.openai.com/assistants)
2. Click "+ Create"
3. Choose "upload" and upload your generated output.json file

If you encounter an error about the file being too large, you can use the `maxFileSize` or `maxTokens` configuration options to reduce the output size.

Sources: [README.md:117-145]()

---


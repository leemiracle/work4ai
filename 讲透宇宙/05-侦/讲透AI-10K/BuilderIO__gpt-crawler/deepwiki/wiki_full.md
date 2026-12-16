# Page: Overview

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

# Page: Purpose and Features

# Purpose and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Introduction

GPT Crawler is a specialized web crawling tool designed to extract content from websites and generate knowledge files for creating custom GPTs (Generative Pre-trained Transformers) and assistants on OpenAI's platform. This document outlines the core purpose and key features of the GPT Crawler tool.

For installation instructions, see [Installation](#1.2). For basic usage and getting started, see [Basic Usage](#2.1).

Sources: [README.md:1-4](), [package.json:8]()

## Core Purpose

GPT Crawler addresses the challenge of training custom GPTs and assistants with website content. It automates the process of:

1. Crawling websites from a starting URL
2. Extracting relevant text content based on CSS selectors
3. Processing and formatting the content to meet OpenAI's requirements
4. Generating output files ready for upload to the OpenAI platform

The end result allows users to create AI assistants with specific knowledge about documentation, product information, or any content available on the web.

```mermaid
flowchart TD
    subgraph "GPT Crawler System"
        direction TB
        WebCrawling["Web Crawling"] --> ContentExtraction["Content Extraction"]
        ContentExtraction --> DataProcessing["Data Processing"]
        DataProcessing --> OutputGeneration["Output Generation"]
    end
    
    subgraph "Input Sources"
        direction TB
        Website["Website Content"] --> WebCrawling
        ConfigFile["Configuration File"] --> WebCrawling
    end
    
    subgraph "Output Targets"
        direction TB
        OutputGeneration --> OutputJSON["output.json"]
        OutputJSON --> CustomGPT["OpenAI Custom GPT"]
        OutputJSON --> CustomAssistant["OpenAI Assistant"]
    end
```

Sources: [README.md:2-4](), [README.md:22-31](), [README.md:117-145]()

## Key Features

### 1. Configurable Web Crawling

GPT Crawler offers flexible configuration options to define crawling behavior:

- Starting URL and pattern matching for link traversal
- Content selection via CSS selectors
- Crawl depth and page limits
- Resource exclusions and file size limitations
- Token count management

```mermaid
graph TD
    subgraph "Configuration Options"
        direction TB
        url["url: Starting Point"] 
        match["match: URL Pattern"]
        selector["selector: CSS Selector"]
        maxPages["maxPagesToCrawl: Limit"]
        exclusions["resourceExclusions: Skip Files"]
        maxSize["maxFileSize: Size Limit"]
        maxTokens["maxTokens: Token Limit"]
    end
    
    subgraph "Implementation"
        direction TB
        ConfigSchema["configSchema in src/config.ts"]
        DefaultConfig["defaultConfig"]
        UserConfig["User config.ts"]
    end
    
    ConfigSchema --> url
    ConfigSchema --> match
    ConfigSchema --> selector
    ConfigSchema --> maxPages
    ConfigSchema --> exclusions
    ConfigSchema --> maxSize
    ConfigSchema --> maxTokens
    
    UserConfig --> GPTCrawlerCore["GPTCrawlerCore class"]
```

Sources: [README.md:50-90]()

### 2. Multiple Deployment Options

GPT Crawler can be deployed and run in three different ways:

| Deployment Method | Use Case | Entry Point |
|-------------------|----------|-------------|
| Local CLI | Quick local execution | `npm start` or `npm run start:cli` |
| Docker Container | Isolated environment execution | Docker container with mounted volume |
| API Server | Service-oriented integration | Express server with `/crawl` endpoint |

```mermaid
flowchart TD
    User["User"] -->|"Choose Deployment"| DeploymentOption["Deployment Option"]
    
    DeploymentOption -->|"Option 1"| LocalCLI["Local CLI"]
    DeploymentOption -->|"Option 2"| DockerContainer["Docker Container"]
    DeploymentOption -->|"Option 3"| APIServer["API Server"]
    
    LocalCLI -->|"src/cli.js + src/main.js"| CLIExecution["Execute Crawler"]
    DockerContainer -->|"containerapp/config.ts"| ContainerExecution["Execute in Container"]
    APIServer -->|"POST /crawl"| APIExecution["Execute via API"]
    
    CLIExecution --> OutputFile["output.json"]
    ContainerExecution --> OutputFile
    APIExecution --> OutputFile
    
    OutputFile -->|"Upload to"| OpenAI["OpenAI Platform"]
```

Sources: [README.md:93-114](), [package.json:43-56]()

### 3. Content Processing and Optimization

GPT Crawler intelligently processes crawled content:

- Extracts text from specified DOM elements
- Follows links matching configured patterns
- Excludes specified resource types
- Manages file size and token count limitations
- Formats output for optimal use with OpenAI's platform

```mermaid
graph TD
    subgraph "Content Processing Flow"
        direction TB
        Crawl["crawl() Method"] -->|"Uses"| PlaywrightCrawler["PlaywrightCrawler"]
        PlaywrightCrawler -->|"Processes"| RequestHandler["requestHandler"]
        RequestHandler -->|"Extracts with"| Selector["CSS/XPath Selector"]
        RequestHandler -->|"Follows Links via"| EnqueueLinks["enqueueLinks"]
        
        RequestHandler -->|"Stores in"| Dataset["Dataset Storage"]
        Dataset -->|"Processed by"| Write["write() Method"]
        Write -->|"Generates"| OutputJSON["output.json"]
    end
```

Sources: [README.md:65-90]()

### 4. OpenAI Integration

GPT Crawler generates output specifically formatted for OpenAI's platform:

- Creates JSON files ready for direct upload
- Supports both custom GPT creation via the ChatGPT interface
- Supports assistant creation via the OpenAI API
- Manages token and file size limitations to meet OpenAI's requirements

```mermaid
flowchart LR
    Output["output.json"] -->|"Upload to"| OpenAI["OpenAI Platform"]
    OpenAI -->|"Create"| GPT["Custom GPT"]
    OpenAI -->|"Create"| Assistant["Custom Assistant"]
    
    GPT -->|"Access via"| ChatGPT["chat.openai.com"]
    Assistant -->|"Access via"| API["OpenAI API"]
```

Sources: [README.md:117-145]()

## Technical Architecture

The GPT Crawler system is built with modern JavaScript/TypeScript technologies. The core architecture consists of:

- **GPTCrawlerCore**: Central class handling crawling and output generation
- **Configuration System**: Schema-based configuration using TypeScript types
- **Crawling Engine**: Built on Crawlee and Playwright for robust web crawling
- **Output Generation**: Processing crawled data into OpenAI-compatible format

```mermaid
graph TD
    subgraph "System Architecture"
        direction TB
        Config["Configuration Schema"] -->|"Configures"| Core["GPTCrawlerCore"]
        Core -->|"Uses"| Crawler["PlaywrightCrawler"]
        Crawler -->|"Extracts"| Content["Page Content"]
        Content -->|"Stored in"| Storage["Dataset Storage"]
        Storage -->|"Processed by"| Writer["Output Writer"]
        Writer -->|"Generates"| Output["output.json"]
    end
    
    subgraph "Entry Points"
        direction TB
        CLI["CLI (cli.ts)"] -->|"Instantiates"| Core
        Server["API Server"] -->|"Instantiates"| Core
        Docker["Docker Container"] -->|"Instantiates"| Core
    end
```

Sources: [package.json:9-22]()

## Benefits and Use Cases

GPT Crawler enables several key use cases:

1. **Documentation Assistants**: Create custom GPTs that understand your product documentation
2. **Knowledge Base Agents**: Turn your support or knowledge base into an interactive assistant
3. **Content-Specific Assistants**: Create specialized assistants for websites, blogs, or other web content
4. **API Documentation Helpers**: Build assistants that understand and can explain your API documentation

In the provided example from the README, a custom GPT was created to help answer questions about Builder.io by crawling its documentation.

Sources: [README.md:22-31]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides detailed instructions for installing and setting up GPT Crawler, a utility designed to crawl websites and generate knowledge files for creating custom GPTs or assistants. For information about basic usage after installation, see [Basic Usage](#2.1). For configuration options, see [Configuration](#2.2).

## System Requirements

Before installing GPT Crawler, ensure your system meets the following requirements:

- Node.js version 16 or higher
- npm (comes with Node.js)
- Internet connection
- Sufficient disk space (at least 500MB for dependencies)

Sources: [package.json:1-60](), [README.md:38-38]()

## Installation Methods Overview

GPT Crawler can be installed and run in three different ways, depending on your requirements and environment:

```mermaid
flowchart TD
    UserSystem["User System"] --> InstallMethod{"Installation Method"}
    InstallMethod -->|"Option 1"| LocalInstall["Local Installation"]
    InstallMethod -->|"Option 2"| DockerInstall["Docker Container"]
    InstallMethod -->|"Option 3"| APIInstall["API Server"]
    
    LocalInstall --> LocalSteps["1. Clone Repository\n2. Install Dependencies\n3. Configure\n4. Run with npm start"]
    DockerInstall --> DockerSteps["1. Navigate to containerapp\n2. Configure\n3. Run with Docker"]
    APIInstall --> APISteps["1. Clone Repository\n2. Install Dependencies\n3. Start API Server\n4. Use REST API"]
    
    LocalSteps --> OutputJSON1["output.json"]
    DockerSteps --> OutputJSON2["output.json (in data folder)"]
    APISteps --> OutputJSON3["output.json (via API response)"]
```

Sources: [README.md:33-117]()

## Local Installation

This is the most straightforward method for most users who want to run GPT Crawler directly on their system.

### Step 1: Clone the Repository

```bash
git clone https://github.com/builderio/gpt-crawler
cd gpt-crawler
```

### Step 2: Install Dependencies

```bash
npm install
```

This command installs all required dependencies listed in the package.json file. It also automatically runs the `preinstall` script which installs Playwright browsers required for the crawler.

### Step 3: Verify Installation

To verify that the installation was successful, you can check if all dependencies were installed correctly:

```bash
npm list --depth=0
```

Sources: [README.md:36-48](), [package.json:9-23](), [package.json:45-45]()

## Docker Installation

Using Docker allows you to run GPT Crawler in an isolated container without installing Node.js directly on your host system.

### Prerequisites

- Docker installed on your system
- Basic familiarity with Docker commands

### Installation Steps

1. Navigate to the `containerapp` directory within the cloned repository
2. Modify the `config.ts` file in this directory to match your crawling requirements
3. Follow the instructions in the containerapp's README.md for building and running the container

The output JSON file will be generated in the data folder when running with Docker.

Sources: [README.md:101-103]()

## API Server Installation

Running GPT Crawler as an API server allows you to integrate it with other applications or services.

### Installation Steps

1. Clone the repository and install dependencies as described in the Local Installation section
2. Start the server:

```bash
npm run start:server
```

This starts the Express.js server on port 3000 (default) and exposes API endpoints for crawling.

### Environment Configuration

You can customize the server configuration by creating a `.env` file based on the provided `.env.example`:

```bash
cp .env.example .env
```

Then edit the `.env` file to set your desired port and other configuration options.

Sources: [README.md:105-115](), [package.json:47-47]()

## Installation Architecture

The following diagram shows the key components installed and their relationships:

```mermaid
flowchart TD
    subgraph "GPT Crawler Components"
        CLI["CLI Component\n(cli.js)"] --> Core["GPTCrawlerCore"]
        Server["API Server\n(server.js)"] --> Core
        Main["Main Script\n(main.js)"] --> Core
        Core --> Crawler["Playwright Crawler"]
        Core --> Storage["Data Storage"]
        Core --> Writer["Output Writer"]
        Crawler --> Browser["Playwright Browser\n(installed via preinstall)"]
    end
    
    subgraph "Entry Points"
        NpmStart["npm start"] --> Main
        NpmStartCli["npm run start:cli"] --> CLI
        NpmStartServer["npm run start:server"] --> Server
        Docker["Docker Container"] --> Main
    end
    
    subgraph "Dependencies"
        NPM["npm install"] --> CoreDeps["Core Dependencies\n- crawlee\n- playwright\n- commander\n- others"]
        NPM --> DevDeps["Dev Dependencies\n- typescript\n- ts-node\n- others"]
    end
```

Sources: [package.json:9-41](), [package.json:43-56]()

## Dependency Structure

The installation process sets up the following key dependencies:

| Dependency Type | Key Components | Purpose |
|-----------------|----------------|---------|
| Runtime | crawlee | Web crawling framework |
| Runtime | playwright | Browser automation |
| Runtime | commander | CLI arguments parsing |
| Runtime | express | API server functionality |
| Runtime | gpt-tokenizer | Token counting for output sizing |
| Development | typescript | Type checking and compilation |
| Development | semantic-release | Release management |
| Development | swagger-autogen | API documentation generation |

Sources: [package.json:9-41]()

## npm Scripts

After installation, the following npm scripts are available:

| Script | Command | Purpose |
|--------|---------|---------|
| start | npm run start:dev | Default entry point (development mode) |
| start:dev | build & run main.js | Run in development mode |
| start:cli | build & run cli.js | Run the CLI interface |
| start:server | build & run server.js | Start the API server |
| build | tsc | Compile TypeScript to JavaScript |
| fmt | prettier --write . | Format code with Prettier |

Sources: [package.json:43-56]()

## Next Steps After Installation

After successful installation, you'll need to:

1. Configure the crawler by editing the `config.ts` file (see [Configuration](#2.2))
2. Run the crawler using one of the available methods
3. Use the generated `output.json` file with OpenAI's platform

```mermaid
flowchart LR
    subgraph "Installation Process"
        Install["Install GPT Crawler"] --> Configure["Configure crawler\nin config.ts"]
    end
    
    subgraph "Usage Process"
        Configure --> Run["Run crawler\nnpm start"]
        Run --> Generate["Generate output.json"]
        Generate --> Upload["Upload to OpenAI\nfor Custom GPT/Assistant"]
    end
```

Sources: [README.md:50-97](), [README.md:117-146]()

## Troubleshooting

Common installation issues and their solutions:

1. **Playwright browser installation fails**:
   - Ensure you have sufficient permissions and disk space
   - Try running `npx playwright install` manually

2. **Dependency installation fails**:
   - Check your Node.js version (should be ≥16)
   - Try deleting `node_modules` and `package-lock.json`, then run `npm install` again

3. **Permission issues**:
   - On Linux/Mac, you might need to run commands with `sudo`
   - Ensure your user has write permissions in the project directory

Sources: [package.json:45-45](), [README.md:38-38]()

---

# Page: Getting Started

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

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.ts](config.ts)
- [src/main.ts](src/main.ts)

</details>



This document covers the fundamental steps to use GPT-Crawler to crawl websites and generate knowledge files for creating custom GPTs or assistants in OpenAI. For detailed configuration options, see [Configuration](#2.2). For information about output formats, see [Output Format](#2.3).

## Basic Workflow

The following diagram illustrates the basic workflow of GPT-Crawler from configuration to OpenAI integration:

```mermaid
flowchart LR
    configTs["config.ts\ndefaultConfig"] --> mainTs["main.ts"]
    mainTs -->|"calls"| crawlFn["crawl() function"]
    mainTs -->|"calls"| writeFn["write() function"]
    crawlFn -->|"extracts data from"| targetWeb["Target Website"]
    crawlFn -->|"stores data in"| datasetStore["Dataset Storage"]
    writeFn -->|"reads from"| datasetStore
    writeFn -->|"generates"| outputJson["output.json"]
    outputJson -->|"uploaded to"| openaiPlatform["OpenAI Platform"]
    openaiPlatform -->|"creates"| customGPT["Custom GPT/Assistant"]
```

Sources: [src/main.ts:1-5](), [README.md:32-120]()

## Prerequisites

Before using GPT-Crawler, ensure you have:

1. Node.js version 16 or higher installed
2. Git installed (for cloning the repository)
3. npm (Node Package Manager) installed

## Step-by-Step Usage

### Step 1: Clone the Repository

```bash
git clone https://github.com/builderio/gpt-crawler
```

Sources: [README.md:36-42]()

### Step 2: Install Dependencies

Navigate to the cloned repository directory and install the required dependencies:

```bash
npm i
```

Sources: [README.md:43-48]()

### Step 3: Configure the Crawler

Open the `config.ts` file at the root of the project and edit the configuration to match your requirements. This file exports the `defaultConfig` object that is imported and used by `main.ts`.

Example configuration:

```typescript
export const defaultConfig: Config = {
  url: "https://www.builder.io/c/docs/developers",
  match: "https://www.builder.io/c/docs/**",
  selector: `.docs-builder-container`,
  maxPagesToCrawl: 50,
  outputFileName: "output.json",
  maxTokens: 2000000,
};
```

Sources: [README.md:50-64](), [config.ts:3-9]()

### Step 4: Run the Crawler

Execute the crawler with the following command:

```bash
npm start
```

This command runs the `main.ts` script, which invokes the `crawl` and `write` functions from `core.js` with your configuration.

Sources: [README.md:93-97](), [src/main.ts:1-5]()

### Step 5: Use the Generated Output

After the crawl completes, you'll find an `output.json` file (or the filename you specified in the configuration) at the root of the project. This file contains the crawled data that can be uploaded to OpenAI.

## System Components and Data Flow

The following diagram illustrates the core components and data flow in the GPT-Crawler system during basic usage:

```mermaid
flowchart TD
    subgraph "Configuration"
        defaultConfig["defaultConfig in config.ts"]
        ConfigType["Config Type (src/config.ts)"]
        defaultConfig -->|"implements"| ConfigType
    end
    
    subgraph "CoreProcess"
        mainTs["main.ts"]
        crawlFn["crawl() function"]
        writeFn["write() function"]
        
        mainTs -->|"imports defaultConfig"| defaultConfig
        mainTs -->|"calls"| crawlFn
        mainTs -->|"calls"| writeFn
        
        crawlFn -->|"accesses"| targetWeb["Target Website"]
        targetWeb -->|"HTML content"| crawlFn
        crawlFn -->|"stores data"| datasetStore["Dataset Storage"]
        writeFn -->|"reads from"| datasetStore
        writeFn -->|"generates"| outputJson["output.json"]
    end
    
    subgraph "OpenAIIntegration"
        outputJson -->|"uploaded to"| openaiPlatform["OpenAI Platform"]
        openaiPlatform -->|"creates"| customGPT["Custom GPT"]
        openaiPlatform -->|"creates"| customAssistant["Custom Assistant"]
    end
```

Sources: [src/main.ts:1-5](), [config.ts:1-9](), [README.md:117-145]()

## Configuration Parameters

The following table outlines the essential configuration parameters used in `config.ts`:

| Parameter | Type | Description | Default Example |
|-----------|------|-------------|----------------|
| `url` | string | Starting URL for the crawler | `"https://www.builder.io/c/docs/developers"` |
| `match` | string | Pattern for links to follow | `"https://www.builder.io/c/docs/**"` |
| `selector` | string | CSS selector for content extraction | None provided in default config |
| `maxPagesToCrawl` | number | Page crawl limit | `50` |
| `outputFileName` | string | Output file name | `"output.json"` |
| `maxTokens` | number | Token limit for output | `2000000` |
| `resourceExclusions` | string[] | File types to exclude | Optional |
| `maxFileSize` | number | Maximum file size in MB | Optional |

Sources: [README.md:65-90](), [config.ts:3-9]()

## Uploading to OpenAI

After generating the output file, you can upload it to OpenAI to create either a custom GPT or an assistant.

### Creating a Custom GPT

1. Go to [https://chat.openai.com/](https://chat.openai.com/)
2. Click your name in the bottom left corner
3. Choose "My GPTs" in the menu
4. Choose "Create a GPT"
5. Choose "Configure"
6. Under "Knowledge" choose "Upload a file" and upload your generated `output.json` file

Sources: [README.md:122-135]()

### Creating a Custom Assistant

1. Go to [https://platform.openai.com/assistants](https://platform.openai.com/assistants)
2. Click "+ Create"
3. Choose "upload" and upload your generated `output.json` file

Sources: [README.md:137-145]()

## Alternative Usage Methods

While the basic usage involves running the crawler locally, there are two alternative methods:

### Docker Container

For containerized execution, the process involves using the configuration file in the `containerapp` directory. For detailed instructions, see [Docker Container](#3.2).

Sources: [README.md:101-103]()

### API Server

To run as an API server, you need to start the server and use the `/crawl` endpoint with a POST request. For detailed instructions, see [API Server](#3.3).

Sources: [README.md:105-115]()

## Troubleshooting Large Files

If your output file is too large to upload to OpenAI, you can use these configuration options:

- `maxFileSize`: Split the output into multiple files of the specified maximum size (in MB)
- `maxTokens`: Limit the number of tokens in the output file (as shown in the default config)

Sources: [README.md:132-133](), [config.ts:8]()

This concludes the basic usage guide for GPT-Crawler. For more detailed configuration options, refer to [Configuration](#2.2).

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.ts](config.ts)
- [src/config.ts](src/config.ts)

</details>



The configuration system in gpt-crawler provides a flexible and type-safe way to customize the crawler's behavior. This document explains all available configuration options and how to use them effectively to control what websites are crawled, how content is extracted, and how output is generated.

For information about the output format generated by the crawler, see [Output Format](#2.3).

## Configuration Structure

The configuration system is built around two main files:

- `src/config.ts` - Defines the configuration schema using Zod for validation
- `config.ts` (in project root) - Contains the default configuration for users to customize

```mermaid
graph TD
    subgraph "Configuration Definition"
        ConfigSchema["configSchema (Zod Schema)"] -->|defines| ConfigType["Config Type"]
        ConfigType -->|implemented by| DefaultConfig["defaultConfig"]
        UserConfig["User Configuration"] -->|validated against| ConfigSchema
    end
    
    subgraph "Config Usage"
        DefaultConfig -->|used by| CrawlerCore["GPTCrawlerCore"]
        UserConfig -->|merged with| DefaultConfig
        CrawlerCore -->|initializes| Crawler["PlaywrightCrawler"]
        Crawler -->|processes| WebPages["Web Pages"]
    end
```

Sources: [src/config.ts:9-90](src/config.ts:9-90), [config.ts:1-10](config.ts:1-10)

## Configuration Options Reference

The following table provides a comprehensive reference of all available configuration options:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `url` | string | - | Starting URL for crawling (required) |
| `match` | string \| string[] | - | Pattern(s) to match for links to crawl (required) |
| `exclude` | string \| string[] | - | Pattern(s) to exclude from crawling |
| `selector` | string | - | CSS selector to extract content |
| `maxPagesToCrawl` | number | 50 | Maximum pages to crawl |
| `outputFileName` | string | "output.json" | Output file name |
| `cookie` | object \| object[] | - | Cookie configuration |
| `onVisitPage` | function | - | Custom page handler |
| `waitForSelectorTimeout` | number | - | Selector timeout in ms |
| `resourceExclusions` | string[] | - | Resource types to exclude |
| `maxFileSize` | number | - | Maximum output file size in MB |
| `maxTokens` | number | - | Maximum tokens in output |

Sources: [src/config.ts:9-88](src/config.ts:9-88), [config.ts:3-9](config.ts:3-9)

## Basic Configuration Options

### url (required)
The starting URL for the crawler. This can be a regular webpage or a sitemap URL.

```typescript
url: "https://www.builder.io/c/docs/developers"
```

If a sitemap URL is provided, the crawler will extract all URLs from the sitemap and crawl them.

```typescript
url: "https://www.example.com/sitemap.xml"
```

### match (required)
Pattern(s) to match against for links to crawl. The crawler will only follow links that match this pattern.

```typescript
// Single pattern
match: "https://www.builder.io/c/docs/**"

// Multiple patterns
match: [
  "https://www.example.com/docs/**",
  "https://docs.example.com/**"
]
```

The pattern uses glob syntax for matching URLs.

### maxPagesToCrawl
Maximum number of pages to crawl. This prevents the crawler from crawling too many pages.

```typescript
maxPagesToCrawl: 50
```

### outputFileName
File name for the output data. This file will be generated in the project root.

```typescript
outputFileName: "output.json"
```

Sources: [src/config.ts:9-44](src/config.ts:9-44), [config.ts:3-9](config.ts:3-9)

## Content Extraction Options

### selector (optional)
CSS selector to extract content from pages. If not provided, the crawler will use the entire page content.

```typescript
selector: ".docs-builder-container"
```

### waitForSelectorTimeout (optional)
Timeout (in milliseconds) for waiting for a selector to appear on the page.

```typescript
waitForSelectorTimeout: 5000 // 5 seconds
```

Sources: [src/config.ts:34-72](src/config.ts:34-72)

## Filtering Options

### exclude (optional)
Pattern(s) to exclude from crawling. The crawler will not follow links that match this pattern.

```typescript
// Single pattern
exclude: "https://www.example.com/private/**"

// Multiple patterns
exclude: [
  "https://www.example.com/private/**",
  "https://www.example.com/temp/**"
]
```

### resourceExclusions (optional)
Array of resource types to exclude from processing. This is useful for ignoring non-text content.

```typescript
resourceExclusions: ["png", "jpg", "jpeg", "gif", "svg", "css", "js"]
```

The `README.md` provides an extensive list of file extensions that can be excluded.

Sources: [src/config.ts:28-78](src/config.ts:28-78), [README.md:81-83](README.md:81-83)

## Output Control Options

### maxFileSize (optional)
Maximum file size (in megabytes) for the output file. This helps manage large outputs that might exceed OpenAI's file size limits.

```typescript
maxFileSize: 1 // 1 megabyte
```

### maxTokens (optional)
Maximum number of tokens for the output. This helps manage token limits for OpenAI models.

```typescript
maxTokens: 2000000 // 2 million tokens
```

Sources: [src/config.ts:83-87](src/config.ts:83-87), [config.ts:8](config.ts:8)

## Advanced Options

### cookie (optional)
Cookie configuration for the crawler. This is useful for sites that require consent or authentication.

```typescript
// Single cookie
cookie: {
  name: "consent",
  value: "true"
}

// Multiple cookies
cookie: [
  {
    name: "consent",
    value: "true"
  },
  {
    name: "session",
    value: "abc123"
  }
]
```

### onVisitPage (optional)
Custom function to run for each visited page. This allows for custom processing of page content.

```typescript
onVisitPage: async ({ page, pushData }) => {
  // Custom page processing logic
  const data = await page.evaluate(() => {
    // Extract custom data from the page
    return {
      title: document.title,
      metadata: {
        description: document.querySelector('meta[name="description"]')?.content
      }
    };
  });
  
  // Push the extracted data
  await pushData(data);
}
```

Sources: [src/config.ts:46-70](src/config.ts:46-70)

## Configuring for Different Deployment Methods

```mermaid
graph TD
    subgraph "Deployment Options"
        CLI["Local CLI Usage"] -->|uses| RootConfig["config.ts in project root"]
        Docker["Docker Container"] -->|uses| ContainerConfig["config.ts in containerapp directory"]
        API["API Server"] -->|accepts| APIConfig["JSON Config via POST /crawl"]
    end
    
    subgraph "Configuration Processing Flow"
        RootConfig -->|loads| ConfigSchema["configSchema"]
        ContainerConfig -->|loads| ConfigSchema
        APIConfig -->|validated against| ConfigSchema
        
        ConfigSchema -->|initializes| GPTCrawlerCore["GPTCrawlerCore"]
        GPTCrawlerCore -->|runs| Crawler["Crawler"]
        Crawler -->|generates| OutputFile["output.json"]
    end
```

Sources: [README.md:42-116](README.md:42-116)

### Local CLI Usage

To configure gpt-crawler for local CLI usage:

1. Edit the `config.ts` file in the project root
2. Customize the `defaultConfig` object with your desired options
3. Run the crawler with `npm start`

Example:

```typescript
// config.ts
import { Config } from "./src/config";

export const defaultConfig: Config = {
  url: "https://www.example.com",
  match: "https://www.example.com/**",
  selector: ".content",
  maxPagesToCrawl: 100,
  outputFileName: "example-output.json",
};
```

Sources: [README.md:50-64](README.md:50-64)

### Docker Container

To configure gpt-crawler for Docker:

1. Edit the `config.ts` file in the `containerapp` directory
2. Customize the configuration options
3. Run the Docker container using the instructions in `containerapp/README.md`

The Docker container uses a mounted volume to share the output file with the host system.

Sources: [README.md:101-103](README.md:101-103)

### API Server

When using the API server:

1. Start the server with `npm run start:server`
2. Send a POST request to `/crawl` with the configuration as JSON in the request body
3. The configuration will be validated against the schema
4. The crawler will run with the provided configuration

Example API request:

```json
{
  "url": "https://www.example.com",
  "match": "https://www.example.com/**",
  "selector": ".content",
  "maxPagesToCrawl": 100,
  "outputFileName": "api-output.json"
}
```

Sources: [README.md:105-116](README.md:105-116)

## Configuration Examples

### Basic Documentation Crawling

```typescript
export const defaultConfig: Config = {
  url: "https://www.example.com/docs",
  match: "https://www.example.com/docs/**",
  selector: ".documentation-content",
  maxPagesToCrawl: 100,
  outputFileName: "docs-output.json",
};
```

This configuration crawls a documentation site, extracting content from elements matching the `.documentation-content` selector, and limits the crawl to 100 pages.

### Multi-domain Project Documentation

```typescript
export const defaultConfig: Config = {
  url: "https://www.example.com/projects",
  match: [
    "https://www.example.com/projects/**",
    "https://docs.example.com/**"
  ],
  exclude: [
    "https://www.example.com/projects/archived/**",
    "https://docs.example.com/drafts/**"
  ],
  selector: "article",
  maxPagesToCrawl: 200,
  outputFileName: "project-docs.json",
  maxTokens: 1500000,
};
```

This configuration crawls multiple domains, excludes archived projects and draft documentation, and limits the token count.

### Knowledge Base with Authentication

```typescript
export const defaultConfig: Config = {
  url: "https://kb.example.com",
  match: "https://kb.example.com/**",
  selector: ".kb-article",
  maxPagesToCrawl: 150,
  outputFileName: "knowledge-base.json",
  cookie: {
    name: "session",
    value: "your-session-token"
  },
  waitForSelectorTimeout: 10000,
};
```

This configuration crawls a knowledge base that requires authentication, using a session cookie to access protected content.

Sources: [src/config.ts:9-90](src/config.ts:9-90), [config.ts:3-9](config.ts:3-9)

## Best Practices

### Optimizing Crawler Performance

- Start with a small `maxPagesToCrawl` value and increase as needed
- Use specific `selector` values to extract only relevant content
- Use `exclude` patterns to avoid crawling unnecessary pages
- Use `resourceExclusions` to ignore non-text resources

### Managing Output Size

- Use `maxFileSize` or `maxTokens` to limit the output size
- Split large websites into multiple crawls with focused `match` patterns
- Use specific `selector` values to extract only the most important content

### Debugging Configuration Issues

- Verify that your `url` is accessible and returns the expected content
- Check that your `match` pattern includes all the pages you want to crawl
- Ensure your `selector` correctly captures the content you want to extract
- Start with a small `maxPagesToCrawl` value to test your configuration quickly

Sources: [README.md:63-90](README.md:63-90), [README.md:132-137](README.md:132-137)

## Configuration Validation

The configuration is validated using the Zod schema defined in `src/config.ts`. This ensures that all configuration options are properly typed and validated before the crawler runs.

If validation fails, an error will be thrown with details about the invalid configuration options.

Sources: [src/config.ts:9-90](src/config.ts:9-90)

---

# Page: Output Format

# Output Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/core.ts](src/core.ts)

</details>



This document describes the structure and characteristics of the output files generated by gpt-crawler and how to use them with OpenAI's custom GPT and Assistant features. For information about configuring the crawler itself, see [Configuration](#2.2).

## Output Overview

When gpt-crawler completes a crawl operation, it generates one or more JSON files containing the extracted content from the crawled web pages. By default, this file is named `output.json` and is created in the root directory of the project.

```mermaid
flowchart LR
    subgraph "Crawler Process"
        config["Config Settings"] --> crawler["GPTCrawlerCore"]
        crawler -->|crawls| webpages["Web Pages"]
        webpages -->|extracts content| storage["Storage/Datasets"]
    end
    
    subgraph "Output Generation"
        storage -->|processes| writer["write() function"]
        writer -->|generates| output["output.json"]
    end
    
    subgraph "OpenAI Integration"
        output -->|uploaded to| openai["OpenAI Platform"]
        openai -->|creates| gpt["Custom GPT"]
        openai -->|creates| assistant["Custom Assistant"]
    end
```

Sources: [src/core.ts:161-241](), [README.md:117-145]()

## Output File Structure

The output JSON file consists of an array of objects, where each object represents a crawled web page. Each entry contains the following fields:

| Field | Description |
|-------|-------------|
| title | The title of the web page |
| url   | The URL of the crawled page |
| html  | The extracted content from the page (using the specified selector) |

Example output structure:

```json
[
  {
    "title": "Page Title 1",
    "url": "https://example.com/page1",
    "html": "Extracted content from page 1..."
  },
  {
    "title": "Page Title 2",
    "url": "https://example.com/page2",
    "html": "Extracted content from page 2..."
  }
  // Additional page entries...
]
```

The JSON structure is created by collecting data from each crawled page during the crawling process. The `requestHandler` function in the crawler pushes data for each page, and the `write` function compiles these entries into the final output file.

Sources: [src/core.ts:60-85](), [src/core.ts:161-241]()

## Output File Generation

The output generation is handled by the `write` function in the core.ts file. This process involves:

1. Finding all JSON files in the `storage/datasets/default/` directory
2. Reading and combining their contents
3. Writing the combined data to the output file(s)

```mermaid
flowchart TD
    start["write() function"] -->|"glob('storage/datasets/default/*.json')"| find["Find JSON files"]
    find -->|"for each file"| read["Read file content"]
    read --> process["Process data"]
    process -->|"Check size/tokens"| check{Size/token limit exceeded?}
    check -->|"No"| add["Add to current batch"]
    check -->|"Yes"| write["Write current batch to file"]
    write --> reset["Reset counters"]
    reset --> add
    add -->|"More files?"| read
    add -->|"No more files"| final["Write final batch if needed"]
    final --> end["Return output file path"]
```

Sources: [src/core.ts:161-241]()

## Handling Large Outputs

gpt-crawler provides two mechanisms to manage output file size, which is important when dealing with OpenAI's file size limitations:

### 1. File Size Limiting

When the combined size of crawled content exceeds the configured maximum file size, the output is automatically split into multiple smaller files. These files are named with a sequential suffix (e.g., `output-1.json`, `output-2.json`, etc.).

```mermaid
flowchart LR
    subgraph "File Size Management"
        data["Crawled Data"] --> check{"Size > maxFileSize?"}
        check -->|"Yes"| split["Split into multiple files"]
        split --> output1["output-1.json"]
        split --> output2["output-2.json"]
        split --> outputN["output-N.json"]
        check -->|"No"| single["Single output.json"]
    end
```

The maximum file size can be configured using the `maxFileSize` option in the configuration file, specified in megabytes.

Sources: [src/core.ts:172-174](), [src/core.ts:222-225]()

### 2. Token Limiting

gpt-crawler can also limit the output based on the number of tokens (as used by OpenAI models). This is useful when you want to ensure your output doesn't exceed OpenAI's token limits.

The system uses the `gpt-tokenizer` package to estimate token counts for the content and splits files when the configured maximum token count is reached.

Sources: [src/core.ts:196-221](), [src/core.ts:7]()

## Output Configuration Options

The following configuration options affect the output format:

| Option | Description | Default |
|--------|-------------|---------|
| `outputFileName` | Name of the output file | `"output.json"` |
| `maxFileSize` | Maximum file size in MB before splitting | `Infinity` (no limit) |
| `maxTokens` | Maximum number of tokens before splitting | `Infinity` (no limit) |

These options can be set in the `config.ts` file when running the crawler:

```typescript
export const defaultConfig: Config = {
  // Other configuration options...
  outputFileName: "output.json",
  maxFileSize: 50, // Split files at 50MB
  maxTokens: 100000, // Limit tokens per file
};
```

Sources: [src/core.ts:172-174](), [src/core.ts:203-204](), [README.md:65-90]()

## Using the Output with OpenAI

The generated output file(s) can be used to create custom GPTs or Assistants on the OpenAI platform:

### Creating a Custom GPT

1. Go to [https://chat.openai.com/](https://chat.openai.com/)
2. Click your name in the bottom left corner
3. Choose "My GPTs" in the menu
4. Choose "Create a GPT"
5. Choose "Configure"
6. Under "Knowledge" choose "Upload a file" and upload the generated output.json file

If you encounter an error about the file being too large, you can:
- Use the `maxFileSize` option to split it into multiple files and upload them separately
- Use the `maxTokens` option to reduce the size of the file

### Creating a Custom Assistant

1. Go to [https://platform.openai.com/assistants](https://platform.openai.com/assistants)
2. Click "+ Create"
3. Choose "upload" and upload the generated output.json file

Sources: [README.md:117-145]()

## Technical Implementation

The output generation is implemented in the `write` method of the `GPTCrawlerCore` class, which internally calls the standalone `write` function. The actual file creation logic follows these steps:

1. Locate all JSON files in the storage/datasets/default directory using glob pattern matching
2. Initialize counters for tracking file size and token count
3. For each JSON file:
   - Parse its contents
   - Check if adding the content would exceed size/token limits
   - If limits would be exceeded, write the current batch to a file and start a new batch
   - Otherwise, add the content to the current batch
4. Write any remaining data in the final batch
5. Return the path to the output file

```mermaid
classDiagram
    class GPTCrawlerCore {
        config: Config
        constructor(config)
        crawl()
        write(): Promise~PathLike~
    }
    
    class write {
        <<function>>
        config: Config
        returns: Promise~PathLike~
    }
    
    class writeBatchToFile {
        <<function>>
        returns: Promise~void~
    }
    
    class addContentOrSplit {
        <<function>>
        data: Record~string, any~
        returns: Promise~void~
    }
    
    GPTCrawlerCore --> write: calls
    write --> writeBatchToFile: calls
    write --> addContentOrSplit: calls
```

Sources: [src/core.ts:243-266](), [src/core.ts:161-241]()

## Common Issues and Solutions

### File Too Large for OpenAI Upload

If your output file is too large to upload to OpenAI:

1. Modify your configuration to include a `maxFileSize` value (e.g., 50MB)
2. Re-run the crawler
3. Upload each of the generated output files separately to OpenAI

### Content Exceeds Token Limits

If your content exceeds OpenAI's token limits:

1. Set the `maxTokens` configuration option to a suitable value (e.g., 100,000)
2. Re-run the crawler
3. Upload each of the generated output files separately

Sources: [README.md:133-134](), [src/core.ts:196-221]()

## Programmatic Access to Output Files

If you need to access the output files programmatically, the `write` method of the `GPTCrawlerCore` class returns a Promise that resolves to the path of the generated output file:

```typescript
const core = new GPTCrawlerCore(config);
await core.crawl();
const outputPath = await core.write();
console.log(`Output written to: ${outputPath}`);
```

This can be useful when integrating gpt-crawler into automated workflows or custom applications.

Sources: [src/core.ts:253-263]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides an overview of the different ways to deploy and run GPT Crawler. The system offers three deployment methods, each suited for different use cases. For information about configuration options, see [Configuration](#2.2).

## Deployment Methods Overview

GPT Crawler can be deployed and run in these three ways:

1. **Local CLI Usage** - Run directly on your local machine via command line
2. **Docker Container** - Run in a containerized environment for greater portability
3. **API Server** - Run as a web service with REST API endpoints

```mermaid
flowchart TD
    User["User"] -->|"chooses deployment"| DeploymentOption{"Deployment Option"}
    
    DeploymentOption -->|"Option 1"| LocalCLI["Local CLI Usage"]
    DeploymentOption -->|"Option 2"| DockerContainer["Docker Container"]
    DeploymentOption -->|"Option 3"| APIServer["API Server"]
    
    subgraph "Local CLI Flow"
        LocalCLI -->|"npm start"| ConfigTS["config.ts"]
        ConfigTS -->|"crawl"| CLIOutput["output.json"]
    end
    
    subgraph "Docker Container Flow"
        DockerContainer -->|"run.sh"| ContainerConfig["containerapp/config.ts"]
        ContainerConfig -->|"mounted volume"| ContainerOutput["output.json"]
    end
    
    subgraph "API Server Flow"
        APIServer -->|"POST /crawl"| APIConfig["JSON Config"]
        APIConfig -->|"API response"| APIOutput["JSON Output"]
    end
    
    CLIOutput -->|"upload to"| OpenAI["OpenAI Platform"]
    ContainerOutput -->|"upload to"| OpenAI
    APIOutput -->|"upload to"| OpenAI
```

Sources: [README.md:9-17](), [README.md:34-116]()

## Comparison of Deployment Options

| Deployment Option | Use Case | Setup Complexity | Requirements | Output Location |
|-------------------|----------|------------------|--------------|-----------------|
| Local CLI | Personal use, development | Simple | Node.js ≥ 16 | Root directory (`output.json`) |
| Docker Container | CI/CD, isolated environments | Medium | Docker | `containerapp/data` folder |
| API Server | Service integration, microservices | Advanced | Node.js ≥ 16 | Returned in API response or saved to file |

## Local CLI Usage

The simplest way to run GPT Crawler is locally via the command line interface (CLI).

### Prerequisites
- Node.js version 16 or higher
- Git (to clone the repository)

### Setup and Execution

1. **Clone the repository**:
   ```bash
   git clone https://github.com/builderio/gpt-crawler
   ```

2. **Install dependencies**:
   ```bash
   npm i
   ```

3. **Configure the crawler**:
   Edit `config.ts` in the root directory to specify crawl parameters.

4. **Run the crawler**:
   ```bash
   npm start
   ```

The CLI execution flow uses the npm start script defined in [package.json:46](), which runs the `start:dev` script. This in turn executes the build process and runs the main application entry point.

```mermaid
graph TD
    CLI["CLI Entry Point"] -->|"executed by"| NPMStart["npm start"]
    NPMStart -->|"calls"| PackageJSON["package.json: start:dev script"]
    PackageJSON -->|"builds and executes"| MainJS["dist/src/main.js"]
    MainJS -->|"loads"| ConfigTS["config.ts"]
    ConfigTS -->|"initializes"| GPTCrawlerCore["GPTCrawlerCore instance"]
    GPTCrawlerCore -->|"calls"| Crawl["crawl() method"]
    Crawl -->|"generates"| OutputJSON["output.json file"]
```

Sources: [package.json:5-7](), [package.json:46-50](), [README.md:34-97]()

## Docker Container

Running GPT Crawler in a Docker container provides environment isolation and consistency across different platforms.

### Prerequisites
- Docker installed on your system
- Docker Compose (optional, for easier execution)

### Setup and Execution

1. **Navigate to the containerapp directory**:
   ```bash
   cd containerapp
   ```

2. **Configure the crawler**:
   Edit `containerapp/config.ts` to set your crawl parameters.

3. **Run using the provided script**:
   ```bash
   sh run.sh
   ```

The output file will be generated in the `containerapp/data` folder, which is mounted as a volume in the Docker container.

```mermaid
graph TD
    Docker["Docker Execution"] -->|"starts"| Container["gpt-crawler container"]
    Container -->|"mounts volume"| ConfigVolume["containerapp/config.ts"]
    Container -->|"mounts volume"| DataVolume["containerapp/data directory"]
    Container -->|"executes"| NodeApp["Node.js application"]
    NodeApp -->|"reads"| ConfigVolume
    NodeApp -->|"writes to"| DataVolume
    DataVolume -->|"contains"| OutputJSON["output.json"]
```

Sources: [README.md:101-103]()

## API Server

The API Server deployment option allows you to run GPT Crawler as a web service, enabling programmatic access via HTTP requests.

### Prerequisites
- Node.js version 16 or higher
- npm for dependency installation

### Setup and Execution

1. **Install dependencies**:
   ```bash
   npm i
   ```

2. **Configure environment (optional)**:
   Copy `.env.example` to `.env` and modify as needed.

3. **Start the API server**:
   ```bash
   npm run start:server
   ```

4. **Access the API**:
   - API documentation is available at `/api-docs` using Swagger
   - The main endpoint is `POST /crawl` which accepts a JSON configuration

### API Server Architecture

```mermaid
graph TD
    Client["API Client"] -->|"POST /crawl"| APIServer["Express API Server"]
    Client -->|"GET /api-docs"| APIServer
    
    APIServer -->|"initializes"| ServerJS["src/server.js"]
    ServerJS -->|"uses"| ExpressJS["Express.js"]
    ExpressJS -->|"serves"| SwaggerDocs["Swagger Documentation"]
    ExpressJS -->|"defines"| CrawlEndpoint["POST /crawl endpoint"]
    
    CrawlEndpoint -->|"validates"| RequestConfig["JSON configuration"]
    RequestConfig -->|"initializes"| GPTCrawlerCore["GPTCrawlerCore instance"]
    GPTCrawlerCore -->|"executes"| Crawl["crawl() method"]
    Crawl -->|"returns"| CrawlResult["Crawl results as JSON"]
    CrawlResult -->|"sent to"| Client
```

Sources: [package.json:47-48](), [README.md:105-115]()

## Environment Variables

When running as an API server, you can configure the following environment variables:

| Variable | Description | Default Value |
|----------|-------------|---------------|
| PORT | Port number for the API server | 3000 |
| HOST | Host address for the API server | 0.0.0.0 |
| NODE_ENV | Environment mode (development/production) | development |

Sources: [README.md:115]()

## Choosing the Right Deployment Option

- **Use Local CLI** when:
  - You need to perform one-off crawls
  - You're developing or testing the crawler
  - You want the simplest setup process

- **Use Docker Container** when:
  - You need consistent execution environments
  - You want to avoid installing Node.js and dependencies
  - You're integrating with CI/CD pipelines
  - You need isolation from other system components

- **Use API Server** when:
  - You need programmatic access to the crawler
  - Multiple users or systems need to trigger crawls
  - You want to integrate crawling into a larger system
  - You need Swagger documentation for the API

After deploying and running GPT Crawler using any of these methods, the output can be uploaded to OpenAI to create a custom GPT or assistant as described in [Output Format](#2.3).

---

# Page: Local CLI Usage

# Local CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli.ts](src/cli.ts)
- [src/main.ts](src/main.ts)

</details>



This page provides comprehensive documentation for running the GPT Crawler locally via command line interface (CLI). The CLI option is the simplest way to get started with GPT Crawler and is recommended for users who want to perform single crawls or test configurations on their local machine. For alternatives such as containerized usage or API-based deployment, see [Docker Container](#3.2) or [API Server](#3.3).

## Prerequisites

Before using the GPT Crawler CLI, ensure you have the following installed:

- Node.js version 16 or higher
- Git (for cloning the repository)
- npm (comes with Node.js)

Sources: [README.md:36-38]()

## Installation Process

The installation process consists of two main steps:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Ready to Configure"]
```

### 1. Clone the Repository

```bash
git clone https://github.com/builderio/gpt-crawler
```

### 2. Install Dependencies

Navigate to the cloned directory and install the required packages:

```bash
cd gpt-crawler
npm i
```

Sources: [README.md:36-48]()

## CLI Execution Flow

The following diagram illustrates how the CLI component integrates with the core crawler system:

```mermaid
flowchart TD
    A["User Command"] --> B["CLI (src/cli.ts)"]
    B --> C{"Config Complete?"}
    C -->|"Yes"| E["GPTCrawlerCore"]
    C -->|"No"| D["Interactive Prompts"]
    D --> E
    E --> F["crawl()"]
    F --> G["write()"]
    G --> H["output.json"]
```

Sources: [src/cli.ts:20-81](), [src/main.ts:1-5]()

## Configuration

Before running the crawler, you need to configure it by modifying the `config.ts` file at the root of the project. This file exports a `defaultConfig` object that controls the crawler's behavior.

Key configuration options include:

| Option | Description | Example |
|--------|-------------|---------|
| `url` | Starting URL for crawling | `"https://www.builder.io/c/docs/developers"` |
| `match` | Pattern to match links for crawling | `"https://www.builder.io/c/docs/**"` |
| `selector` | CSS selector to extract content | `".docs-builder-container"` |
| `maxPagesToCrawl` | Maximum number of pages to crawl | `50` |
| `outputFileName` | Name of the output file | `"output.json"` |
| `resourceExclusions` | File types to exclude | `["png", "jpg", "jpeg"]` |
| `maxFileSize` | Maximum file size in MB | `10` |
| `maxTokens` | Maximum token count | `2000` |

Example configuration:

```typescript
export const defaultConfig: Config = {
  url: "https://www.builder.io/c/docs/developers",
  match: "https://www.builder.io/c/docs/**",
  selector: `.docs-builder-container`,
  maxPagesToCrawl: 50,
  outputFileName: "output.json",
};
```

Sources: [README.md:50-90]()

## Command-Line Options

The CLI provides several command-line options that can override the default configuration:

```mermaid
flowchart LR
    CLI["CLI Entry Point"] --> Options["Available Options"]
    Options --> URL["-u, --url\nStarting URL"]
    Options --> Match["-m, --match\nURL Pattern"]
    Options --> Selector["-s, --selector\nCSS Selector"]
    Options --> MaxPages["-m, --maxPagesToCrawl\nMax Pages"]
    Options --> Output["-o, --outputFileName\nOutput File"]
```

| Option | Description | Default |
|--------|-------------|---------|
| `-u, --url <string>` | Starting URL to crawl | `""` |
| `-m, --match <string>` | URL pattern to match | `""` |
| `-s, --selector <string>` | CSS selector for content extraction | `""` |
| `-m, --maxPagesToCrawl <number>` | Maximum pages to crawl | `"50"` |
| `-o, --outputFileName <string>` | Output file name | `"output.json"` |

Sources: [src/cli.ts:85-95]()

## Running the Crawler

There are two main ways to run the crawler:

### 1. Using npm start

The simplest way to run the crawler with the configuration from `config.ts`:

```bash
npm start
```

This command executes the `main.ts` file, which calls the `crawl` and `write` functions with the default configuration.

Sources: [README.md:93-97](), [src/main.ts:1-5]()

### 2. Using CLI directly

You can use the CLI with command-line arguments to override the default configuration:

```bash
npx ts-node src/cli.ts --url "https://example.com" --match "https://example.com/**" --selector "main"
```

This approach allows you to specify different configuration options without modifying the `config.ts` file.

Sources: [src/cli.ts:1-97]()

## Interactive Mode

If you run the CLI without providing all required parameters, it enters interactive mode, prompting you for the missing information:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Crawler
    
    CLI->>User: What is the first URL to crawl?
    User->>CLI: Provides URL
    CLI->>User: What is the URL pattern to match?
    User->>CLI: Provides pattern
    CLI->>User: What is the CSS selector to match?
    User->>CLI: Provides selector
    CLI->>Crawler: Passes complete configuration
    Crawler->>CLI: Returns crawl results
    CLI->>User: Writes output.json
```

The CLI prompts for:
- URL to crawl (`url`)
- URL pattern to match (`match`)
- CSS selector for content extraction (`selector`)

Sources: [src/cli.ts:41-74]()

## Internal Processing Flow

When running the crawler locally, the following sequence of operations occurs:

```mermaid
flowchart TD
    A["CLI/main.ts Entry"] --> B["Load Configuration"]
    B --> C["Initialize GPTCrawlerCore"]
    C --> D["Execute crawl()"]
    D --> E["Process Web Pages"]
    E --> F["Store Data in Memory"]
    F --> G["Execute write()"]
    G --> H["Generate output.json"]
```

- The entry point (`main.ts` or `cli.ts`) loads the configuration
- The configuration is passed to the core crawler functions
- The `crawl()` function processes web pages according to the configuration
- The `write()` function generates the output file

Sources: [src/main.ts:1-5](), [src/cli.ts:76-77]()

## Output and Next Steps

After a successful crawl, the tool generates an `output.json` file in the project root directory. This file contains the extracted content from the crawled web pages, formatted for use with OpenAI's custom GPT or assistant functionality.

To use this output:
1. Go to OpenAI's platform
2. Create a custom GPT or assistant
3. Upload the generated `output.json` file

If the file is too large, you can:
- Split it into multiple smaller files by setting the `maxFileSize` option
- Reduce the file size by limiting tokens with the `maxTokens` option

For detailed instructions on uploading your data to OpenAI, see the [Output Format](#2.3) page.

Sources: [README.md:117-145]()

## Troubleshooting

Common issues when using the local CLI:

1. **Node.js version**: Ensure you have Node.js ≥ 16 installed
2. **Dependency issues**: If you encounter module errors, try running `npm i` again
3. **Configuration errors**: Verify your selectors and URL patterns are correct
4. **File size limits**: If your output file is too large for OpenAI, adjust the `maxFileSize` or `maxTokens` settings

Sources: [README.md:36-38](), [README.md:133-134]()

---

# Page: Docker Container

# Docker Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [containerapp/Dockerfile](containerapp/Dockerfile)
- [containerapp/README.md](containerapp/README.md)
- [containerapp/data/config.ts](containerapp/data/config.ts)
- [containerapp/data/init.sh](containerapp/data/init.sh)
- [containerapp/run.sh](containerapp/run.sh)

</details>



This page provides a comprehensive guide for running gpt-crawler in a Docker container. This deployment option allows you to execute the crawler in an isolated, reproducible environment without needing to install dependencies directly on your host system. For running gpt-crawler locally via CLI, see [Local CLI Usage](#3.1). For using the API server option, see [API Server](#3.3).

## Architecture Overview

The gpt-crawler project offers two different Docker implementations:

1. **Main Dockerfile** - Located in the root directory, providing a streamlined approach optimized for production use
2. **Containerapp** - A more user-friendly approach with its own Dockerfile, scripts, and configuration

### Docker Container Architecture Diagram

```mermaid
flowchart TD
    subgraph "Host System"
        config["config.ts (Configuration)"]
        output["output.json (Results)"]
    end
    
    subgraph "Docker Container"
        node["Node.js Runtime"] --> playwright["Playwright Browser"]
        playwright --> crawler["GPTCrawlerCore"]
        crawler --> writer["Output Writer"]
    end
    
    config -->|"Mounted Volume"| crawler
    writer -->|"Mounted Volume"| output
```

Sources: [Dockerfile:1-54](), [containerapp/Dockerfile:1-36]()

## Deployment Options

### Main Dockerfile Approach

The main Dockerfile uses a two-stage build process to create an optimized image:

```mermaid
flowchart TD
    subgraph "Builder Stage"
        b1["Base Image: apify/actor-node-playwright-chrome:18"]
        b2["Install Dependencies"]
        b3["Build Project"]
        
        b1 --> b2 --> b3
    end
    
    subgraph "Production Stage"
        p1["Base Image: apify/actor-node-playwright-chrome:18"]
        p2["Copy Built JS Files"]
        p3["Install Production Dependencies"]
        p4["Run Crawler"]
        
        p1 --> p2 --> p3 --> p4
    end
    
    b3 -->|"Copy Artifacts"| p2
```

Sources: [Dockerfile:4-24](), [Dockerfile:25-54]()

### Containerapp Approach

The containerapp approach uses Ubuntu as a base image and automates the build and run process:

```mermaid
flowchart TD
    subgraph "Containerapp Flow"
        s1["run.sh Script"]
        s2["Build Docker Image"]
        s3["Run Docker Container"]
        s4["init.sh Script"]
        s5["Copy config.ts"]
        s6["Run npm start"]
        s7["Output Results"]
        
        s1 --> s2 --> s3 --> s4 --> s5 --> s6 --> s7
    end
    
    subgraph "Data Flow"
        d1["Host: containerapp/data/config.ts"]
        d2["Container: /home/gpt-crawler/config.ts"]
        d3["Processing"]
        d4["Container: /home/data/output.json"]
        d5["Host: containerapp/data/output.json"]
        
        d1 -->|"Volume Mount"| d2 --> d3 --> d4 -->|"Volume Mount"| d5
    end
```

Sources: [containerapp/run.sh:1-17](), [containerapp/data/init.sh:1-11]()

## Configuration and Usage

### Setup and Running

#### Using the Main Dockerfile

```bash
# Build the Docker image
docker build -t gpt-crawler .

# Run the container (specify configuration and output paths)
docker run -v $(pwd)/config.ts:/app/config.ts -v $(pwd)/output:/app/output gpt-crawler
```

#### Using the Containerapp Approach

```bash
# Navigate to containerapp directory
cd gpt-crawler/containerapp

# Run the provided script
. ./run.sh
```

The `run.sh` script automatically:
1. Checks if the Docker image exists and builds it if needed
2. Makes the init.sh script executable
3. Runs the Docker container with appropriate volume mounts

Sources: [containerapp/README.md:1-15](), [containerapp/run.sh:1-17]()

### Configuration

When using the containerapp approach, edit the configuration file at `containerapp/data/config.ts`:

```typescript
export const defaultConfig: Config = {
  url: "https://www.builder.io/c/docs/developers",
  match: "https://www.builder.io/c/docs/**",
  maxPagesToCrawl: 50,
  outputFileName: "../data/output.json",
};
```

Note that the `outputFileName` is set to `"../data/output.json"` to ensure the output file is saved in the mounted volume.

Sources: [containerapp/data/config.ts:1-9]()

## Implementation Details

### Main Dockerfile Implementation

The main Dockerfile is optimized for production use:

| Stage | Purpose | Key Features |
|-------|---------|-------------|
| Builder | Prepare application | - Uses `apify/actor-node-playwright-chrome:18` as base<br>- Installs all dependencies<br>- Builds the project |
| Production | Run application | - Copies only built JS files from builder stage<br>- Installs only production dependencies<br>- Minimizes image size |

Command used to run the crawler:
```
./start_xvfb_and_run_cmd.sh && npm run start:prod --silent
```

Sources: [Dockerfile:1-54](), [.dockerignore:1-13]()

### Containerapp Implementation

The containerapp Dockerfile:

1. Uses Ubuntu Jammy as the base image
2. Installs required software:
   - Git
   - Docker
   - Node.js v20
3. Clones the gpt-crawler repository
4. Installs npm dependencies and Playwright
5. Sets up a data directory for mounting

The key scripts:

| Script | Location | Purpose |
|--------|----------|---------|
| run.sh | containerapp/ | Builds and runs the Docker container |
| init.sh | containerapp/data/ | Runs inside container to start crawler |

Sources: [containerapp/Dockerfile:1-36](), [containerapp/run.sh:1-17](), [containerapp/data/init.sh:1-11]()

### CI/CD Integration

The repository includes a GitHub workflow that builds and validates the Docker image as part of the CI process:

```mermaid
flowchart TD
    pr["Pull Request"] --> cicd["GitHub PR Workflow"]
    
    subgraph "CI/CD Pipeline"
        build["Build Job"]
        test["Test Job"]
        analysis["Static Analysis"]
        docker["Docker Build"]
        
        cicd --> build
        cicd --> test
        cicd --> analysis
        cicd --> docker
    end
```

Sources: [.github/workflows/pr.yml:40-50]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Docker not installed | Install Docker following the official documentation for your OS |
| Permission issues | Run commands with `sudo` or add your user to the docker group |
| Output file not generated | Verify volume mounts are correct<br>Check that `outputFileName` in config points to the correct location |
| Container exits unexpectedly | Check logs with `docker logs <container_id>`<br>Ensure the container has enough resources |

### Docker Container Logs

To view logs from a running or stopped container:

```bash
# For the latest container
docker logs $(docker ps -lq)

# For a specific container
docker logs <container_id>
```

Sources: [README.md:100-106](), [containerapp/README.md:1-15]()

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/server.ts](src/server.ts)
- [swagger.js](swagger.js)

</details>



## Purpose and Overview

This document details the API Server component of the GPT Crawler system. The API Server provides a RESTful interface for running website crawls programmatically without needing to use the command-line interface or Docker container. This makes it ideal for integrating GPT Crawler into other applications or services.

For information about local CLI usage, see [Local CLI Usage](#3.1). For details about Docker container deployment, see [Docker Container](#3.2).

## API Server Architecture

The API Server is built using Express.js and provides a simple HTTP interface to the core crawling functionality. It exposes endpoints that allow clients to submit crawling configurations and receive the processed output.

```mermaid
flowchart TD
    subgraph "API Server Components"
        Server["Express Server<br>src/server.ts"] -->|uses| CoreInterface["GPTCrawlerCore<br>Interface"]
        Server -->|serves| SwaggerDocs["Swagger API Docs<br>/api-docs"]
        Server -->|exposes| CrawlEndpoint["/crawl Endpoint"]
        CrawlEndpoint -->|validates with| ConfigSchema["configSchema"]
        CrawlEndpoint -->|instantiates| CrawlerCore["GPTCrawlerCore"]
        CrawlerCore -->|performs| Crawling["Web Crawling"]
        CrawlerCore -->|generates| Output["JSON Output"]
    end
    
    Client["API Client"] -->|"POST /crawl"| Server
    Server -->|"JSON Response"| Client
```

Sources: [src/server.ts:1-44](), [swagger.js:1-14]()

## Starting the API Server

The API Server can be started using the npm script provided in the package:

```
npm run start:server
```

By default, the server listens on port 3000 and hostname "localhost". These settings can be customized through environment variables.

### Configuration Options

The API Server can be configured using the following environment variables:

| Environment Variable | Default Value | Description |
|----------------------|---------------|-------------|
| API_PORT             | 3000          | The port on which the server listens |
| API_HOST             | "localhost"   | The hostname/IP address to bind to |

You can create a `.env` file in the project root to set these variables:

```
API_PORT=5000
API_HOST=0.0.0.0
```

Sources: [src/server.ts:12-16]()

## Request Flow

When a client makes a request to the API Server, the following sequence of events occurs:

```mermaid
sequenceDiagram
    participant Client
    participant Server as "API Server"
    participant Core as "GPTCrawlerCore"
    participant Websites as "Target Websites"
    
    Client->>Server: POST /crawl with configuration
    Server->>Server: Validate configuration
    Server->>Core: Create crawler instance
    Server->>Core: Call crawl()
    Core->>Websites: Crawl target pages
    Websites-->>Core: Return page content
    Core-->>Core: Process content
    Server->>Core: Call write()
    Core-->>Server: Return output filename
    Server->>Server: Read output file
    Server-->>Client: Return JSON content
```

Sources: [src/server.ts:22-38]()

## API Endpoints

### POST /crawl

This is the main endpoint for triggering a crawl operation.

**Request:**
- Method: POST
- Content-Type: application/json
- Body: JSON object matching the Config schema

**Example Request Body:**
```json
{
  "url": "https://www.example.com",
  "match": "https://www.example.com/**",
  "selector": "main",
  "maxPagesToCrawl": 10,
  "outputFileName": "example-output.json"
}
```

**Response:**
- Content-Type: application/json
- Body: The crawled content in JSON format

**Error Response:**
- Status Code: 500
- Body: JSON object with error details

Sources: [src/server.ts:22-38]()

## API Documentation

The API Server includes Swagger documentation to make it easier to understand and interact with the API. The Swagger UI is accessible at the `/api-docs` endpoint when the server is running.

```mermaid
flowchart LR
    subgraph "Swagger Integration"
        SwaggerConfig["swagger.js"] -->|generates| SwaggerOutput["swagger-output.json"]
        SwaggerOutput -->|consumed by| SwaggerUI["/api-docs endpoint"]
        Server["src/server.ts"] -->|mounts| SwaggerUI
    end
    
    Browser["Web Browser"] -->|access| SwaggerUI
```

Sources: [src/server.ts:20](), [swagger.js:1-14]()

## Integration with Core System

The API Server is an interface layer that sits on top of the GPTCrawlerCore class, providing HTTP access to its functionality. When a crawl request is received, the server:

1. Validates the incoming configuration using the same schema used by other interfaces
2. Instantiates a GPTCrawlerCore object with the validated config
3. Calls the crawl() method to perform the web crawling
4. Calls the write() method to generate the output file
5. Reads the output file and returns its contents as the API response

```mermaid
flowchart TD
    subgraph "System Interfaces"
        CLI["Command Line Interface"] -->|uses| Core
        Docker["Docker Container"] -->|uses| Core
        APIServer["API Server<br>src/server.ts"] -->|uses| Core
    end
    
    subgraph "Core Components"
        Core["GPTCrawlerCore"] -->|uses| Config["Configuration Schema"]
        Core -->|performs| Crawl["Web Crawling"]
        Core -->|generates| Output["Output Data"]
    end
    
    Client["API Client"] -->|"POST /crawl"| APIServer
    APIServer -->|validates| Config
    APIServer -->|JSON Response| Client
```

Sources: [src/server.ts:9](), [src/server.ts:22-38]()

## Deployment Considerations

The API Server can be deployed in various environments:

1. **Development**: Running locally for testing and integration
2. **Production**: Deployed to a server or cloud environment
3. **Containerized**: Running inside a Docker container

When deploying to production, consider:

- Setting up proper CORS configuration if accessing from different domains
- Configuring environment variables for port and host
- Adding authentication for secure access
- Setting up rate limiting to prevent abuse
- Implementing proper error handling and logging

Sources: [src/server.ts:18]()

## Error Handling

The API Server provides basic error handling for crawl operations. If an error occurs during the crawling process, the server responds with:

- HTTP status code 500
- JSON response containing an error message and details

For production deployments, you may want to enhance error handling with more detailed error types and appropriate status codes.

Sources: [src/server.ts:33-37]()

## Conclusion

The API Server provides a flexible way to integrate GPT Crawler functionality into other applications through a RESTful HTTP interface. By exposing the core crawling capabilities as an API, it enables programmatic access to website crawling for generating knowledge files for custom GPTs and assistants.

---

# Page: System Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/core.ts](src/core.ts)
- [src/main.ts](src/main.ts)
- [src/server.ts](src/server.ts)
- [swagger.js](swagger.js)

</details>



This document provides a detailed explanation of the core components that form the foundation of the GPT Crawler system. These components handle the essential operations of website crawling, content extraction, and data processing necessary to create knowledge files for OpenAI's custom GPTs and assistants.

For information about how these components fit into the broader system architecture, see [System Architecture](#4).

## Core Components Overview

The GPT Crawler system is built around several key components that work together to crawl websites and generate structured output:

```mermaid
graph TD
    subgraph "Core Components"
        GPTCore["GPTCrawlerCore class"]
        Crawl["crawl() function"]
        Write["write() function"]
        Helper["Helper Functions"]
    end
    
    GPTCore --> |"uses"| Crawl
    GPTCore --> |"uses"| Write
    Crawl --> |"uses"| PWCrawler["PlaywrightCrawler"]
    Crawl --> |"uses"| Helper
    Write --> |"reads from"| Storage["Dataset Storage"]
    Write --> |"generates"| Output["Output JSON Files"]
    
    subgraph "Interfaces"
        CLI["Command Line Interface"]
        Server["API Server"]
        Main["Main Script"]
    end
    
    CLI --> |"uses"| GPTCore
    Server --> |"instantiates"| GPTCore
    Main --> |"calls directly"| Crawl
    Main --> |"calls directly"| Write
    
    PWCrawler --> |"fetches"| Websites["Target Websites"]
    PWCrawler --> |"saves to"| Storage
```

Sources: [src/core.ts:243-264](), [src/main.ts:1-6](), [src/server.ts:9-44](), [src/cli.ts:76-77]()

## GPTCrawlerCore Class

The `GPTCrawlerCore` class is the primary entry point to the crawler's functionality. It encapsulates the crawling and writing operations in a unified interface that can be used by different parts of the system.

```mermaid
classDiagram
    class GPTCrawlerCore {
        +Config config
        +constructor(config: Config)
        +crawl() Promise~void~
        +write() Promise~PathLike~
    }
    
    GPTCrawlerCore --> "1" Config : has
    GPTCrawlerCore ..> crawl : calls
    GPTCrawlerCore ..> write : calls
```

The class has the following structure:
- It stores a configuration object that defines crawling parameters
- It provides a `crawl()` method to start the crawling process
- It provides a `write()` method to generate output files

The `GPTCrawlerCore` class is defined in [src/core.ts:243-264]():

Sources: [src/core.ts:243-264]()

## Crawling Subsystem

The crawling subsystem is responsible for fetching web pages, extracting content, and traversing websites according to specified rules.

### Crawl Function

The `crawl` function is the foundation of the crawling process. It:
1. Validates the provided configuration
2. Creates a `PlaywrightCrawler` instance with appropriate handlers
3. Starts the crawling process from the initial URL(s)

```mermaid
flowchart TD
    Start["crawl(config)"] --> Validate["Validate config"]
    Validate --> CheckNoCrawl{"process.env.NO_CRAWL === 'true'?"}
    CheckNoCrawl -- "Yes" --> End["Return"]
    CheckNoCrawl -- "No" --> CreateCrawler["Create PlaywrightCrawler"]
    CreateCrawler --> CheckSitemap{"Is URL a sitemap?"}
    CheckSitemap -- "Yes" --> DownloadUrls["Download list of URLs"]
    DownloadUrls --> AddRequests["Add URLs to crawler"]
    CheckSitemap -- "No" --> AddInitialUrl["Add initial URL to crawler"]
    AddRequests --> RunCrawler["Run crawler"]
    AddInitialUrl --> RunCrawler
    RunCrawler --> End
```

Sources: [src/core.ts:51-159]()

### PlaywrightCrawler and Request Handler

The system uses the Crawlee library's `PlaywrightCrawler` to handle the actual web crawling. The crawler is configured with:

1. A request handler that processes each crawled page
2. Pre-navigation hooks for resource filtering and cookie management
3. Limits on the number of pages to crawl

The request handler performs these operations for each page:

```mermaid
flowchart TD
    Start["requestHandler"] --> Title["Get page title"]
    Title --> Log["Log crawling progress"]
    Log --> HasSelector{"Has selector?"}
    HasSelector -- "Yes" --> IsXPath{"Is XPath?"}
    IsXPath -- "Yes" --> WaitXPath["waitForXPath()"]
    IsXPath -- "No" --> WaitSelector["page.waitForSelector()"]
    HasSelector -- "No" --> GetHTML["getPageHtml()"]
    WaitXPath --> GetHTML
    WaitSelector --> GetHTML
    GetHTML --> PushData["Push data to storage"]
    PushData --> HasVisitHook{"Has onVisitPage callback?"}
    HasVisitHook -- "Yes" --> CallVisitHook["Call onVisitPage"]
    HasVisitHook -- "No" --> EnqueueLinks["Enqueue links for further crawling"]
    CallVisitHook --> EnqueueLinks
    EnqueueLinks --> End["End"]
```

Sources: [src/core.ts:57-102]()

### Content Extraction

The system extracts content from web pages using two types of selectors:

- **CSS Selectors**: Standard method for selecting DOM elements (e.g., `.main-content`)
- **XPath Expressions**: More powerful method for complex content selection (e.g., `//div[@class='main-content']`)

The `getPageHtml` function handles both types of selectors and extracts the text content:

```mermaid
graph TD
    subgraph "getPageHtml function"
        Start["getPageHtml(page, selector)"] --> IsXPath{"Is selector XPath?"}
        IsXPath -- "Yes" --> EvaluateXPath["Evaluate XPath in browser"]
        IsXPath -- "No" --> QuerySelector["Query CSS selector in browser"]
        EvaluateXPath --> GetText["Extract text content"]
        QuerySelector --> GetText
        GetText --> Return["Return text"]
    end
```

Sources: [src/core.ts:13-32](), [src/core.ts:34-49]()

## Data Processing Subsystem

After crawling, the system processes the collected data and generates output files formatted for OpenAI's systems.

### Write Function

The `write` function:
1. Locates the crawled data JSON files in storage
2. Processes and organizes the data
3. Writes the data to one or more output files, splitting if necessary to respect size and token limits

```mermaid
flowchart TD
    Start["write(config)"] --> FindFiles["Find JSON files in storage"]
    FindFiles --> InitVars["Initialize variables"]
    InitVars --> ProcessLoop["For each JSON file"]
    ProcessLoop --> ReadFile["Read file content"]
    ReadFile --> ParseJSON["Parse JSON data"]
    ParseJSON --> AddContent["addContentOrSplit()"]
    AddContent --> CheckLimits{"Size/token limits exceeded?"}
    CheckLimits -- "Yes" --> WriteBatch["writeBatchToFile()"]
    CheckLimits -- "No" --> ContinueLoop["Continue to next file"]
    WriteBatch --> ContinueLoop
    ContinueLoop --> ProcessLoop
    ProcessLoop --> CheckRemaining{"Any remaining data?"}
    CheckRemaining -- "Yes" --> FinalWrite["Write remaining data"]
    CheckRemaining -- "No" --> ReturnPath["Return output file path"]
    FinalWrite --> ReturnPath
```

Sources: [src/core.ts:161-241]()

### Output File Management

The system intelligently manages output files based on two key constraints:

1. **File Size Limits**: Splits output into multiple files if a size threshold is exceeded
2. **Token Limits**: Ensures content stays within OpenAI's token limits for knowledge files

This approach ensures compatibility with OpenAI's systems by:
- Preventing files from exceeding maximum upload size
- Staying within token limits for effective processing
- Using sequential file naming (e.g., `output-1.json`, `output-2.json`)

Sources: [src/core.ts:171-194](), [src/core.ts:198-226]()

## Integration with Interface Components

The core components integrate with various interface components:

### Command Line Interface (CLI)

The CLI directly calls the standalone `crawl` and `write` functions:

```typescript
await crawl(config);
await write(config);
```

Sources: [src/cli.ts:76-77]()

### API Server

The API server instantiates the `GPTCrawlerCore` class and uses its methods:

```typescript
const crawler = new GPTCrawlerCore(validatedConfig);
await crawler.crawl();
const outputFileName = await crawler.write();
```

Sources: [src/server.ts:22-38]()

### Main Script

The main script calls the standalone functions with the default configuration:

```typescript
import { crawl, write } from "./core.js";
await crawl(defaultConfig);
await write(defaultConfig);
```

Sources: [src/main.ts:1-6]()

## Component Summary

| Component | Type | Purpose | File Location |
|-----------|------|---------|--------------|
| `GPTCrawlerCore` | Class | Main entry point that encapsulates crawler functionality | [src/core.ts:243-264]() |
| `crawl` | Function | Handles website crawling using PlaywrightCrawler | [src/core.ts:51-159]() |
| `write` | Function | Processes and outputs crawled data | [src/core.ts:161-241]() |
| `getPageHtml` | Helper Function | Extracts HTML content using selectors | [src/core.ts:13-32]() |
| `waitForXPath` | Helper Function | Waits for XPath expressions to match elements | [src/core.ts:34-49]() |
| `PlaywrightCrawler` | External Class | Handles browser automation for crawling | [src/core.ts:57-142]() |

The core components form a flexible, modular system that can be used through different interfaces while maintaining consistent functionality for crawling websites and generating knowledge files.

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.ts](src/config.ts)
- [src/core.ts](src/core.ts)
- [src/main.ts](src/main.ts)

</details>



This document provides a comprehensive explanation of how data moves through the gpt-crawler system during the website crawling and processing phases. It focuses on the path data takes from the initial URL fetching to the final output generation for use with OpenAI's custom GPTs. For information about the configuration options that control this flow, see [Configuration System](#4.3).

## Overview of Data Flow

The data flow in gpt-crawler follows a clear pipeline from input configuration to output files for OpenAI integration. The following diagram illustrates this high-level flow:

```mermaid
flowchart LR
    Config["Configuration\n(Config object)"] -->|"validated by configSchema"| Crawl["crawl() function"]
    Crawl -->|"uses"| PlaywrightC["PlaywrightCrawler"]
    PlaywrightC -->|"fetches"| Websites["Website Pages"]
    Websites -->|"returns HTML"| RequestHandler["requestHandler function"]
    RequestHandler -->|"extracts content with selector"| PageData["Page Data\n(title, URL, HTML)"]
    PageData -->|"pushData()"| Storage["storage/datasets/default/\n(JSON files)"]
    Storage -->|"processed by"| Write["write() function"]
    Write -->|"combines & limits"| OutputFiles["Output JSON file(s)"]
    
    style Config fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Crawl fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Write fill:#f5f5f5,stroke:#333,stroke-width:1px
    style OutputFiles fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/core.ts:51-159](), [src/core.ts:161-241](), [src/config.ts:9-88]()

## Configuration Validation and Initialization

Before any data processing begins, the system validates the provided configuration using the Zod schema defined in `configSchema`. This ensures that all required parameters are present and correctly formatted.

```mermaid
flowchart TB
    Config["User Configuration"] -->|"passed to"| GPTCrawlerCore["GPTCrawlerCore constructor"]
    GPTCrawlerCore -->|"stores config"| StoredConfig["this.config"]
    StoredConfig -->|"passed to"| CrawlMethod["crawl() method"]
    CrawlMethod -->|"calls"| CrawlFunction["crawl() function"]
    CrawlFunction -->|"validates with"| ConfigSchema["configSchema.parse()"]
    ConfigSchema -->|"if valid"| CrawlerInit["Initialize PlaywrightCrawler"]
    
    style Config fill:#f5f5f5,stroke:#333,stroke-width:1px
    style GPTCrawlerCore fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ConfigSchema fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/core.ts:243-252](), [src/core.ts:51-53](), [src/config.ts:9-88]()

## Crawling Process

### Crawler Initialization

The crawler initialization depends on whether the starting URL is a regular webpage or a sitemap XML file.

```mermaid
flowchart TB
    CrawlFunction["crawl(config)"] -->|"checks URL type"| URLCheck{"Is URL a sitemap?"}
    URLCheck -->|"Yes"| DownloadURLs["downloadListOfUrls()"]
    URLCheck -->|"No"| SingleURL["Single starting URL"]
    DownloadURLs -->|"returns array of URLs"| MultipleURLs["Multiple URLs from sitemap"]
    MultipleURLs -->|"addRequests()"| Crawler["PlaywrightCrawler"]
    SingleURL -->|"run([config.url])"| Crawler
    
    style CrawlFunction fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Crawler fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/core.ts:144-157]()

### Request Handling

For each URL, the crawler processes the page through the `requestHandler` function:

```mermaid
flowchart TB
    RequestHandler["requestHandler"] -->|"extracts"| Title["Page Title"]
    RequestHandler -->|"waits for selector\n(if configured)"| Selector["CSS or XPath selector"]
    Selector -->|"when found"| GetHTML["getPageHtml()"]
    GetHTML -->|"returns"| HTMLContent["Page HTML content"]
    RequestHandler -->|"saves data"| PushData["pushData()\n(to storage/datasets/default)"]
    RequestHandler -->|"executes if provided"| CustomFn["config.onVisitPage()"]
    RequestHandler -->|"extracts links"| EnqueueLinks["enqueueLinks()"]
    EnqueueLinks -->|"filters by"| MatchPattern["config.match patterns"]
    EnqueueLinks -->|"excludes by"| ExcludePattern["config.exclude patterns"]
    
    style RequestHandler fill:#f5f5f5,stroke:#333,stroke-width:1px
    style GetHTML fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PushData fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/core.ts:60-101]()

### Selector Processing

The system supports both CSS and XPath selectors for extracting content:

```mermaid
flowchart TB
    GetPageHTML["getPageHtml(page, selector)"] -->|"checks type"| SelectorType{"Selector type?"}
    SelectorType -->|"XPath\n(starts with /)"| XPathEval["document.evaluate()"]
    SelectorType -->|"CSS"| CSSQuery["document.querySelector()"]
    XPathEval -->|"iterates results"| TextXPath["Extract text content"]
    CSSQuery -->|"finds element"| TextCSS["Extract innerText"]
    TextXPath -->|"returns"| Content["Extracted content"]
    TextCSS -->|"returns"| Content
    
    style GetPageHTML fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SelectorType fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Content fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/core.ts:13-32]()

## Data Storage Process

### Intermediate Storage

During crawling, each processed page is saved as a separate JSON file in the `storage/datasets/default` directory using Crawlee's built-in storage mechanism. This happens through the `pushData()` function in the request handler.

### Output File Generation

After crawling, the system combines the individual JSON files into one or more output files:

```mermaid
flowchart TB
    Write["write(config)"] -->|"finds"| JSONFiles["JSON files in storage/datasets/default/"]
    JSONFiles -->|"reads each file"| ProcessFile["Process file content"]
    ProcessFile -->|"adds to"| CurrentResults["currentResults array"]
    CurrentResults -->|"checks size"| SizeCheck{"Size > maxFileSize?"}
    CurrentResults -->|"checks tokens"| TokenCheck{"Tokens > maxTokens?"}
    SizeCheck -->|"Yes"| WriteBatch["writeBatchToFile()"]
    TokenCheck -->|"Yes"| WriteBatch
    SizeCheck -->|"No"| Continue["Continue processing"]
    TokenCheck -->|"No"| Continue
    Continue -->|"after all files"| FinalCheck{"Any remaining data?"}
    FinalCheck -->|"Yes"| FinalWrite["Write final batch"]
    FinalCheck -->|"No"| Done["Return output file path"]
    FinalWrite -->|"completes"| Done
    
    style Write fill:#f5f5f5,stroke:#333,stroke-width:1px
    style JSONFiles fill:#f5f5f5,stroke:#333,stroke-width:1px
    style WriteBatch fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Done fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/core.ts:161-241]()

### File Size and Token Management

The system manages both file size and token count constraints:

```mermaid
flowchart TB
    AddContent["addContentOrSplit()"] -->|"stringifies data"| ContentString["JSON.stringify(data)"]
    ContentString -->|"checks"| TokenLimit{"Within token limit?"}
    TokenLimit -->|"Yes, but would exceed\ntotal tokens"| WriteBatchTokens["Write current batch"]
    TokenLimit -->|"Yes, within\ntotal tokens"| AddToResults["Add to currentResults"]
    ContentString -->|"checks"| SizeLimit{"Size > maxBytes?"}
    SizeLimit -->|"Yes"| WriteBatchSize["Write current batch"]
    SizeLimit -->|"No"| Continue["Continue processing"]
    
    style AddContent fill:#f5f5f5,stroke:#333,stroke-width:1px
    style TokenLimit fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SizeLimit fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/core.ts:198-226]()

## Core API Integration

The `GPTCrawlerCore` class provides a clean API for the crawling and writing process:

```mermaid
classDiagram
    class GPTCrawlerCore {
        +Config config
        +constructor(config: Config)
        +crawl(): Promise~void~
        +write(): Promise~PathLike~
    }
    
    class Config {
        +string url
        +string|string[] match
        +string|string[]? exclude
        +string? selector
        +number maxPagesToCrawl
        +string outputFileName
        +...other properties
    }
    
    GPTCrawlerCore --> Config : contains
```

Sources: [src/core.ts:243-266](), [src/config.ts:89-90]()

## Complete Data Flow Sequence Diagram

The following sequence diagram shows the complete flow of data through the system:

```mermaid
sequenceDiagram
    participant Client as "Client/User"
    participant Core as "GPTCrawlerCore"
    participant Crawler as "PlaywrightCrawler"
    participant Web as "Websites"
    participant Storage as "Storage/Dataset"
    participant Writer as "OutputWriter"
    
    Client->>Core: Create with config
    Client->>Core: crawl()
    Core->>Crawler: Initialize and configure
    
    alt URL is sitemap
        Crawler->>Web: downloadListOfUrls()
        Web-->>Crawler: List of URLs
        Crawler->>Crawler: addRequests(listOfUrls)
    else URL is regular page
        Crawler->>Crawler: run([config.url])
    end
    
    loop For each URL in queue
        Crawler->>Web: Navigate to page
        Web-->>Crawler: Page loaded
        Crawler->>Crawler: Extract title
        
        alt If selector specified
            Crawler->>Web: Wait for selector
        end
        
        Crawler->>Web: getPageHtml()
        Web-->>Crawler: HTML content
        Crawler->>Storage: pushData({title, url, html})
        
        alt If onVisitPage specified
            Crawler->>Crawler: Execute onVisitPage
        end
        
        Crawler->>Web: Extract links
        Crawler->>Crawler: Filter links by match/exclude
        Crawler->>Crawler: Enqueue filtered links
    end
    
    Client->>Core: write()
    Core->>Writer: Process stored data
    Writer->>Storage: Read JSON files
    Storage-->>Writer: JSON data
    
    loop For each JSON file
        Writer->>Writer: Add to currentResults
        Writer->>Writer: Check size and token limits
        
        alt If limits exceeded
            Writer->>Writer: Write batch to file
        end
    end
    
    alt If remaining data
        Writer->>Writer: Write final batch
    end
    
    Writer-->>Core: Return output file path
    Core-->>Client: Return output file path
```

Sources: [src/core.ts:51-266](), [src/main.ts:1-6]()

## Entry Points

The system can be invoked through several entry points, with the simplest being the main.ts file:

```mermaid
flowchart LR
    Main["main.ts"] -->|"uses defaultConfig"| Crawl["crawl(defaultConfig)"]
    Main -->|"uses defaultConfig"| Write["write(defaultConfig)"]
    
    Server["API Server"] -->|"receives config"| CoreClass["new GPTCrawlerCore(config)"]
    CoreClass -->|"calls"| CoreCrawl["core.crawl()"]
    CoreClass -->|"calls"| CoreWrite["core.write()"]
    
    CLI["Command Line Interface"] -->|"processes args to config"| CoreClass
```

Sources: [src/main.ts:1-6](), [src/core.ts:243-266]()

## Data Transformation Summary

The following table summarizes the key data transformations that occur during the crawling and processing:

| Stage | Input | Transformation | Output | Handled By |
|-------|-------|---------------|--------|------------|
| Configuration | User config | Validation | Validated Config object | `configSchema.parse()` |
| Crawling Initialization | Config object | Crawler setup | PlaywrightCrawler instance | `crawl()` function |
| Page Processing | URL | Web request & content extraction | Page data (title, URL, HTML) | `requestHandler` function |
| Data Storage | Page data | JSON serialization | Individual JSON files | `pushData()` function |
| Output Generation | Multiple JSON files | Combining & limiting | Final JSON output file(s) | `write()` function |
| Token Management | JSON data | Token counting | Split files if needed | `isWithinTokenLimit()` function |

Sources: [src/core.ts:51-241](), [src/config.ts:9-90]()

## System Constraints and Limitations

The data flow is constrained by several configurable limits:

1. **Maximum Pages**: Controlled by `maxPagesToCrawl` (default: 50)
2. **File Size**: Limited by `maxFileSize` (in MB, optional)
3. **Token Count**: Limited by `maxTokens` (optional, important for OpenAI integration)
4. **Resource Exclusions**: Certain resource types can be excluded from processing

These constraints ensure that the output remains manageable and suitable for use with OpenAI's custom GPTs, which have their own limitations on the size of knowledge files.

Sources: [src/config.ts:9-88](), [src/core.ts:172-174](), [src/core.ts:202-204]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.ts](config.ts)
- [src/config.ts](src/config.ts)
- [src/core.ts](src/core.ts)

</details>



This page provides a detailed examination of the Configuration System in the GPT Crawler project. The Configuration System is responsible for defining, validating, and implementing the settings that govern the crawler's behavior during website crawling and data processing. For information about basic configuration usage, see [Configuration](#2.2), and for overall system architecture, see [System Architecture](#4).

## 1. Configuration Architecture Overview

The Configuration System consists of three key components:

1. **Configuration Schema** - Defines all valid configuration options and their types
2. **Default Configuration** - Provides baseline settings
3. **Configuration Usage** - How the core system consumes and applies configuration

```mermaid
flowchart TD
    User["User"] --> |"Provides"| UserConfig["User Configuration"]
    DefaultConfig["defaultConfig"] --> |"Supplies defaults for"| ConfigMerge["Configuration Merging"]
    UserConfig --> |"Combined with defaults in"| ConfigMerge
    ConfigMerge --> |"Validated against"| ConfigSchema["configSchema (Zod)"]
    ConfigSchema --> |"Creates validated"| ValidConfig["Validated Config"]
    ValidConfig --> |"Used by"| GPTCrawlerCore["GPTCrawlerCore"]
    GPTCrawlerCore --> |"Controls"| Crawler["PlaywrightCrawler"]
    GPTCrawlerCore --> |"Controls"| Writer["Output Writer"]

    subgraph "Configuration System"
        DefaultConfig
        ConfigSchema
        ConfigMerge
        ValidConfig
    end

    subgraph "Core System"
        GPTCrawlerCore
        Crawler
        Writer
    end
```

Sources: [src/config.ts:9-88](), [config.ts:3-9](), [src/core.ts:243-264]()

## 2. Configuration Schema

The configuration schema defines all valid configuration options and enforces their types using the Zod validation library. It serves as both documentation and runtime validation.

### 2.1. Schema Definition

The configuration schema is defined in `src/config.ts` using Zod's schema builder. It provides strong typing and validation for all configuration options.

```mermaid
classDiagram
    class "configSchema" {
        +string url
        +string|string[] match
        +string|string[]? exclude
        +string? selector
        +number maxPagesToCrawl
        +string outputFileName
        +object|object[]? cookie
        +function? onVisitPage
        +number? waitForSelectorTimeout
        +string[]? resourceExclusions
        +number? maxFileSize
        +number? maxTokens
    }

    class "Config" {
        Type defined by Zod schema
    }

    configSchema -- Config : "infers"
```

Sources: [src/config.ts:9-88](), [src/config.ts:90]()

### 2.2. Configuration Options

The schema defines the following configuration options:

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `url` | string | Yes | Starting URL for crawling (can be a webpage or sitemap) |
| `match` | string or string[] | Yes | Pattern(s) to match for crawling links |
| `exclude` | string or string[] | No | Pattern(s) to exclude from crawling |
| `selector` | string | No | CSS or XPath selector for content extraction |
| `maxPagesToCrawl` | number | Yes | Maximum number of pages to crawl |
| `outputFileName` | string | Yes | Name of the output file |
| `cookie` | object or object[] | No | Cookie(s) to be set during crawling |
| `onVisitPage` | function | No | Custom function to run for each page |
| `waitForSelectorTimeout` | number | No | Timeout for waiting for a selector |
| `resourceExclusions` | string[] | No | Resource types to exclude from crawling |
| `maxFileSize` | number | No | Maximum file size (in MB) for output |
| `maxTokens` | number | No | Maximum number of tokens for output |

Sources: [src/config.ts:9-88]()

## 3. Default Configuration

A default configuration is provided in the root `config.ts` file. This serves as a starting point for users and ensures the system has sensible defaults.

```javascript
// Default configuration values
{
  url: "https://www.builder.io/c/docs/developers",
  match: "https://www.builder.io/c/docs/**",
  maxPagesToCrawl: 50,
  outputFileName: "output.json",
  maxTokens: 2000000,
}
```

This default configuration:
- Starts crawling at Builder.io's developer documentation
- Matches only URLs within the docs section
- Limits crawling to 50 pages
- Names the output file "output.json"
- Sets a token limit of 2 million tokens

Sources: [config.ts:3-9]()

## 4. Configuration Validation and Flow

### 4.1. Validation Process

The configuration undergoes validation before being used by the core system. This ensures that all options conform to the expected types and constraints.

```mermaid
sequenceDiagram
    participant User
    participant Config as "Configuration System"
    participant Core as "GPTCrawlerCore"
    participant Crawler as "Crawler"
    participant Writer as "Output Writer"

    User->>Config: Provide custom config
    Config->>Config: Merge with defaults
    Config->>Config: Validate using configSchema
    Config->>Core: Pass validated config
    Core->>Crawler: Initialize with config
    Core->>Writer: Initialize with config
    Crawler->>Crawler: Apply configuration options
    Writer->>Writer: Apply configuration options
```

Sources: [src/core.ts:51-52](), [src/core.ts:246-247]()

### 4.2. Configuration Usage in Core System

The validated configuration is used throughout the core system to control crawler behavior:

1. **Initialization**: The `GPTCrawlerCore` class is constructed with the configuration
2. **Validation**: The configuration is validated against the schema before crawling
3. **Crawler Setup**: The PlaywrightCrawler is configured based on provided options
4. **Content Extraction**: Selectors from the configuration are used to extract content
5. **Link Following**: Match and exclude patterns determine which links to follow
6. **Output Generation**: File size and token limits control output file generation

Sources: [src/core.ts:51-158](), [src/core.ts:161-241](), [src/core.ts:243-264]()

## 5. Configuration Usage Details

### 5.1. Crawler Configuration

The configuration directly influences how the PlaywrightCrawler operates:

```mermaid
flowchart TD
    Config["Config Object"] --> |"Controls"| CrawlerOptions["PlaywrightCrawler Options"]
    
    CrawlerOptions --> |"Sets"| MaxRequests["maxRequestsPerCrawl"]
    CrawlerOptions --> |"Configures"| RequestHandler["requestHandler"]
    CrawlerOptions --> |"Configures"| PreNavHooks["preNavigationHooks"]
    
    RequestHandler --> |"Uses"| Selector["selector"]
    RequestHandler --> |"Uses"| EnqueueLinks["match & exclude patterns"]
    PreNavHooks --> |"Uses"| Cookies["cookie"]
    PreNavHooks --> |"Uses"| ResourceExclusions["resourceExclusions"]
```

Key crawler configuration interactions:

1. `maxPagesToCrawl` → Sets the `maxRequestsPerCrawl` option
2. `selector` → Used for content extraction in the request handler
3. `match` and `exclude` → Used in `enqueueLinks` for link filtering
4. `cookie` → Applied in preNavigationHooks
5. `resourceExclusions` → Used to abort requests for specified resource types
6. `waitForSelectorTimeout` → Controls timeout for waiting for selectors

Sources: [src/core.ts:57-142](), [src/core.ts:60-101](), [src/core.ts:106-137]()

### 5.2. Output Writer Configuration

The configuration also controls how the output is generated:

1. `outputFileName` → Determines the base name for output files
2. `maxFileSize` → Controls when to split output into multiple files
3. `maxTokens` → Limits the number of tokens in each output file

Sources: [src/core.ts:161-241]()

## 6. Advanced Configuration Features

### 6.1. Custom Page Handling

The `onVisitPage` option allows for custom processing of each page:

```javascript
onVisitPage: async ({ page, pushData }) => {
  // Custom page processing logic
  const customData = await page.evaluate(() => {
    // Extract specific data from the page
    return { /* custom data */ };
  });
  
  // Add custom data to the output
  await pushData(customData);
}
```

This function receives the Playwright page object and a pushData function that can be used to add custom data to the output.

Sources: [src/config.ts:60-70](), [src/core.ts:87-89]()

### 6.2. Resource Management

The configuration provides options for controlling resource usage:

1. **Resource Exclusions**: The `resourceExclusions` option allows excluding specific resource types (images, scripts, etc.) from being fetched
2. **Output File Size Control**: The `maxFileSize` option limits the size of output files and automatically splits them
3. **Token Limiting**: The `maxTokens` option prevents output files from exceeding a certain token count (important for LLM context limits)

Sources: [src/config.ts:73-87](), [src/core.ts:124-137](), [src/core.ts:171-174](), [src/core.ts:202-220]()

## 7. Configuration Lifecycle

The configuration lifecycle encompasses creation, validation, and application:

```mermaid
stateDiagram-v2
    [*] --> UserConfig: User creates config
    UserConfig --> ConfigValidation: Pass to system
    ConfigValidation --> Invalid: Validation fails
    ConfigValidation --> ValidConfig: Validation succeeds
    
    Invalid --> [*]: Error thrown
    
    ValidConfig --> CoreInitialization: Pass to GPTCrawlerCore
    CoreInitialization --> CrawlerConfig: Configure crawler
    CoreInitialization --> WriterConfig: Configure writer
    
    CrawlerConfig --> Crawling: Start crawling
    Crawling --> ContentExtraction: Process pages
    ContentExtraction --> DataStorage: Store extracted data
    
    WriterConfig --> OutputGeneration: Configure output
    DataStorage --> OutputGeneration: Read stored data
    OutputGeneration --> OutputFiles: Write output files
    
    OutputFiles --> [*]: Complete
```

Sources: [src/core.ts:51-53](), [src/core.ts:243-264](), [src/core.ts:161-241]()

## Summary

The Configuration System provides a flexible yet type-safe way to control the GPT Crawler's behavior. Through Zod schema validation, it ensures that configuration options are valid while providing clear error messages when they're not. The system integrates seamlessly with the core crawler and output writer components to provide a cohesive experience.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [Dockerfile](Dockerfile)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides comprehensive information for developers who want to contribute to or modify the GPT Crawler codebase. It covers setting up a development environment, building and testing the project, and understanding the CI/CD pipeline and release process.

For information about using the crawler, refer to [Getting Started](#2) or [Basic Usage](#2.1).

## Project Setup

To set up the GPT Crawler project for development:

1. Ensure you have Node.js (version 16 or higher) installed on your system
2. Clone the repository from GitHub
3. Install dependencies:
   ```bash
   npm install
   ```
   This will also run the preinstall script which installs Playwright browser binaries automatically.

### Project Structure

The project follows a standard Node.js/TypeScript structure:

```
gpt-crawler/
├── .github/workflows/    # GitHub Actions workflow definitions
├── containerapp/         # Docker container application code
├── src/                  # Main source code
│   ├── cli.ts            # Command-line interface
│   ├── main.ts           # Main entry point
│   ├── server.ts         # API server
│   └── config.ts         # Configuration schema
├── config.ts             # Default configuration
├── Dockerfile            # Docker configuration
├── package.json          # NPM package definition
├── tsconfig.json         # TypeScript configuration
```

Sources: [package.json:1-60](), [tsconfig.json:1-16]()

## Build Process

The project is written in TypeScript and must be compiled to JavaScript before running:

```bash
npm run build
```

This runs the TypeScript compiler (`tsc`) which generates JavaScript files in the `dist/` directory according to the configuration in `tsconfig.json`.

The most important npm scripts for development include:

| Script | Description |
|--------|-------------|
| `npm run build` | Compiles TypeScript to JavaScript |
| `npm run start:dev` | Builds and runs the main crawler in development mode |
| `npm run start:cli` | Builds and runs the CLI version in development mode |
| `npm run start:server` | Builds and runs the API server in development mode |
| `npm run fmt` | Formats the code using Prettier |

Sources: [package.json:43-56](), [tsconfig.json:1-16]()

### Development Workflow

Below is the typical development workflow for contributing to the GPT Crawler project:

```mermaid
flowchart TD
    subgraph "Local Development"
        Clone["Clone Repository"] --> Install["npm install"]
        Install --> Build["npm run build"]
        Build --> RunDev["Run Development"]
        RunDev --> ModifyCode["Modify Code"]
        ModifyCode --> Build
    end
    
    subgraph "Contribution Process"
        ModifyCode --> CommitChanges["Commit Changes with\nConventional Commits"]
        CommitChanges --> CreatePR["Create Pull Request"]
        CreatePR --> CIChecks["CI Checks Run"]
        CIChecks --> PRReview["PR Review"]
        PRReview --> MergePR["Merge PR"]
    end
    
    subgraph "Release Process"
        MergePR --> SemanticRelease["semantic-release runs"]
        SemanticRelease --> BumpVersion["Version Bump"]
        BumpVersion --> UpdateChangelog["Update CHANGELOG.md"]
        UpdateChangelog --> CreateRelease["Create GitHub Release"]
        CreateRelease --> PublishNPM["Publish to npm"]
    end
```

Sources: [package.json:1-60](), [.github/workflows/pr.yml:1-58]()

## Testing

Currently, the project has limited formal testing infrastructure. The repository includes a placeholder test script:

```bash
npm run test
```

When adding new features or making changes:

1. Manually test your changes with different configurations
2. Run `npm run prettier:check` to ensure consistent code formatting
3. Build the project with `npm run build` to verify there are no TypeScript errors

Sources: [package.json:52]()

## CI/CD Pipeline

The project uses GitHub Actions for continuous integration and deployment. The main workflow is defined in `.github/workflows/pr.yml` and runs for every pull request.

### Pull Request Workflow

```mermaid
flowchart TD
    PR["Pull Request Created/Updated"] --> GHActions["GitHub Actions Triggered"]
    
    GHActions --> Build["build job\n- Setup Node.js\n- Install dependencies\n- Build project\n- Run tests"]
    GHActions --> StaticTests["static-tests job\n- Run Prettier check"]
    GHActions --> DockerBuild["build-docker job\n- Build Docker image"]
    GHActions --> SemanticPR["semantic-pr job\n- Validate PR title format"]
    
    Build --> PRChecks["All Checks Pass?"]
    StaticTests --> PRChecks
    DockerBuild --> PRChecks
    SemanticPR --> PRChecks
    
    PRChecks -->|"Yes"| ReadyForReview["Ready for Review"]
    PRChecks -->|"No"| FixIssues["Fix Issues"]
    FixIssues --> PR
```

Sources: [.github/workflows/pr.yml:1-58]()

## Release Process

The project uses `semantic-release` for managing releases with the following plugins:
- `@semantic-release/changelog`: Generates changelog files
- `@semantic-release/git`: Commits version changes back to the repository
- `@semantic-release/release-notes-generator`: Generates release notes

The workflow follows these steps:

1. Commit messages must follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:
   - `feat:` for new features (minor version bump)
   - `fix:` for bug fixes (patch version bump)
   - `BREAKING CHANGE:` for breaking changes (major version bump)

2. Pull request titles are validated to ensure they follow this convention

3. When merged to the main branch, `semantic-release` automatically:
   - Determines the next version based on commit types
   - Updates the `CHANGELOG.md` file
   - Creates a new GitHub release
   - Publishes the package to npm

Sources: [package.json:25-28](), [package.json:44](), [.github/workflows/pr.yml:51-57]()

## Docker Development

The project includes Docker support for containerized development and deployment:

1. Build the Docker image:
   ```bash
   docker build -t gpt-crawler .
   ```

2. Run the Docker container:
   ```bash
   docker run -it gpt-crawler
   ```

### Dockerfile Structure

The Dockerfile uses a multi-stage build process:

1. Builder stage:
   - Uses `apify/actor-node-playwright-chrome:18` as base image
   - Installs all dependencies
   - Builds the TypeScript code

2. Final stage:
   - Uses the same base image
   - Copies only the built files from the builder stage
   - Installs only production dependencies
   - Configures the runtime environment

This approach creates a smaller final image with only the required runtime components.

Sources: [Dockerfile:1-54]()

## Code Organization

The GPT Crawler project is organized around these key components:

```mermaid
flowchart TD
    subgraph "Entry Points"
        Main["main.ts\nDirect crawler execution"]
        CLI["cli.ts\nCommand-line interface"]
        Server["server.ts\nREST API server"]
    end
    
    subgraph "Core Components"
        Config["config.ts\nConfiguration schema"]
        Core["GPTCrawlerCore\nCrawler implementation"]
        Storage["Dataset storage"]
        Writer["Output writer"]
    end
    
    subgraph "External Dependencies"
        Playwright["Playwright\nBrowser automation"]
        Crawlee["Crawlee\nCrawling framework"]
    end
    
    Main --> Core
    CLI --> Core
    Server --> Core
    
    Core --> Config
    Core --> Storage
    Core --> Writer
    Core --> Crawlee
    Crawlee --> Playwright
```

Sources: [package.json:8-23](), [tsconfig.json:14]()

## Code Formatting and Style

The project uses Prettier for code formatting:

1. Format your code before committing:
   ```bash
   npm run fmt
   ```

2. Verify formatting:
   ```bash
   npm run prettier:check
   ```

The project also uses Husky for Git hooks, which is set up during the `prepare` script to enforce coding standards.

Sources: [package.json:54-56](), [package.json:36]()

---

# Page: Project Setup

# Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document outlines the process for setting up the gpt-crawler project development environment. It covers prerequisites, installation steps, configuration options, and how to start the development process. For information on building the project, see [Build Process](#5.2), and for testing, refer to [Testing](#5.3).

## Prerequisites

Before setting up the gpt-crawler project, ensure you have the following prerequisites installed:

- **Node.js**: Version 16.0.0 or higher
- **npm** or **yarn**: For package management
- **Git**: For version control

Sources: [package.json:1-60]()

## Installation Steps

Follow these steps to set up the gpt-crawler development environment:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Install Playwright Browsers"]
    C --> D["Configure Environment Variables"]
    D --> E["Build Project"]
```

### 1. Clone the Repository

```bash
git clone https://github.com/BuilderIO/gpt-crawler.git
cd gpt-crawler
```

### 2. Install Dependencies

```bash
npm install
```

This command runs the `npm install` process which also triggers the `preinstall` script that automatically installs Playwright browsers.

Sources: [package.json:43-46]()

### 3. Configure Environment Variables

Create a `.env` file in the project root directory based on the provided example:

```bash
cp .env.example .env
```

Then edit the `.env` file to customize your configuration:

| Environment Variable | Description | Default Value |
|---------------------|-------------|---------------|
| API_PORT | Port for the API server | 5000 |
| API_HOST | Host for the API server | localhost |
| MAX_PAGES_TO_CRAWL | Maximum number of pages to crawl | 45 |
| NODE_ENV | Environment (development/production) | development |

Sources: [.env.example:1-4]()

## Project Structure

The gpt-crawler project follows a standard TypeScript project structure:

```mermaid
graph TD
    subgraph "Project Structure"
        root["Project Root"] --> srcDir["src/"]
        root --> configFile["config.ts"]
        root --> packageJSON["package.json"]
        root --> tsconfig["tsconfig.json"]
        root --> envFiles[".env / .env.example"]
        
        srcDir --> mainTS["main.ts"]
        srcDir --> cliTS["cli.ts"]
        srcDir --> serverTS["server.ts"]
        srcDir --> configTS["config.ts"]
        srcDir --> utilsDir["utils/"]
    end
```

Sources: [package.json:1-60](), [tsconfig.json:1-15]()

## Development Environment

The project uses TypeScript with modern ES2022 features. The TypeScript configuration extends Apify's base configuration and includes:

- ES2022 module and target support
- Node.js module resolution
- DOM library support
- Strict type checking

Sources: [tsconfig.json:1-15]()

## Start Development

The project provides several npm scripts for different development scenarios:

```mermaid
flowchart LR
    dev["Development Mode"] --> devScript["npm run start:dev"]
    cli["CLI Mode"] --> cliScript["npm run start:cli"]
    server["API Server"] --> serverScript["npm run start:server"]
    build["Build Project"] --> buildScript["npm run build"]
    format["Format Code"] --> formatScript["npm run fmt"]
```

### Available Scripts

| Script | Description | Command |
|--------|-------------|---------|
| start:dev | Start in development mode | `npm run start:dev` |
| start:cli | Start CLI in development mode | `npm run start:cli` |
| start:server | Start API server in development mode | `npm run start:server` |
| start:prod | Start in production mode | `npm run start:prod` |
| build | Build the TypeScript project | `npm run build` |
| fmt | Format code with Prettier | `npm run fmt` |

Sources: [package.json:43-56]()

## Development Workflow

Here's a typical development workflow for the gpt-crawler project:

```mermaid
flowchart TD
    A["Edit Source Code"] --> B["Build Project"]
    B --> C["Run in Development Mode"]
    C --> D["Test Functionality"]
    D --> A
    
    subgraph "Build Process"
        B --- B1["npm run build"]
        B1 --- B2["TypeScript Compilation"]
        B2 --- B3["Output to ./dist"]
    end
    
    subgraph "Run Options"
        C --- C1["CLI Mode"]
        C --- C2["Server Mode"]
        C --- C3["Standard Mode"]
    end
```

Sources: [package.json:43-56](), [tsconfig.json:1-15]()

## Dependencies Overview

The project relies on several key dependencies:

| Dependency | Purpose |
|------------|---------|
| crawlee | Web crawling library |
| playwright | Browser automation |
| express | API server |
| commander | CLI interface |
| dotenv | Environment variable management |
| typescript | TypeScript support |
| prettier | Code formatting |
| zod | Schema validation |

Sources: [package.json:9-42]()

## Troubleshooting

### Common Issues

1. **Playwright Browser Installation Failures**:
   - Ensure you have sufficient permissions
   - Run `npx playwright install` manually

2. **TypeScript Build Errors**:
   - Check for type errors in your code
   - Ensure TypeScript version compatibility

3. **Environment Variables Not Loaded**:
   - Verify the .env file exists
   - Ensure dotenv is properly imported

Sources: [package.json:43-46]()

## Next Steps

After setting up your development environment, you can:

1. Learn about the [Basic Usage](#2.1) of gpt-crawler
2. Explore the [Configuration](#2.2) options
3. Understand the [Core Components](#4.1) of the system

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document explains how to build the gpt-crawler project from source code, including the build configuration, scripts, and outputs. For information about setting up a development environment, see [Project Setup](#5.1).

## Overview of the Build System

The gpt-crawler project uses TypeScript as its primary language and is compiled to JavaScript using the TypeScript compiler (tsc). The build process is configured through `package.json` scripts and `tsconfig.json`.

```mermaid
flowchart TD
    subgraph "BuildProcess"
        SourceFiles["Source Files (.ts)"] --> |"tsc"| TSCompiler["TypeScript Compiler"]
        TSCompiler --> OutputFiles["Output Files (.js in dist/)"]
        OutputFiles --> EntryPoints["Entry Points"]
        EntryPoints --> MainJS["dist/src/main.js"]
        EntryPoints --> CLIJS["dist/src/cli.js"] 
        EntryPoints --> ServerJS["dist/src/server.js"]
    end
```

Sources: [package.json:53](), [tsconfig.json:1-15]()

## TypeScript Configuration

The project's TypeScript configuration is defined in the `tsconfig.json` file, which extends the `@apify/tsconfig` base configuration.

```mermaid
flowchart TD
    subgraph "TypeScriptConfiguration"
        TSConfig["tsconfig.json"] --> BaseConfig["@apify/tsconfig"]
        TSConfig --> CompilerOptions["Compiler Options"]
        CompilerOptions --> ModuleSystem["module: ES2022"]
        CompilerOptions --> TargetRuntime["target: ES2022"]
        CompilerOptions --> OutputDirectory["outDir: dist"]
        CompilerOptions --> ModuleResolution["moduleResolution: node"]
        CompilerOptions --> StrictTypeChecking["strict: true"]
        CompilerOptions --> SkipLibCheck["skipLibCheck: true"]
        CompilerOptions --> IncludeDOM["lib: [DOM]"]
        TSConfig --> IncludePaths["include"]
        IncludePaths --> SrcFiles["./src/**/*"]
        IncludePaths --> ConfigTS["config.ts"]
    end
```

Key configuration settings:

| Setting | Value | Description |
|---------|-------|-------------|
| Module System | ES2022 | Determines the module system for the output JavaScript |
| Target | ES2022 | Specifies the ECMAScript target version |
| Output Directory | dist | Where compiled JavaScript files are placed |
| Module Resolution | node | Uses Node.js-style module resolution |
| Type Checking | strict: true | Enables strict type checking |
| Libraries | DOM | Includes DOM types for browser-related code |
| Included Files | src/**/* & config.ts | TypeScript files to be compiled |

Sources: [tsconfig.json:1-15]()

## Build Commands and Scripts

The project provides several npm scripts for building and running different components:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `tsc` | Compiles TypeScript to JavaScript |
| `start:dev` | `cross-env NODE_ENV=development npm run build && node dist/src/main.js` | Builds and runs main entry point in development mode |
| `start:prod` | `node dist/src/main.js` | Runs the built main entry point in production mode |
| `start:cli` | `cross-env NODE_ENV=development npm run build && node dist/src/cli.js` | Builds and runs the CLI in development mode |
| `start:server` | `NODE_ENV=development node swagger.js && npm run build && node dist/src/server.js` | Builds and runs the API server with Swagger documentation |

Sources: [package.json:43-56]()

## Building the Project

To build gpt-crawler from source:

1. Install dependencies:
   ```bash
   npm install
   ```

2. Build the project:
   ```bash
   npm run build
   ```

The build command runs the TypeScript compiler which processes all `.ts` files according to the configuration in `tsconfig.json` and outputs `.js` files to the `dist` directory.

```mermaid
flowchart LR
    subgraph "BuildCommandFlow"
        NPMBuild["npm run build"] --> TSC["tsc"]
        TSC --> ProcessFiles["Process .ts files"]
        ProcessFiles --> OutputJS["Output .js files to dist/"]
    end
```

Sources: [package.json:53]()

## Build Output Structure

The build process creates a `dist` directory that mirrors the structure of the source code. The main entry points in the compiled output are:

- `dist/src/main.js` - Main application
- `dist/src/cli.js` - Command-line interface 
- `dist/src/server.js` - API server

The package.json also configures the CLI binary:

```json
"bin": {
  "gpt-crawler": "./dist/src/cli.js"
}
```

This allows the CLI to be executed directly as `gpt-crawler` when the package is installed globally.

Sources: [package.json:5-7]()

## Running the Built Application

After building, you can run different components of the application using the provided npm scripts:

```mermaid
flowchart TD
    subgraph "ExecutionScripts"
        Build["npm run build"] --> |"Creates"| DistDir["dist/ directory"]
        
        DistDir --> StartDev["npm run start:dev"]
        DistDir --> StartProd["npm run start:prod"]
        DistDir --> StartCLI["npm run start:cli"]
        DistDir --> StartServer["npm run start:server"]
        
        StartDev --> MainJS["node dist/src/main.js (dev)"]
        StartProd --> MainJSProd["node dist/src/main.js (prod)"]
        StartCLI --> CLIJS["node dist/src/cli.js"]
        StartServer --> ServerJS["node dist/src/server.js"]
    end
```

### Main Application

```bash
# Development mode
npm run start:dev

# Production mode
npm run start:prod
```

### Command Line Interface

```bash
npm run start:cli
```

### API Server

```bash
npm run start:server
```

Sources: [package.json:46-51]()

## Code Formatting

The project uses Prettier for code formatting. Before committing changes, you should run:

```bash
# Format code
npm run fmt

# Check if code is properly formatted
npm run prettier:check
```

Sources: [package.json:54-55]()

## Environment Configuration

The build and execution scripts use `cross-env` to set environment variables in a cross-platform compatible way. Development scripts set `NODE_ENV=development` to configure the application for development mode.

Sources: [package.json:49-50]()

## Continuous Integration

The project is configured with `semantic-release` for automated versioning and releases. For more information on the CI/CD pipeline, see [CI/CD Pipeline](#5.4).

Sources: [package.json:44]()

## Troubleshooting Common Build Issues

If you encounter build problems:

1. Ensure dependencies are installed correctly:
   ```bash
   npm install
   ```

2. Check for TypeScript errors in your code.

3. Verify your Node.js version is compatible.

4. Try clearing the build output and rebuilding:
   ```bash
   rm -rf dist
   npm run build
   ```

## Summary

The build process for gpt-crawler is straightforward:

1. TypeScript source files are compiled using `tsc` according to `tsconfig.json` configuration
2. Compiled JavaScript files are output to the `dist` directory
3. Various npm scripts allow running different parts of the application
4. The compiled CLI is made available as a binary named `gpt-crawler`

This build system ensures that the TypeScript code is properly compiled to JavaScript for various execution environments.

Sources: [package.json:1-60](), [tsconfig.json:1-15]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [Dockerfile](Dockerfile)
- [package.json](package.json)

</details>



This document describes the current testing infrastructure and practices for the GPT Crawler project. It outlines existing test procedures, CI/CD integration, and provides recommendations for future test implementation. For information about the build process, see [Build Process](#5.2), and for details on the CI/CD pipeline, see [CI/CD Pipeline](#5.4).

## Current Testing State

At present, GPT Crawler has a minimal testing infrastructure. The repository does not include a formal test framework or test suite, as evidenced by the `test` script in the package.json:

```
npm run test
```

This script outputs a placeholder message indicating that tests need to be created.

Sources: [package.json:52-52]()

## Static Analysis

While automated functional tests are not yet implemented, the project does employ static analysis through Prettier for code formatting verification.

### Code Style Checks

The repository uses Prettier to enforce consistent code formatting. This is integrated into the development workflow and CI pipeline.

```mermaid
flowchart TB
    subgraph "Static Analysis"
        dev["Developer"] -->|runs locally| prettier["Prettier Check"]
        ci["CI Pipeline"] -->|runs on PR| prettier
        prettier -->|validates| codeStyle["Code Style Conformance"]
    end
```

You can run the Prettier check locally using:

```
npm run prettier:check
```

For automatic formatting, use:

```
npm run fmt
```

Sources: [package.json:54-55](), [.github/workflows/pr.yml:28-39]()

## CI Pipeline Testing

Despite the lack of functional tests, the pull request workflow includes testing steps to ensure code quality and build integrity.

### Pull Request Workflow

The GitHub Actions workflow for pull requests includes several verification steps:

```mermaid
flowchart TB
    subgraph "PR Workflow Testing Steps"
        checkout["Checkout Code"] --> setup["Setup Node.js"]
        setup --> install["Install Dependencies"]
        install --> build["Build Project"]
        build --> test["Run Test Script"]
        test --> sizeCheck["Compressed Size Check"]
        test --> staticTests["Static Tests"]
        test --> dockerBuild["Docker Build"]
        test --> semanticPR["Validate PR Title"]
    end
```

Sources: [.github/workflows/pr.yml:11-57]()

## Test Recommendations

Based on the nature of GPT Crawler as a web crawling application, here are recommended testing approaches for future implementation:

### Unit Testing

```mermaid
flowchart LR
    subgraph "Recommended Unit Tests"
        config["ConfigValidator"] -->|tests| schemaValidation["Config Schema Validation"]
        tokenizer["TokenCounter"] -->|tests| tokenCalculation["Token Calculation Logic"]
        writer["OutputWriter"] -->|tests| outputFormatting["Output JSON Formatting"]
        selectors["SelectorProcessor"] -->|tests| contentExtraction["Content Extraction Logic"]
    end
```

Unit tests should focus on individual components like configuration validation, token counting, and output formatting.

### Integration Testing

```mermaid
flowchart TB
    subgraph "Recommended Integration Tests"
        crawler["GPTCrawlerCore"] -->|integration test| configSystem["Configuration System"]
        crawler -->|integration test| storageSystem["Storage System"]
        crawler -->|integration test| outputGeneration["Output Generation"]
        apiServer["API Server"] -->|integration test| endpoints["API Endpoints"]
    end
```

Integration tests should verify the interaction between major components.

### End-to-End Testing

```mermaid
flowchart LR
    subgraph "Recommended E2E Tests"
        cli["CLI Interface"] -->|e2e test| crawlExecution["Complete Crawl Execution"]
        docker["Docker Container"] -->|e2e test| containerizedRun["Containerized Run"]
        apiTest["API Testing"] -->|e2e test| fullApiFlow["Full API Flow"]
    end
```

End-to-end tests should validate the complete workflow from user input to output generation.

## Testing Structure for Web Crawlers

Given the specific nature of the application, here's a recommended testing architecture tailored for web crawlers:

```mermaid
flowchart TB
    subgraph "Web Crawler Testing Architecture"
        unitTests["Unit Tests"] -->|verify| components["Individual Components"]
        components --> configValidator["ConfigValidator"]
        components --> tokenCounter["TokenCounter"]
        components --> outputWriter["OutputWriter"]
        
        integrationTests["Integration Tests"] -->|verify| componentInteractions["Component Interactions"]
        componentInteractions --> crawlerConfig["Crawler-Config"]
        componentInteractions --> crawlerStorage["Crawler-Storage"]
        componentInteractions --> crawlerOutput["Crawler-Output"]
        
        mockTests["Mock-based Tests"] -->|verify with| fakeResponses["Mock HTTP Responses"]
        fakeResponses --> selectors["Selector Behavior"]
        fakeResponses --> contentExtraction["Content Extraction"]
        fakeResponses --> linkFollowing["Link Following Logic"]
        
        e2eTests["E2E Tests"] -->|verify with| sandboxedEnvironment["Sandboxed Environment"]
        sandboxedEnvironment --> staticTestSite["Static Test Website"]
        sandboxedEnvironment --> crawlBehavior["Complete Crawl Behavior"]
    end
```

Sources: [package.json:9-23](), [package.json:24-41]()

## Getting Started with Testing

To implement tests for GPT Crawler, consider the following steps:

1. **Choose a testing framework**:
   - Jest or Vitest for unit and integration testing
   - Playwright Test for end-to-end testing (already a dependency)

2. **Create test directory structure**:
   ```
   /tests
   ├── unit/
   ├── integration/
   └── e2e/
   ```

3. **Update package.json**:
   - Add test commands for different test types
   - Configure test framework settings

4. **Update CI pipeline**:
   - Modify PR workflow to run the new test suite
   - Consider test coverage requirements

Sources: [.github/workflows/pr.yml:23-24](), [package.json:52-52]()

## Docker Testing

The project includes Docker support, which can be utilized for testing in isolated environments:

```mermaid
flowchart LR
    subgraph "Docker Testing Flow"
        dockerfile["Dockerfile"] -->|builds| image["GPT Crawler Image"]
        image -->|runs| containerTest["Containerized Tests"]
        containerTest -->|verifies| isolatedBehavior["Behavior in Isolation"]
    end
```

Sources: [Dockerfile:1-54](), [.github/workflows/pr.yml:40-50]()

## Conclusion

While GPT Crawler currently lacks a comprehensive testing infrastructure, the project has the foundation for implementing robust testing practices. The existing CI pipeline and static analysis provide a starting point that can be expanded to include functional tests at various levels of the testing pyramid.

When implementing tests, focus on critical paths such as:
- Configuration validation
- Web crawling behavior
- Content extraction and processing
- Token calculation
- Output generation

Adopting a test-driven development approach for new features would help build up test coverage over time.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.husky/pre-commit](.husky/pre-commit)
- [Dockerfile](Dockerfile)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline implemented in the GPT Crawler project. It covers the automated workflows for pull requests and releases, Docker image building, and local development tooling to ensure code quality.

For information about the release process and versioning, see [Release Process](#5.5).

## Overview

The GPT Crawler project implements a comprehensive CI/CD pipeline using GitHub Actions. This pipeline automatically builds, tests, and validates code changes as well as handles releases and deployments.

```mermaid
flowchart TD
    subgraph "Code Changes"
        Dev["Developer"] -->|"makes changes"| LocalRepo["Local Repository"]
        LocalRepo -->|"git push"| GitHub["GitHub Repository"]
    end

    subgraph "Pull Request Flow"
        GitHub -->|"creates PR"| PR["Pull Request"]
        PR -->|"triggers"| PRWorkflow["PR Workflow (pr.yml)"]
        
        PRWorkflow -->|"runs"| Build["Build & Test Job"]
        PRWorkflow -->|"runs"| Static["Static Tests Job"]
        PRWorkflow -->|"runs"| DockerBuild["Docker Build Job"] 
        PRWorkflow -->|"runs"| SemanticPR["Semantic PR Validation"]
        
        Build & Static & DockerBuild & SemanticPR -->|"pass/fail"| PRStatus["PR Status"]
    end

    subgraph "Release Flow"
        GitHub -->|"merge to main"| MainBranch["Main Branch"]
        MainBranch -->|"triggers"| ReleaseWorkflow["Release Workflow (release.yml)"]
        
        ReleaseWorkflow -->|"runs"| SemanticRelease["semantic-release"]
        SemanticRelease -->|"creates"| Release["GitHub Release"]
        SemanticRelease -->|"publishes"| NPMPackage["NPM Package"]
    end

    subgraph "Docker Deployment"
        DockerBuild -->|"creates"| DockerImage["gpt-crawler Image"]
    end
```

Sources: [.github/workflows/pr.yml:1-58](), [.github/workflows/release.yml:1-24](), [Dockerfile:1-54](), [.husky/pre-commit:1-4]()

## Pull Request Workflow

The pull request workflow is triggered whenever a pull request is opened, reopened, synchronized, or edited. It ensures code quality by running a series of automated checks.

### Jobs in the Pull Request Workflow

| Job | Purpose | Key Tasks |
|-----|---------|-----------|
| Build and Test | Verify the build process and functionality | Install dependencies, build project, run tests, check bundle size |
| Static Tests | Check code style and formatting | Run Prettier checks |
| Docker Build | Ensure Docker image builds correctly | Build Docker image (without pushing) |
| Semantic PR | Validate PR title format | Check that PR title follows conventional commit format |

```mermaid
flowchart TD
    PR["Pull Request"] -->|"triggers"| PRWorkflow["pr.yml workflow"]
    
    subgraph "Build and Test Job"
        PRWorkflow -->|"runs"| Checkout1["actions/checkout@v2"]
        Checkout1 -->|"runs"| SetupNode1["actions/setup-node@v2"]
        SetupNode1 -->|"runs"| Install1["npm i"]
        Install1 -->|"runs"| Build["npm run build"]
        Build -->|"runs"| Test["npm run test"]
        Test -->|"runs"| Size["compressed-size-action"]
    end
    
    subgraph "Static Tests Job"
        PRWorkflow -->|"runs"| Checkout2["actions/checkout@v2"]
        Checkout2 -->|"runs"| SetupNode2["actions/setup-node@v2"]
        SetupNode2 -->|"runs"| Install2["npm i"]
        Install2 -->|"runs"| Prettier["npm run prettier:check"]
    end
    
    subgraph "Docker Build Job"
        PRWorkflow -->|"runs"| Checkout3["actions/checkout@v2"]
        Checkout3 -->|"runs"| DockerBuild["docker/build-push-action@v2"]
    end
    
    subgraph "Semantic PR Job"
        PRWorkflow -->|"runs"| SemanticPR["amannn/action-semantic-pull-request@v5"]
    end
```

Sources: [.github/workflows/pr.yml:1-58]()

### Build and Test Job

The build and test job is responsible for ensuring that the code can be successfully built and that all tests pass. It:

1. Checks out the repository code
2. Sets up Node.js 18
3. Installs dependencies
4. Builds the project
5. Runs tests
6. Checks the size of the build artifacts

### Static Tests Job

The static tests job ensures that code follows the project's style guidelines:

1. Runs after the build job completes successfully
2. Uses Prettier to verify code formatting

### Docker Build Job

The Docker build job ensures that the Docker image can be built correctly:

1. Runs after the build job completes successfully
2. Builds the Docker image using the project's Dockerfile
3. Does not push the image (just verifies it builds correctly)

### Semantic PR Validation

This job enforces conventional commit message formatting for pull request titles:

1. Uses the action-semantic-pull-request action
2. Ensures PR titles follow patterns like "feat: add new feature" or "fix: resolve issue"

Sources: [.github/workflows/pr.yml:1-58]()

## Release Workflow

The release workflow is triggered when code is pushed to the main branch, typically after a pull request is merged.

```mermaid
flowchart TD
    MergeToMain["Merge to main branch"] -->|"triggers"| ReleaseWorkflow["release.yml workflow"]
    
    ReleaseWorkflow -->|"runs"| Checkout["actions/checkout@v2"]
    Checkout -->|"runs"| SetupNode["actions/setup-node@v2"]
    SetupNode -->|"runs"| Install["npm i"]
    Install -->|"runs"| Build["npm run build"]
    Build -->|"runs"| SemanticRelease["npm run semantic-release"]
    
    SemanticRelease -->|"creates"| GitHubRelease["GitHub Release"]
    SemanticRelease -->|"publishes"| NPMPackage["NPM Package"]
    SemanticRelease -->|"updates"| Changelog["CHANGELOG.md"]
```

Sources: [.github/workflows/release.yml:1-24]()

The release job:

1. Checks out the repository code
2. Sets up Node.js 18
3. Installs dependencies
4. Builds the project
5. Runs semantic-release with GitHub and NPM tokens

### Semantic Release

Semantic-release automates the version management and package publishing process by:

1. Analyzing commits since the last release to determine the new version number
2. Generating release notes and updating the changelog
3. Creating a GitHub release
4. Publishing the package to NPM

Sources: [.github/workflows/release.yml:1-24]()

## Docker Build Process

The Docker build process uses a multi-stage build approach to optimize the final image size.

```mermaid
flowchart TD
    Dockerfile["Dockerfile"] -->|"defines"| BuilderStage["Builder Stage"]
    Dockerfile -->|"defines"| FinalStage["Final Stage"]
    
    subgraph "Builder Stage"
        BaseImage1["apify/actor-node-playwright-chrome:18"] -->|"used as"| Builder["Builder Image"]
        PackageJSON["package.json"] -->|"copied to"| Builder
        Builder -->|"runs"| NPMInstallDev["npm install --include=dev"]
        SourceCode["Source Files"] -->|"copied to"| Builder
        Builder -->|"runs"| BuildProject["npm run build"]
    end
    
    subgraph "Final Stage"
        BaseImage2["apify/actor-node-playwright-chrome:18"] -->|"used as"| Final["Final Image"]
        Builder -->|"dist folder copied to"| Final
        PackageJSON -->|"copied to"| Final
        Final -->|"runs"| NPMInstallProd["npm install --omit=dev --omit=optional"]
        Final -->|"configured to run"| StartCmd["start_xvfb_and_run_cmd.sh && npm run start:prod"]
    end
```

Sources: [Dockerfile:1-54]()

### Builder Stage

The first stage in the Docker build process:

1. Uses `apify/actor-node-playwright-chrome:18` as the base image
2. Copies package.json and package-lock.json to leverage Docker layer caching
3. Installs all dependencies (including development dependencies)
4. Copies source files
5. Builds the project

### Final Stage

The second stage creates the optimized production image:

1. Uses the same base image
2. Copies only the built files from the builder stage
3. Installs only production dependencies
4. Configures the container to run the application

This multi-stage approach ensures that the final image is smaller and doesn't contain unnecessary development dependencies or build artifacts.

Sources: [Dockerfile:1-54]()

## Local Development CI

To ensure code quality before changes even reach the CI pipeline, the project implements local checks using Git hooks.

```mermaid
flowchart LR
    Developer["Developer"] -->|"makes changes"| LocalCode["Local Code"]
    LocalCode -->|"git commit"| PreCommitHook["pre-commit Hook"]
    PreCommitHook -->|"runs"| Formatting["npm run fmt"]
    Formatting -->|"pass"| Commit["Commit Created"]
    Formatting -->|"fail"| FixErrors["Fix Formatting Errors"]
    FixErrors --> LocalCode
```

Sources: [.husky/pre-commit:1-4]()

### Pre-commit Hook

The pre-commit hook runs automatically before each commit is made:

1. Executes `npm run fmt` to format code
2. Only allows the commit if formatting is successful

This ensures that all committed code follows the project's formatting standards before it even reaches the CI pipeline.

Sources: [.husky/pre-commit:1-4]()

## Relationship to Codebase

The CI/CD pipeline interacts with various components of the GPT Crawler codebase:

```mermaid
flowchart TD
    subgraph "CI/CD System"
        PRWorkflow["pr.yml workflow"]
        ReleaseWorkflow["release.yml workflow"]
        DockerBuild["Docker Build Process"]
        PreCommit["pre-commit Hook"]
    end
    
    subgraph "Project Components"
        SourceCode["Source Code (.ts files)"]
        BuildScripts["Build Scripts (package.json)"]
        TestSuite["Test Suite"]
        DockerConfig["Docker Configuration"]
    end
    
    PRWorkflow -->|"builds"| SourceCode
    PRWorkflow -->|"uses"| BuildScripts
    PRWorkflow -->|"runs"| TestSuite
    PRWorkflow -->|"uses"| DockerConfig
    
    ReleaseWorkflow -->|"builds"| SourceCode
    ReleaseWorkflow -->|"uses"| BuildScripts
    
    DockerBuild -->|"packages"| SourceCode
    DockerBuild -->|"uses"| BuildScripts
    DockerBuild -->|"configures"| DockerConfig
    
    PreCommit -->|"formats"| SourceCode
```

Sources: [.github/workflows/pr.yml:1-58](), [.github/workflows/release.yml:1-24](), [Dockerfile:1-54](), [.husky/pre-commit:1-4]()

## Summary

The GPT Crawler CI/CD pipeline provides a robust system for ensuring code quality, automating testing, and streamlining the release process. It consists of:

1. A pull request workflow that builds, tests, and validates code changes
2. A release workflow that automates versioning and package publishing
3. An optimized Docker build process
4. Local development hooks for code quality enforcement

These components work together to maintain high code quality standards and provide an efficient development workflow for the project.

Sources: [.github/workflows/pr.yml:1-58](), [.github/workflows/release.yml:1-24](), [Dockerfile:1-54](), [.husky/pre-commit:1-4]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.releaserc](.releaserc)
- [CHANGELOG.md](CHANGELOG.md)

</details>



This page explains how releases are managed and versioned in the gpt-crawler project. For information about the CI/CD pipeline, see [CI/CD Pipeline](#5.4).

## Overview

The gpt-crawler project follows an automated release process based on semantic versioning principles. Releases are triggered automatically when code is merged to the main branch, with no manual intervention required.

## Semantic Versioning

The project adheres to semantic versioning (SemVer), which means version numbers follow the pattern of MAJOR.MINOR.PATCH:

- **MAJOR**: Incompatible API changes
- **MINOR**: Backwards-compatible functionality additions
- **PATCH**: Backwards-compatible bug fixes

For example, in version 1.5.1:
- 1 is the MAJOR version
- 5 is the MINOR version
- 1 is the PATCH version

## Release Workflow

### Release Process Diagram

```mermaid
flowchart TD
    A["Developer Creates Feature Branch"] --> B["Write Code with Conventional Commits"]
    B --> C["Create Pull Request"]
    C --> D["Code Review"]
    D --> E{"Approved?"}
    E -->|"No"| B
    E -->|"Yes"| F["Merge to main branch"]
    F --> G["GitHub Actions Workflow Triggered"]
    G --> H["semantic-release Analyzes Commits"]
    H --> I["Determine Version Bump"]
    I --> J["Generate Release Notes"]
    J --> K["Update CHANGELOG.md"]
    K --> L["Create Git Tag"]
    L --> M["Publish to npm"]
    M --> N["Create GitHub Release"]
```

Sources: [.github/workflows/release.yml:1-24](), [.releaserc:1-13]()

## Commit Message Conventions

The project uses conventional commit messages to automate version bumps and changelog generation. The format is:

```
<type>[optional scope]: <description>
```

Where `type` determines the version bump:

| Commit Type | Example | Version Bump | Description |
|-------------|---------|--------------|-------------|
| `feat` | `feat: add exclude pattern for links` | MINOR | New feature addition |
| `fix` | `fix: correctly set cookies` | PATCH | Bug fix |
| `feat!` or with `BREAKING CHANGE` | `feat!: change API structure` | MAJOR | Breaking change |

Examples from the changelog:

- Feature (Minor version bump): "add exclude pattern for links in config" [CHANGELOG.md:28-28]()
- Bug Fix (Patch version bump): "correctly set cookies" [CHANGELOG.md:6-6]()

### Version Bump Decision Tree

```mermaid
flowchart LR
    A["Commit Message"] --> B{"Commit Type"}
    B -->|"fix: Bug Fix"| C["Patch Version Bump"]
    B -->|"feat: New Feature"| D["Minor Version Bump"]
    B -->|"feat!: or BREAKING CHANGE"| E["Major Version Bump"]
    C --> F["1.0.0 → 1.0.1"]
    D --> G["1.0.0 → 1.1.0"]
    E --> H["1.0.0 → 2.0.0"]
```

Sources: [CHANGELOG.md:1-29](), [.releaserc:6-6]()

## Automated Release Process

The release process is fully automated using GitHub Actions and semantic-release. When code is pushed to the main branch, it triggers a GitHub Actions workflow that handles the entire release process.

### Release Architecture

```mermaid
flowchart TD
    A["Push to main branch"] --> B["GitHub Actions Workflow"]
    B --> C["Checkout Code"]
    C --> D["Setup Node.js v18"]
    D --> E["Install Dependencies"]
    E --> F["Build Project"]
    F --> G["Run semantic-release"]
    G --> H["semantic-release/commit-analyzer"]
    H --> I["semantic-release/release-notes-generator"]
    I --> J["semantic-release/changelog"]
    J --> K["semantic-release/npm"]
    K --> L["semantic-release/git"]
    L --> M["semantic-release/github"]
```

The semantic-release tool uses several plugins, each handling a different part of the release process:

1. **commit-analyzer**: Analyzes commit messages to determine the next version number
2. **release-notes-generator**: Generates release notes based on commit messages
3. **changelog**: Updates the CHANGELOG.md file with new release information
4. **npm**: Updates the package.json and publishes the package to npm
5. **git**: Commits the updated files and creates a git tag
6. **github**: Creates a GitHub release with the generated release notes

Sources: [.github/workflows/release.yml:1-24](), [.releaserc:5-12]()

## Changelog Management

The project maintains a `CHANGELOG.md` file that is automatically updated with each release. The changelog entries follow a consistent format:

```
## [version] (date)

### Features
- feature 1 (commit hash)
- feature 2 (commit hash)

### Bug Fixes
- fix 1 (commit hash)
- fix 2 (commit hash)
```

Example from the actual changelog:

```
## [1.5.1](https://github.com/BuilderIO/gpt-crawler/compare/v1.5.0...v1.5.1) (2025-01-23)

### Bug Fixes

* correctly set cookies (567ab0b)
```

The changelog provides a complete history of all releases, with links to compare each version with the previous one, making it easy to see what has changed between versions.

Sources: [CHANGELOG.md:1-29](), [.releaserc:8-8]()

## Release Artifacts

When a new version is released, the following artifacts are created:

1. A new git tag with the version number
2. A GitHub release with release notes
3. An updated package published to npm
4. An updated CHANGELOG.md file

These artifacts provide different ways to access and track the released versions of the project.

Sources: [.releaserc:5-12](), [.github/workflows/release.yml:19-23]()

## Release Authentication

The release process requires authentication to GitHub and npm. This is handled through environment variables in the GitHub Actions workflow:

- `GITHUB_TOKEN`: Used for GitHub authentication
- `NPM_TOKEN`: Used for npm authentication

These tokens are stored as secrets in the GitHub repository settings and are automatically provided to the workflow during execution.

Sources: [.github/workflows/release.yml:22-23]()

---

# Page: API Reference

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

# Page: CLI Options

# CLI Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli.ts](src/cli.ts)

</details>



This document provides a comprehensive reference for all command-line interface options available in the gpt-crawler tool. The CLI is one of three ways to use gpt-crawler, alongside the Docker container approach (see [Docker Container](#3.2)) and the API server method (see [Server API](#6.2)).

## Purpose and Scope

The command-line interface allows users to run web crawls directly from a terminal, specifying parameters such as starting URLs, URL patterns to match, content selectors, and output configuration. This document covers all available CLI options, their usage patterns, and explains how the CLI integrates with the core crawler functionality.

Sources: [src/cli.ts:1-9]()

## Command Usage

The basic syntax for using the gpt-crawler CLI is:

```
npm start -- [options]
```

If you're running a command with options that contain special characters, you may need to use quotes:

```
npm start -- --url "https://example.com" --match "https://example.com/**"
```

Sources: [README.md:93-97]()

## Available Options

The CLI supports the following options:

| Option | Shorthand | Description | Default |
|--------|-----------|-------------|---------|
| `--url <string>` | `-u` | The first URL of the website to crawl | "" |
| `--match <string>` | `-m` | The URL pattern to match for crawling | "" |
| `--selector <string>` | `-s` | The CSS selector to extract content | "" |
| `--maxPagesToCrawl <number>` | `-m`* | Maximum number of pages to crawl | "50" |
| `--outputFileName <string>` | `-o` | Name of the output file | "output.json" |

*Note: There appears to be a conflict in the shorthand options, as both `--match` and `--maxPagesToCrawl` use `-m`. When using shorthand options, be aware of this potential issue.

Sources: [src/cli.ts:85-94]()

## Interactive Mode

If required options (url, match, or selector) are not provided when running the command, the CLI will enter interactive mode and prompt for the missing information:

1. "What is the first URL of the website you want to crawl?" (if URL is missing)
2. "What is the URL pattern you want to match?" (if match pattern is missing)
3. "What is the CSS selector you want to match?" (if selector is missing)

This feature allows users to run the crawler without remembering all required parameters, as they'll be prompted for any required information that was omitted.

Sources: [src/cli.ts:41-74](), [src/cli.ts:12-18]()

## Examples

Basic usage with all options specified:

```
npm start -- --url "https://example.com" --match "https://example.com/**" --selector "main" --maxPagesToCrawl 100 --outputFileName "custom-output.json"
```

Using shorthand options:

```
npm start -- -u "https://example.com" -m "https://example.com/**" -s "main" --maxPagesToCrawl 100 -o "custom-output.json"
```

Running with minimal options (interactive mode will prompt for the rest):

```
npm start -- --url "https://example.com"
```

Sources: [README.md:93-97](), [src/cli.ts:85-94]()

## CLI Execution Flow

The following diagram illustrates how the CLI processes commands and options:

```mermaid
flowchart TD
    Start["npm start command"] -->|"Execute"| CLIEntry["cli.ts entry point"]
    CLIEntry -->|"Initialize"| Commander["program (Commander)"]
    Commander -->|"Parse arguments"| HandlerFunc["handler() function"]
    HandlerFunc -->|"Check config"| OptionsCheck{"Required options\nprovided?"}
    OptionsCheck -->|"No"| Inquirer["inquirer.prompt()"]
    OptionsCheck -->|"Yes"| Config["config: Config object"]
    Inquirer -->|"User answers"| MergeConfig["Merge config with answers"]
    MergeConfig -->|"Complete config"| Config
    Config -->|"Execute"| CrawlFunc["crawl(config)"]
    CrawlFunc -->|"When complete"| WriteFunc["write(config)"]
    WriteFunc -->|"Generate"| OutputFile["output.json"]
```

This diagram shows the logical flow from command invocation through option parsing, interactive prompts (if needed), and the eventual execution of the core crawling and writing functions.

Sources: [src/cli.ts:20-81](), [src/cli.ts:82-97]()

## CLI and Core Integration

The following diagram shows how the CLI integrates with the core crawler components:

```mermaid
flowchart LR
    subgraph "Command Line Interface (src/cli.ts)"
        Program["program (Commander)"] -->|"Define options"| CLIOptions["program.option()\nURL, match, selector, etc."]
        CLIOptions -->|"Set action"| ActionHandler["program.action(handler)"]
        ActionHandler -->|"Execute"| Handler["handler(options)"]
        Handler -->|"Process & validate"| ConfigObject["Config object"]
    end
    
    subgraph "Core Functionality (src/core.js)"
        ConfigObject -->|"Pass to"| CrawlFunction["crawl(config)"]
        ConfigObject -->|"Pass to"| WriteFunction["write(config)"]
        CrawlFunction -->|"Populate"| DataSet["Crawled dataset"]
        DataSet -->|"Read by"| WriteFunction
        WriteFunction -->|"Generate"| OutputJSON["output.json"]
    end
    
    OutputJSON -->|"Upload to"| OpenAI["OpenAI Platform\n(Custom GPT/Assistant)"]
```

This diagram illustrates how the CLI serves as an interface layer that collects user configuration and passes it to the core crawler functionality, which then performs the actual web crawling and output generation.

Sources: [src/cli.ts:1-97](), [README.md:33-97]()

## Environment Requirements

The CLI requires:
- Node.js version 16 or higher
- npm (for package management and running the script)

Sources: [README.md:36-38]()

## Related Components

The CLI is one of three ways to interact with gpt-crawler:

1. CLI (this document) - For direct command-line execution
2. Docker container - For isolated execution in containerized environments
3. API server - For programmatic access via HTTP endpoints

Each method provides the same core functionality but with different interfaces for different use cases.

Sources: [README.md:14-16](), [README.md:99-115]()

---

# Page: Server API

# Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server.ts](src/server.ts)
- [swagger.js](swagger.js)

</details>



The Server API provides a RESTful interface to the GPT-crawler functionality, allowing users to trigger crawling operations programmatically without needing to interact with the CLI directly. For information about using the CLI, see [CLI Options](#6.1), and for the programmatic Core API, see [Core API](#6.3).

## Overview

The Server API is implemented as an Express.js application that exposes HTTP endpoints for controlling the crawler. It serves as a thin wrapper around the Core API, providing a way to integrate GPT-crawler into other systems or applications via standard HTTP requests.

```mermaid
graph TD
    subgraph "ServerComponents"
        ExpressApp["Express Application"]
        APIRoutes["API Routes"]
        SwaggerDocs["Swagger Documentation"]
        
        ExpressApp -->|"hosts"| APIRoutes
        ExpressApp -->|"hosts"| SwaggerDocs
    end
    
    subgraph "CoreComponents"
        GPTCore["GPTCrawlerCore"]
        ConfigSchema["Configuration Schema"]
        
        APIRoutes -->|"uses"| GPTCore
        APIRoutes -->|"validates with"| ConfigSchema
    end
    
    ClientApp["Client Application"] -->|"HTTP Requests"| APIRoutes
    Users["Users"] -->|"browses"| SwaggerDocs
```

Sources: [src/server.ts:1-21](), [swagger.js:1-14]()

## Server Configuration

The API server can be configured using environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `API_PORT` | The port on which the server will listen | 3000 |
| `API_HOST` | The hostname to bind to | "localhost" |

These can be set in a `.env` file (loaded via `configDotenv()`) or passed directly as environment variables when starting the server.

Sources: [src/server.ts:12-16]()

## API Endpoints

### POST /crawl

This is the primary endpoint of the Server API that accepts a crawling configuration and executes the crawling operation.

**Request Body**: A JSON object conforming to the `Config` type defined in the configuration schema.

**Response**: The content of the generated output file as a JSON string.

**Status Codes**:
- 200: Success - Returns the crawled data
- 500: Error - Returns an error message and details

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Server as "Express Server"
    participant Validator as "Config Validator"
    participant Core as "GPTCrawlerCore"
    participant FileSystem as "File System"
    
    Client->>Server: POST /crawl (JSON Config)
    Server->>Validator: configSchema.parse(config)
    
    alt Config is Valid
        Validator-->>Server: Validated Config
        Server->>Core: new GPTCrawlerCore(validatedConfig)
        Server->>Core: crawler.crawl()
        Core-->>Server: Crawling Complete
        Server->>Core: crawler.write()
        Core->>FileSystem: Write Output File
        Core-->>Server: Output File Path
        Server->>FileSystem: readFile(outputFileName)
        FileSystem-->>Server: Output File Content (JSON)
        Server-->>Client: 200 OK + JSON Response
    else Config is Invalid or Error Occurs
        Validator--xServer: Validation Error
        Server-->>Client: 500 Error + Error Details
    end
```

Sources: [src/server.ts:23-38]()

## Request and Response Format

### Example Request

```json
POST /crawl
Content-Type: application/json

{
  "url": "https://example.com",
  "selector": "body",
  "maxPagesToCrawl": 10,
  "outputFileName": "example-output.json"
}
```

### Example Response

```json
200 OK
Content-Type: application/json

{
  "title": "GPT Crawler Results",
  "url": "https://example.com",
  "content": [
    {
      "url": "https://example.com",
      "title": "Example Domain",
      "content": "This domain is established to be used for illustrative examples in documents..."
    }
  ]
}
```

### Error Response

```json
500 Internal Server Error
Content-Type: application/json

{
  "message": "Error occurred during crawling",
  "error": {
    "name": "Error",
    "message": "Failed to validate configuration: url is required"
  }
}
```

Sources: [src/server.ts:23-37]()

## API Documentation with Swagger

The API is documented using Swagger UI, which provides an interactive interface for exploring and testing the API endpoints. The Swagger UI is accessible at the `/api-docs` endpoint when the server is running.

Swagger documentation is automatically generated using the `swagger-autogen` package, which analyzes the routes defined in the server.

```mermaid
graph LR
    SwaggerGenerator["swagger-autogen()"] -->|"generates"| SwaggerJSON["swagger-output.json"]
    SwaggerJSON -->|"used by"| SwaggerUI["Swagger UI at /api-docs"]
    APIUser["API User"] -->|"interacts with"| SwaggerUI
    SwaggerUI -->|"makes requests to"| APIEndpoints["API Endpoints"]
```

Sources: [src/server.ts:20](), [swagger.js:1-14]()

## Server Initialization Process

The server initialization process follows these steps:

1. Load environment variables using `configDotenv()`
2. Create an Express application instance
3. Configure CORS to allow cross-origin requests
4. Set up JSON body parsing middleware
5. Set up Swagger UI at the `/api-docs` endpoint
6. Define the `/crawl` route handler
7. Start the server listening on the specified host and port

```mermaid
flowchart TD
    LoadEnv["Load Environment Variables"] --> CreateApp["Create Express App"]
    CreateApp --> ConfigCORS["Configure CORS"]
    ConfigCORS --> SetupJSON["Set up JSON Parsing"]
    SetupJSON --> SetupSwagger["Set up Swagger UI"]
    SetupSwagger --> DefineRoutes["Define API Routes"]
    DefineRoutes --> StartServer["Start Server"]
```

Sources: [src/server.ts:12-42]()

## Integration with Core API

The Server API integrates with the Core API by creating an instance of `GPTCrawlerCore` with the validated configuration and calling its methods to perform the crawling operation.

```mermaid
graph TD
    subgraph "ServerAPI"
        PostCrawl["POST /crawl Route"]
        ValidateConfig["Config Validation"]
    end
    
    subgraph "CoreAPI"
        GPTCrawlerCore["GPTCrawlerCore Class"]
        CrawlMethod["crawl() Method"]
        WriteMethod["write() Method"]
    end
    
    PostCrawl -->|"receives config"| ValidateConfig
    ValidateConfig -->|"validated config"| GPTCrawlerCore
    GPTCrawlerCore -->|"calls"| CrawlMethod
    CrawlMethod -->|"completes"| WriteMethod
    WriteMethod -->|"returns file path"| PostCrawl
    PostCrawl -->|"reads file content"| HTTPResponse["HTTP Response"]
```

Sources: [src/server.ts:23-32]()

## Error Handling

The Server API implements error handling using a try-catch block around the crawling process. When an error occurs, either during configuration validation or during the crawling operation, the API returns a 500 status code with a JSON response containing:

1. A message indicating that an error occurred during crawling
2. The error object containing more detailed information about the specific error

This approach ensures that clients receive meaningful error information that can help diagnose and fix issues with their configuration or the crawling process.

Sources: [src/server.ts:33-37]()

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.ts](src/config.ts)
- [src/core.ts](src/core.ts)

</details>



The Core API provides programmatic access to the fundamental functionality of gpt-crawler. This document covers the `GPTCrawlerCore` class and its associated functions, which serve as the foundation for both the CLI interface ([CLI Options](#6.1)) and the Server API ([Server API](#6.2)). The Core API enables developers to integrate gpt-crawler's web crawling capabilities directly into their applications or build custom tools on top of it.

## GPTCrawlerCore Class Overview

The `GPTCrawlerCore` class is the primary entry point for programmatic usage of gpt-crawler. It encapsulates the logic for crawling websites and processing the gathered data into JSON files suitable for OpenAI's custom GPTs.

```mermaid
classDiagram
    class "GPTCrawlerCore" {
        +Config config
        +constructor(config: Config)
        +crawl(): Promise~void~
        +write(): Promise~PathLike~
    }
    
    class "Config" {
        +string url
        +string|string[] match
        +string|string[] exclude
        +string selector
        +number maxPagesToCrawl
        +string outputFileName
        +object|object[] cookie
        +function onVisitPage
        +number waitForSelectorTimeout
        +string[] resourceExclusions
        +number maxFileSize
        +number maxTokens
    }
    
    "GPTCrawlerCore" --> "Config" : uses
```

Sources: [src/core.ts:243-264](), [src/config.ts:9-90]()

## Initialization and Usage

### Constructor

The `GPTCrawlerCore` constructor accepts a config object that conforms to the `Config` type defined by the configuration schema.

```typescript
constructor(config: Config) {
  this.config = config;
}
```

### Basic Usage Example

```typescript
import GPTCrawlerCore from './core.js';

const crawler = new GPTCrawlerCore({
  url: 'https://example.com',
  match: 'https://example.com/**',
  maxPagesToCrawl: 100,
  outputFileName: 'example-output.json'
});

// Start crawling
await crawler.crawl();

// Write results to file
const outputPath = await crawler.write();
console.log(`Output written to ${outputPath}`);
```

Sources: [src/core.ts:243-264]()

## Core Methods

### crawl()

The `crawl()` method initiates the web crawling process using the provided configuration. It validates the configuration against the schema and then creates a `PlaywrightCrawler` instance to perform the actual crawling.

```typescript
async crawl() {
  await crawl(this.config);
}
```

This method delegates to the standalone `crawl` function which handles:
- Configuration validation
- Crawler initialization
- Request handling
- Page processing
- Link extraction

Sources: [src/core.ts:250-252](), [src/core.ts:51-159]()

### write()

The `write()` method processes the crawled data and writes it to one or more JSON files, splitting the output based on file size or token count limits if configured.

```typescript
async write(): Promise<PathLike> {
  return new Promise((resolve, reject) => {
    write(this.config)
      .then((outputFilePath) => {
        resolve(outputFilePath);
      })
      .catch(reject);
  });
}
```

This method returns a Promise that resolves to the path of the generated output file.

Sources: [src/core.ts:254-263](), [src/core.ts:161-241]()

## Data Flow

The following diagram illustrates how data flows through the Core API during a complete crawling operation:

```mermaid
flowchart TD
    subgraph "GPTCrawlerCore"
        constructor["constructor(config)"]
        crawlMethod["crawl()"]
        writeMethod["write()"]
    end
    
    config["Config Object"] --> constructor
    constructor --> crawlMethod
    
    subgraph "crawl() Implementation"
        validateConfig["configSchema.parse()"]
        setupCrawler["Create PlaywrightCrawler"]
        runCrawler["crawler.run()"]
        handlePage["requestHandler()"]
        extractLinks["enqueueLinks()"]
        processPage["getPageHtml()"]
        saveData["pushData()"]
    end
    
    crawlMethod --> validateConfig
    validateConfig --> setupCrawler
    setupCrawler --> runCrawler
    runCrawler --> handlePage
    handlePage --> processPage
    processPage --> saveData
    handlePage --> extractLinks
    extractLinks --> handlePage
    
    subgraph "write() Implementation"
        readFiles["Read JSON files"]
        processData["Process data"]
        splitContent["Split if needed"]
        writeOutput["Write output files"]
    end
    
    crawlMethod --> writeMethod
    writeMethod --> readFiles
    readFiles --> processData
    processData --> splitContent
    splitContent --> writeOutput
    
    writeOutput --> outputFiles["Output JSON Files"]
```

Sources: [src/core.ts:51-159](), [src/core.ts:161-241](), [src/core.ts:243-264]()

## Standalone Functions

The Core API includes several standalone functions that can be used independently or are used internally by the `GPTCrawlerCore` class.

### getPageHtml(page, selector)

Extracts text content from a page using either CSS or XPath selectors.

```typescript
export function getPageHtml(page: Page, selector = "body") {
  // Implementation that evaluates either CSS or XPath selectors
}
```

Sources: [src/core.ts:13-32]()

### waitForXPath(page, xpath, timeout)

Waits for an element matching the specified XPath to appear on the page.

```typescript
export async function waitForXPath(page: Page, xpath: string, timeout: number) {
  // Implementation that waits for XPath element
}
```

Sources: [src/core.ts:34-49]()

### crawl(config)

Performs the actual web crawling operation based on the provided configuration.

```typescript
export async function crawl(config: Config) {
  // Implementation that sets up and runs the crawler
}
```

Sources: [src/core.ts:51-159]()

### write(config)

Processes crawled data and writes it to JSON files.

```typescript
export async function write(config: Config) {
  // Implementation that processes and writes data
}
```

Sources: [src/core.ts:161-241]()

## Configuration Schema

The Core API uses a Zod schema to validate configuration objects. The schema defines all available options and their types.

### Key Configuration Options

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `url` | string | Yes | URL to start the crawl; can be a website URL or sitemap URL |
| `match` | string or string[] | Yes | Pattern(s) to match against for links to crawl |
| `exclude` | string or string[] | No | Pattern(s) to exclude from crawling |
| `selector` | string | No | CSS or XPath selector to extract content from |
| `maxPagesToCrawl` | number | Yes | Maximum number of pages to crawl |
| `outputFileName` | string | Yes | Name of the output JSON file |
| `cookie` | object or object[] | No | Cookie(s) to set during crawling |
| `onVisitPage` | function | No | Custom function to run for each page |
| `waitForSelectorTimeout` | number | No | Timeout for waiting for a selector to appear |
| `resourceExclusions` | string[] | No | Resource types to exclude from crawling |
| `maxFileSize` | number | No | Maximum output file size in MB |
| `maxTokens` | number | No | Maximum number of tokens in output |

Sources: [src/config.ts:9-88]()

## Implementation Details

### Crawler Initialization

The following diagram shows how the Core API initializes and configures the PlaywrightCrawler:

```mermaid
sequenceDiagram
    participant "GPTCrawlerCore" as core
    participant "crawl()" as crawlFunc
    participant "configSchema" as schema
    participant "PlaywrightCrawler" as crawler
    participant "Website" as web
    
    core->>crawlFunc: crawl()
    crawlFunc->>schema: parse(config)
    Note over schema: Validates configuration
    
    crawlFunc->>crawler: new PlaywrightCrawler()
    Note over crawler: Configure requestHandler, preNavigationHooks
    
    alt Is sitemap URL
        crawlFunc->>web: downloadListOfUrls()
        web-->>crawlFunc: listOfUrls
        crawlFunc->>crawler: addRequests(listOfUrls)
    else Is regular URL
        crawlFunc->>crawler: run([config.url])
    end
    
    crawler->>web: Visit pages matching criteria
    web-->>crawler: HTML content
    crawler->>crawlFunc: Store crawled data
```

Sources: [src/core.ts:51-159]()

### Data Processing and File Generation

The Core API processes the crawled data and generates output files with considerations for file size and token limits:

```mermaid
flowchart TD
    start["write(config)"] --> findFiles["Find JSON files in storage"]
    findFiles --> processFiles["Process each JSON file"]
    
    processFiles --> addContent["Add content to current batch"]
    
    addContent --> checkTokens{"Token limit\nexceeded?"}
    checkTokens -->|Yes| writeBatch["Write current batch to file"]
    checkTokens -->|No| checkSize{"File size\nlimit exceeded?"}
    
    checkSize -->|Yes| writeBatch
    checkSize -->|No| nextFile["Process next file"]
    
    writeBatch --> resetBatch["Reset batch and counters"]
    resetBatch --> nextFile
    
    nextFile --> checkMoreFiles{"More files\nto process?"}
    checkMoreFiles -->|Yes| processFiles
    checkMoreFiles -->|No| checkRemainingBatch{"Remaining\nbatch exists?"}
    
    checkRemainingBatch -->|Yes| finalWrite["Write final batch"]
    checkRemainingBatch -->|No| finish["Return output file path"]
    
    finalWrite --> finish
```

Sources: [src/core.ts:161-241]()

## Integration with Other System Components

The Core API serves as the foundation for both the CLI interface and the API Server. The following diagram illustrates how the Core API integrates with other components of the gpt-crawler system:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        cli["CLI Interface"]
        server["API Server"]
        programmatic["Custom Applications"]
    end
    
    subgraph "Core API"
        core["GPTCrawlerCore"]
        crawlFunc["crawl()"]
        writeFunc["write()"]
    end
    
    subgraph "Dependencies"
        playwright["Playwright"]
        crawlee["Crawlee"]
        storage["Storage (JSON files)"]
    end
    
    cli -->|"instantiates"| core
    server -->|"instantiates"| core
    programmatic -->|"imports and uses"| core
    
    core -->|"calls"| crawlFunc
    core -->|"calls"| writeFunc
    
    crawlFunc -->|"uses"| playwright
    crawlFunc -->|"uses"| crawlee
    crawlFunc -->|"writes to"| storage
    writeFunc -->|"reads from"| storage
    writeFunc -->|"generates"| output["output.json"]
    
    output -->|"uploaded to"| openai["OpenAI Custom GPT"]
```

Sources: [src/core.ts:243-264]()

## Error Handling

The Core API handles errors primarily through Promise rejection. When using the Core API programmatically, it's important to wrap calls in try/catch blocks or use Promise chaining with `.catch()` to handle potential errors.

The configuration validation using Zod will throw descriptive errors if the provided configuration doesn't match the expected schema.

Sources: [src/core.ts:254-263](), [src/config.ts:9-88]()

## Performance Considerations

- The `maxPagesToCrawl` option is crucial for controlling the scope of crawling operations.
- Large sites may generate large output files, which can be managed using the `maxFileSize` and `maxTokens` options.
- Resource exclusions (`resourceExclusions`) can significantly improve crawling performance by preventing the loading of unnecessary assets.

Sources: [src/config.ts:9-88](), [src/core.ts:51-159]()
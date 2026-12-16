<!-- source: DeepWiki mcp.deepwiki.com · repo BuilderIO/gpt-crawler · page 3 Deployment Options · fetched 2026-11-19 -->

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


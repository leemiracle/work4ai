<!-- source: DeepWiki mcp.deepwiki.com · repo michaelgrosner/tribeca · page 9 Building and Deployment · fetched 2026-11-12 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Gruntfile.js](Gruntfile.js)
- [README.md](README.md)
- [docs/web_ui_preview.png](docs/web_ui_preview.png)
- [npm-shrinkwrap.json](npm-shrinkwrap.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides detailed instructions for building and deploying the Tribeca cryptocurrency trading platform. It covers the build process, deployment options, and configuration requirements to get the system up and running. For information about the system architecture, refer to [System Architecture](#2).

## System Requirements

Tribeca has the following prerequisites for successful building and deployment:

- Node.js v7.8 or greater
- MongoDB v3 or greater
- TypeScript 2.2 or later
- Grunt build tool
- Forever (optional, for production deployment)

Sources: [README.md:9-9](), [README.md:33-33]()

## Build Process Overview

The build process for Tribeca involves compiling TypeScript code to JavaScript, copying static assets, and bundling client-side code. This process is automated using Grunt tasks.

```mermaid
flowchart TD
    subgraph "Build Process"
        TS["TypeScript Files"] --> TSC["TypeScript Compiler"]
        TSC --> JS["JavaScript Files"]
        Static["Static Assets"] --> Copy["Copy Task"]
        Copy --> Public["Public Assets"]
        JS --> Browserify["Browserify"]
        Browserify --> Bundle["Bundle.min.js"]
    end
```

Sources: [Gruntfile.js:1-82](), [package.json:43-49]()

### Grunt Tasks

Tribeca uses Grunt to automate its build process. The main tasks are:

1. **ts** - Compiles TypeScript files to JavaScript
   - **ts:service** - Compiles service-related files
   - **ts:admin** - Compiles admin interface files
2. **copy** - Copies static assets to the output directory
3. **browserify** - Bundles JavaScript files for the admin interface
4. **watch** - Monitors file changes and triggers appropriate tasks

The complete build can be run with:

```bash
grunt compile
```

Sources: [Gruntfile.js:74-81](), [Gruntfile.js:11-71]()

### TypeScript Compilation

TypeScript compilation is configured to output ES6 compatible JavaScript code. The source files are organized as:

- **Common files**: Shared code between service and admin components
- **Service files**: Backend trading service code
- **Admin files**: Frontend admin interface code

```mermaid
graph TD
    subgraph "Source Structure"
        SRC["src/"]
        COMMON["common/"] 
        SERVICE["service/"]
        ADMIN["admin/"]
        STATIC["static/"]
        
        SRC --> COMMON
        SRC --> SERVICE
        SRC --> ADMIN
        SRC --> STATIC
    end
    
    subgraph "Output Structure"
        OUT["tribeca/"]
        SERVICEOUT["service/"]
        ADMINJS["service/admin/js/"]
        ADMINASSETS["service/admin/"]
        
        OUT --> SERVICEOUT
        SERVICEOUT --> ADMINJS
        SERVICEOUT --> ADMINASSETS
    end
    
    COMMON --"ts:service"--> OUT
    SERVICE --"ts:service"--> OUT
    ADMIN --"ts:admin"--> ADMINJS
    STATIC --"copy"--> ADMINASSETS
    ADMINJS --"browserify"--> ADMINASSETS
```

Sources: [Gruntfile.js:3-7](), [Gruntfile.js:29-54](), [tsconfig.json:1-11]()

## Deployment Options

Tribeca provides three deployment options:

1. Docker Compose (recommended)
2. Docker
3. Manual installation

Each option is suitable for different environments and requirements.

### Docker Compose Deployment

This is the recommended method for deploying Tribeca, as it simplifies environment setup and configuration.

```mermaid
flowchart TD
    subgraph "Docker Compose Deployment"
        ENV["Edit env file"] --> COMPOSE["Run docker-compose up -d --build"]
        COMPOSE --> RUNNING["Containers Running"]
        RUNNING --> WEB["Access Web UI on port 3000"]
    end
```

**Steps:**

1. Install Docker Compose
2. Configure the `env` file with your exchange details, account information, and MongoDB credentials
3. Run `docker-compose up -d --build`
4. Verify containers are running with `docker-compose ps`

Sources: [README.md:11-17]()

### Docker Deployment

An alternative containerized deployment approach using Docker directly.

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        DOCKER_MONGO["Run MongoDB container"] --> ENV["Edit env file"]
        ENV --> BUILD["Build Tribeca image"]
        BUILD --> RUN["Run Tribeca container"]
        RUN --> ACCESS["Access Web UI on port 3000"]
    end
```

**Steps:**

1. Install Docker (at least version 1.7.1)
2. Start a MongoDB container: `docker run -p 27017:27017 --name tribeca-mongo -d mongo`
3. Configure the `env` file with your settings
4. Build the Tribeca image: `docker build -t tribeca .`
5. Run the container: `docker run -p 3000:3000 --link tribeca-mongo:mongo --env-file ./env --name tribeca -d tribeca`

Sources: [README.md:19-29](), [Dockerfile:1-15]()

### Manual Installation

For users who prefer to run the application directly on their system without containerization.

```mermaid
flowchart TD
    subgraph "Manual Installation"
        PREREQ["Install Node.js, MongoDB, TypeScript, Grunt"] --> CLONE["Clone repository"]
        CLONE --> NPM["Run npm install"]
        NPM --> GRUNT["Run grunt compile"]
        GRUNT --> CD["Change to tribeca/service directory"]
        CD --> CONFIG["Create tribeca.json configuration"]
        CONFIG --> ENV["Set TRIBECA_CONFIG_FILE environment variable"]
        ENV --> RUN["Run forever start main.js"]
    end
```

**Steps:**

1. Install Node.js v7.8+, MongoDB v3+, TypeScript 2.2, Grunt, and optionally Forever
   ```bash
   npm install -g grunt-cli typescript forever
   ```
2. Clone the repository
3. Install dependencies: `npm install`
4. Compile the code: `grunt compile`
5. Navigate to the output directory: `cd tribeca/service`
6. Create a `tribeca.json` configuration file based on the provided samples
7. Set the `TRIBECA_CONFIG_FILE` environment variable to the full path of your `tribeca.json` file
8. Start the application: `forever start main.js`

Sources: [README.md:31-47]()

## Configuration

Proper configuration is essential for Tribeca to connect to exchanges and operate correctly.

### Configuration Methods

There are two primary ways to configure Tribeca:

1. **Environment Variables** (for Docker and Docker Compose deployments)
   - Configure through the `env` file

2. **Configuration File** (for manual deployment)
   - Create a `tribeca.json` file based on sample files
   - Set the `TRIBECA_CONFIG_FILE` environment variable

### Essential Configuration Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| EXCHANGE | Which exchange to use (coinbase, hitbtc, okcoin, bitfinex, null) | Yes |
| TRIBECA_MODE | Operating mode (prod, dev) | Yes |
| MongoDbUrl | Connection URL for MongoDB | Yes |
| ShowAllOrders | Show all orders in UI (impacts performance) | No |
| TradedPair | Currency pair for trading | Yes |
| WebClientUsername | Username for web interface access | No |
| WebClientPassword | Password for web interface access | No |

Additionally, you need to configure exchange-specific settings including API keys and account details.

```mermaid
graph TD
    subgraph "Configuration Flow"
        CONFIG["Configuration"] --> ENV["Environment Variables"]
        CONFIG --> FILE["tribeca.json File"]
        ENV --> APP["Tribeca Application"]
        FILE --> APP
        APP --> EXCHANGE["Exchange Gateway"]
        APP --> MONGODB["MongoDB"]
        APP --> WEBUI["Web UI (Port 3000)"]
    end
```

Sources: [README.md:49-108]()

## Running the Application

After deployment, the application will be accessible through its web interface.

1. Access the web UI by connecting to port 3000 of the machine running Tribeca
2. If prompted, enter the configured WebClientUsername and WebClientPassword
3. Configure trading parameters through the UI
4. Click the currency pair button (e.g., "BTC/USD") to turn it green and start making markets

```mermaid
flowchart TD
    subgraph "Application Runtime"
        START["Start Tribeca"] --> WEBUI["Access Web UI (Port 3000)"]
        WEBUI --> AUTH["Authenticate (if configured)"]
        AUTH --> CONFIG["Configure Trading Parameters"]
        CONFIG --> TOGGLE["Enable Trading (Click Currency Pair Button)"]
        TOGGLE --> RUNNING["Trading Active"]
    end
```

Sources: [README.md:110-120](), [Dockerfile:11-11]()

## REST API Access

In addition to the web interface, Tribeca exposes a REST API that provides access to the same data available in the UI.

**Example Endpoint:**
- Market Data: `http://localhost:3000/data/md`

This API can be used for integrating with other applications or creating custom monitoring solutions.

Sources: [README.md:122-124]()

## Troubleshooting

Common issues and their solutions:

1. **Connection to MongoDB fails**
   - For Docker on Mac/Windows: Replace "tribeca-mongo" with the output of `boot2docker ip`
   - Verify MongoDB is running and accessible

2. **TypeScript compilation errors**
   - Ensure you're using a compatible version of TypeScript (2.2+)
   - Run `npm install` to ensure all dependencies are installed

3. **Exchange connectivity issues**
   - Verify API keys and credentials are correct
   - Check network connectivity to the exchange
   - Confirm the exchange's API is operational

Sources: [README.md:69-69]()
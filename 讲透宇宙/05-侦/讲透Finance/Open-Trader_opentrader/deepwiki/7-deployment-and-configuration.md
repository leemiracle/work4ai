<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Trader/opentrader · page 7 Deployment and Configuration · fetched 2026-11-12 -->

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/images/logo-dark-rounded.png](.github/images/logo-dark-rounded.png)
- [.github/workflows/dev.yml](.github/workflows/dev.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [bin/docker-entry.sh](bin/docker-entry.sh)
- [docker-compose.yml](docker-compose.yml)
- [packages/prisma/seed.mjs](packages/prisma/seed.mjs)
- [pro.Dockerfile](pro.Dockerfile)
- [scripts/release.mjs](scripts/release.mjs)
- [scripts/utils/generate-package-json.mjs](scripts/utils/generate-package-json.mjs)

</details>



This document describes the deployment options and configuration methods for OpenTrader, explaining how to set up and run the platform in different environments. This includes instructions for deploying via NPM, Docker, or Docker Compose, along with configuration options and build pipeline details.

For information about the development environment setup, see [Development Guide](#8).

## Prerequisites

Before deploying OpenTrader, ensure you have the following prerequisites:

- Node.js v22 or higher (`node -v` to check version)
- NPM or Docker, depending on your deployment method
- Sufficient disk space for database storage
- API keys for the cryptocurrency exchanges you plan to use

Sources: [README.md:64-65]()

## Deployment Methods

OpenTrader offers several deployment methods to suit different environments and needs.

### NPM Global Installation

The simplest way to install OpenTrader is via NPM as a global package:

```bash
# Install OpenTrader globally
npm install -g opentrader

# Set an admin password
opentrader set-password <password>

# Start the OpenTrader app
opentrader up
```

By default, the application will start the RPC server on port 8000. You can then access the UI at http://localhost:8000.

To run as a daemon process:

```bash
opentrader up -d
```

To stop the daemon:

```bash
opentrader down
```

Sources: [README.md:69-91]()

### Docker Deployment

OpenTrader can be deployed using Docker containers, which provides better isolation and easier dependency management.

#### Docker Deployment Architecture

```mermaid
flowchart TB
    subgraph "OpenTrader Docker Container"
        node["Node.js Runtime"]
        app["OpenTrader App"]
        prisma["Prisma Client"]
    end
    
    subgraph "Volumes"
        data["/app/data Volume"]
    end
    
    subgraph "Configuration"
        env["Environment Variables"]
    end
    
    user["User Browser"] <--> app
    app <--> prisma
    prisma <--> data
    env --> app
    
    classDef container fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef volume fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef config fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef user fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class user user;
    class container container;
    class volume volume;
    class config config;
```

To build and run the Docker image:

```bash
# Build the Docker image
docker build -t opentrader .

# Run the container
docker run -p 8000:8000 -v ./opentrader_data:/app/data -e ADMIN_PASSWORD=yourpassword opentrader
```

The Docker build process uses a multi-stage build to minimize the final image size and includes only the necessary files for production.

Sources: [Dockerfile:1-62](), [docker-compose.yml:1-69](), [bin/docker-entry.sh:1-17]()

### Docker Compose Deployment

For more complex deployments with multiple services, OpenTrader provides a Docker Compose configuration:

```mermaid
flowchart TB
    subgraph "OpenTrader Deployment"
        monolith["Monolith Service"]
        processor["Processor Service"]
        frontend["Frontend Service"]
        database["Database Service"]
    end
    
    user["User"] <--> frontend
    frontend <--> processor
    processor <--> monolith
    monolith <--> database
    
    subgraph "Volumes"
        postgres["Postgres Volume"]
        data["OpenTrader Data Volume"]
    end
    
    database <--> postgres
    monolith <--> data
```

To deploy using Docker Compose:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

The Docker Compose configuration defines several service options:

| Service | Description | Ports | Volumes |
|---------|-------------|-------|---------|
| dev | Development service | 5000 | ./opentrader_data:/app/data |
| monolith | Production monolith service | 5000 | ./opentrader_data:/app/data |
| processor | Trade processor service | 4000 | - |
| frontend | Frontend UI service | 3000 | - |
| database | PostgreSQL database | 5432 | postgres-db volume |

Sources: [docker-compose.yml:1-69](), [pro.Dockerfile:1-69]()

## Configuration

OpenTrader offers multiple configuration options through environment variables, configuration files, and CLI commands.

### Environment Variables

The main configuration is done through environment variables, which can be set in a `.env` file or passed directly when running the application:

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| DATABASE_URL | Database connection string | file:../../../dev.db | file:/app/data/dev.db |
| ADMIN_PASSWORD | Password for admin access | - | opentrader |
| CCXT_VERBOSE | Enable verbose logging for CCXT | - | true |
| HOST | Server host address | localhost | 0.0.0.0 |
| PORT | Server port | 4000 | 5000 |
| CUSTOM_STRATEGIES_PATH | Path to custom strategies | - | /path/to/strategies |

Example `.env` file:

```
DATABASE_URL="file:/app/data/dev.db"
ADMIN_PASSWORD=opentrader
HOST=0.0.0.0
PORT=5000
```

Sources: [.env.example:1-15](), [docker-compose.yml:10-30]()

### Exchange Configuration

To connect to cryptocurrency exchanges, you need to configure the exchange credentials. Copy the sample configuration file and add your API keys:

```bash
# Copy the sample file
cp exchanges.sample.json5 exchanges.json5
```

Then edit the `exchanges.json5` file to include your exchange API keys. Supported exchanges include OKX, BYBIT, BINANCE, KRAKEN, COINBASE, GATEIO, and BITGET.

Sources: [README.md:103-107]()

### Bot Configuration

Trading bots are configured using a `config.json5` file that specifies the strategy, parameters, trading pair, and exchange:

```json5
{
  // Strategy-specific parameters
  settings: {
    // Configuration parameters vary by strategy
  },
  pair: "BTC/USDT",
  exchange: "DEFAULT",
}
```

Each strategy has its own specific configuration parameters. For example, the grid strategy requires:

```json5
{
  settings: {
    highPrice: 70000,    // upper price of the grid
    lowPrice: 60000,     // lower price of the grid
    gridLevels: 20,      // number of grid levels
    quantityPerGrid: 0.0001, // quantity per grid level
  },
  pair: "BTC/USDT",
  exchange: "DEFAULT",
}
```

Sources: [README.md:109-125]()

## Build Pipeline

OpenTrader uses a structured build pipeline for creating releases and deployable packages.

```mermaid
flowchart TD
    subgraph "Build Process"
        release["release.mjs Script"]
        generatePackageJson["generatePackageJson Function"]
        copy["Copy Files"]
        shrinkwrap["Generate npm-shrinkwrap.json"]
    end
    
    subgraph "Input Files"
        appDist["app/dist/"]
        binDir["app/bin/"]
        scriptsDir["app/scripts/"]
        prismaSchema["packages/prisma/src/schema.prisma"]
        prismaMigrations["packages/prisma/src/migrations/"]
        prismaSeed["packages/prisma/seed.mjs"]
        frontendDist["pro/frontend/dist/"]
        readme["README.md"]
    end
    
    subgraph "Output Files"
        releaseDist["release/dist/"]
        releaseBin["release/bin/"]
        releaseScripts["release/scripts/"]
        releaseSchema["release/schema.prisma"]
        releaseMigrations["release/migrations/"]
        releaseSeed["release/seed.mjs"]
        releaseFrontend["release/frontend/"]
        releaseReadme["release/README.md"]
        releasePackageJson["release/package.json"]
        releaseShrinkwrap["release/npm-shrinkwrap.json"]
    end
    
    release --> generatePackageJson
    release --> copy
    release --> shrinkwrap
    
    appDist --> copy
    binDir --> copy
    scriptsDir --> copy
    prismaSchema --> copy
    prismaMigrations --> copy
    prismaSeed --> copy
    frontendDist --> copy
    readme --> copy
    
    copy --> releaseDist
    copy --> releaseBin
    copy --> releaseScripts
    copy --> releaseSchema
    copy --> releaseMigrations
    copy --> releaseSeed
    copy --> releaseFrontend
    copy --> releaseReadme
    
    generatePackageJson --> releasePackageJson
    shrinkwrap --> releaseShrinkwrap
```

The build process consists of several key steps:

1. Cleaning the release directory
2. Copying distribution files from various packages
3. Copying binaries and scripts
4. Copying Prisma schema and migrations
5. Copying frontend assets
6. Generating a consolidated package.json with all dependencies
7. Creating an npm-shrinkwrap.json file for dependency locking

The build process is executed using the `release.mjs` script:

```bash
node scripts/release.mjs
```

After the build is complete, the release can be published to NPM:

```bash
cd release && npm publish
```

Sources: [scripts/release.mjs:1-56](), [scripts/utils/generate-package-json.mjs:1-96]()

## Docker Build Process

The Docker build process uses a multi-stage approach to minimize image size and optimize the build:

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        base["base Stage:
        Node.js Alpine + moon"]
        skeleton["skeleton Stage:
        Copy repo & scaffold"]
        build["build Stage:
        Install deps & build"]
        runner["runner Stage:
        Final slim image"]
    end
    
    subgraph "Executor"
        dockerEntry["docker-entry.sh:
        Run migrations & start app"]
        appStart["Start OpenTrader"]
    end
    
    base --> skeleton
    skeleton --> build
    build --> runner
    runner --> dockerEntry
    dockerEntry --> appStart
```

The build process consists of four stages:

1. **base**: Sets up Node.js and Moon toolchain
2. **skeleton**: Copies repository and scaffolds workspace
3. **build**: Installs dependencies and builds the application
4. **runner**: Creates the final slim image with only necessary files

When the container starts, the `docker-entry.sh` script runs database migrations before starting the application.

Sources: [Dockerfile:1-62](), [bin/docker-entry.sh:1-17](), [.dockerignore:1-7]()

## CI/CD Pipeline

OpenTrader includes GitHub Actions workflows for building and publishing Docker images:

```mermaid
flowchart TB
    subgraph "GitHub Actions"
        push["Push to dev branch"]
        checkout["Checkout code"]
        login["Login to DockerHub"]
        build["Build Docker image"]
        push_image["Push to DockerHub"]
    end
    
    push --> checkout
    checkout --> login
    login --> build
    build --> push_image
```

The CI/CD pipeline automatically builds the Docker image when changes are pushed to the dev branch and publishes it to DockerHub as `opentrader/opentrader:latest`.

Sources: [.github/workflows/dev.yml:1-32]()

## Production Deployment Considerations

When deploying OpenTrader in a production environment, consider the following:

1. **Database persistence**: Ensure database files are stored on persistent volumes
2. **Security**: 
   - Set a strong ADMIN_PASSWORD
   - Secure your exchange API keys
   - Run behind a reverse proxy with HTTPS
3. **Monitoring**: Set up monitoring for the application and system resources
4. **Backup**: Regularly backup your database and configuration files
5. **Updating**: Have a process for safely updating to new versions

For Docker deployments, use named volumes to ensure data persistence:

```bash
docker run -p 8000:8000 -v opentrader_data:/app/data opentrader
```

For Docker Compose deployments, the volumes are defined in the docker-compose.yml file:

```yaml
volumes:
  postgres-db:
  opentrader_data:
```

Sources: [docker-compose.yml:67-69](), [Dockerfile:46-53]()

## Troubleshooting

If you encounter issues during deployment or configuration:

1. **Database connection errors**:
   - Check DATABASE_URL environment variable
   - Ensure the database directory is writable

2. **Server binding issues**:
   - Verify the PORT is available
   - Check if HOST is correctly set for network binding

3. **Docker container fails to start**:
   - Check logs with `docker logs <container_id>`
   - Ensure volumes are correctly mounted

4. **Authentication problems**:
   - Verify ADMIN_PASSWORD is correctly set
   - Reset password using `opentrader set-password <password>`

Sources: [README.md:74-78](), [.env.example:1-15]()

---


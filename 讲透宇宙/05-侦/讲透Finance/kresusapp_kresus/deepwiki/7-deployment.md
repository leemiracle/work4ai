<!-- source: DeepWiki mcp.deepwiki.com · repo kresusapp/kresus · page 7 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [support/docker/Dockerfile-nightly](support/docker/Dockerfile-nightly)
- [support/docker/Dockerfile-stable](support/docker/Dockerfile-stable)
- [support/docker/entrypoint.sh](support/docker/entrypoint.sh)

</details>



This document covers the deployment strategies, containerization approaches, and production setup options for Kresus. It focuses on the Docker-based deployment system and configuration management for production environments.

For detailed Docker implementation specifics, see [Docker Deployment](#7.1).

## Deployment Overview

Kresus supports multiple deployment strategies, with Docker containerization being the primary production deployment method. The system provides two distinct Docker image variants and automated build processes for different deployment scenarios.

```mermaid
graph TB
    subgraph "Deployment Strategies"
        DOCKER_STABLE["docker-stable<br/>Yarn Global Install"]
        DOCKER_NIGHTLY["docker-nightly<br/>Source Build"]
        MANUAL["manual<br/>Direct Installation"]
    end
    
    subgraph "Build Sources"
        NPM_REGISTRY["NPM Registry<br/>kresus package"]
        GITHUB_MAIN["GitHub main branch<br/>Latest Source"]
        LOCAL_SOURCE["Local Source<br/>Development Build"]
    end
    
    subgraph "Runtime Components"
        NODEJS["Node.js 18<br/>Application Runtime"]
        PYTHON3["Python 3<br/>Woob Framework"]
        SQLITE_DB["SQLite Database<br/>Data Storage"]
        CONFIG_INI["config.ini<br/>Configuration"]
    end
    
    DOCKER_STABLE --> NPM_REGISTRY
    DOCKER_NIGHTLY --> GITHUB_MAIN
    MANUAL --> LOCAL_SOURCE
    
    DOCKER_STABLE --> NODEJS
    DOCKER_NIGHTLY --> NODEJS
    MANUAL --> NODEJS
    
    NODEJS --> PYTHON3
    NODEJS --> SQLITE_DB
    NODEJS --> CONFIG_INI
    
    style DOCKER_STABLE fill:#e8f5e8
    style DOCKER_NIGHTLY fill:#fff8e1
    style MANUAL fill:#f3e5f5
```

**Sources:** [support/docker/Dockerfile-stable:1-59](), [support/docker/Dockerfile-nightly:1-70]()

## Docker Container Architecture

The Docker deployment system uses a multi-stage approach with distinct images for stable releases and nightly builds. Both images share a common base configuration but differ in their application installation methodology.

```mermaid
graph TB
    subgraph "Container Initialization"
        ENTRYPOINT["entrypoint.sh<br/>Container Setup"]
        USER_SETUP["User ID Mapping<br/>LOCAL_USER_ID"]
        GIT_CONFIG["Git Configuration<br/>woob requirements"]
        WOOB_INSTALL["Woob Installation<br/>pip install -U woob"]
    end
    
    subgraph "Application Layer"
        STABLE_APP["Stable: yarn global add kresus<br/>NPM Package Install"]
        NIGHTLY_APP["Nightly: GitHub Source<br/>yarn build:prod"]
        CONFIG_MOUNT["config.ini<br/>/opt/config.ini"]
        DATA_VOLUME["Data Volume<br/>/home/user/data"]
    end
    
    subgraph "Runtime Environment"
        KRESUS_BIN["bin/kresus.js<br/>Application Entry"]
        NODE_ENV["NODE_ENV=production"]
        KRESUS_DIR["KRESUS_DIR=/home/user/data"]
        HOST_BINDING["HOST=0.0.0.0"]
    end
    
    ENTRYPOINT --> USER_SETUP
    USER_SETUP --> GIT_CONFIG
    GIT_CONFIG --> WOOB_INSTALL
    
    WOOB_INSTALL --> STABLE_APP
    WOOB_INSTALL --> NIGHTLY_APP
    
    STABLE_APP --> CONFIG_MOUNT
    NIGHTLY_APP --> CONFIG_MOUNT
    CONFIG_MOUNT --> DATA_VOLUME
    
    DATA_VOLUME --> KRESUS_BIN
    KRESUS_BIN --> NODE_ENV
    NODE_ENV --> KRESUS_DIR
    KRESUS_DIR --> HOST_BINDING
```

**Sources:** [support/docker/entrypoint.sh:1-38](), [support/docker/Dockerfile-stable:15-58](), [support/docker/Dockerfile-nightly:15-69]()

## Configuration Management

The deployment system uses environment variables and configuration files to manage runtime settings. The `config.example.ini` file serves as the base configuration template for Docker deployments.

| Configuration Method | Location | Purpose |
|---------------------|----------|----------|
| Environment Variables | Container ENV | Runtime behavior control |
| config.ini | `/opt/config.ini` | Application configuration |
| Data Volume | `/home/user/data` | Persistent data storage |
| User Mapping | `LOCAL_USER_ID` | File permission management |

### Key Environment Variables

The Docker containers define several critical environment variables for production operation:

```mermaid
graph LR
    subgraph "Environment Configuration"
        LC_ALL["LC_ALL=C.UTF-8<br/>Locale Setting"]
        LANG["LANG=C.UTF-8<br/>Language Setting"]
        HOST_VAR["HOST=0.0.0.0<br/>Network Binding"]
        KRESUS_DIR_VAR["KRESUS_DIR=/home/user/data<br/>Data Directory"]
        NODE_ENV_VAR["NODE_ENV=production<br/>Runtime Mode"]
        PYTHON_EXEC["KRESUS_PYTHON_EXEC=python3<br/>Python Runtime"]
        IS_NIGHTLY_VAR["IS_NIGHTLY=1<br/>Nightly Build Flag"]
    end
    
    subgraph "Runtime Impact"
        LOCALE_SETUP["UTF-8 Locale Support"]
        NETWORK_ACCESS["External Network Access"]
        DATA_PERSISTENCE["Persistent Data Storage"]
        PROD_OPTIMIZATIONS["Production Optimizations"]
        PYTHON_INTEGRATION["Woob Framework Integration"]
        BUILD_BEHAVIOR["Conditional Update Logic"]
    end
    
    LC_ALL --> LOCALE_SETUP
    LANG --> LOCALE_SETUP
    HOST_VAR --> NETWORK_ACCESS
    KRESUS_DIR_VAR --> DATA_PERSISTENCE
    NODE_ENV_VAR --> PROD_OPTIMIZATIONS
    PYTHON_EXEC --> PYTHON_INTEGRATION
    IS_NIGHTLY_VAR --> BUILD_BEHAVIOR
```

**Sources:** [support/docker/Dockerfile-stable:47-52](), [support/docker/Dockerfile-nightly:56-62]()

## Dependency Management

The deployment process manages multiple dependency layers including system packages, Python libraries, and Node.js modules. The dependency installation is optimized for Docker layer caching.

### System Dependencies

Both Docker images install comprehensive system dependencies required for Woob framework operation:

- **Python Runtime**: `python3`, `python3-dev`, `python3-pip`, `python3-jose`
- **Build Tools**: `build-essential`, `gcc`, `g++`, `git`
- **Graphics Libraries**: `libjpeg-dev`, `libopenjp2-7-dev`, `libfreetype6-dev`, `libwebp-dev`
- **XML Processing**: `libxml2-dev`, `libxslt-dev`
- **PDF Processing**: `mupdf-tools`
- **Rust Toolchain**: Required for certain Python dependencies

### Python Dependencies

The system installs specific Python packages with version constraints to ensure Woob compatibility:

- `selenium<4.1.4` - Version constrained for Python 3.7 compatibility
- Core libraries: `simplejson`, `BeautifulSoup4`, `PyExecJS`, `typing-extensions`
- Financial libraries: `schwifty`, `pycountry`, `Crypto`, `jwt`
- Document processing: `pdfminer.six`, `Pillow`, `xlrd`, `chompjs`

**Sources:** [support/docker/Dockerfile-stable:8-39](), [support/docker/Dockerfile-nightly:8-39]()

## Build Variants

The system provides two distinct build approaches optimized for different deployment scenarios:

### Stable Build Process

The stable variant uses the published NPM package for consistent production deployments:

1. **Global Installation**: `yarn global add kresus --prefix /home/user/app --production`
2. **Package Source**: Installs from NPM registry
3. **Update Strategy**: `yarn global upgrade kresus` during container startup
4. **Optimization**: Production-only dependencies

### Nightly Build Process

The nightly variant builds directly from source for latest development features:

1. **Source Download**: Downloads from GitHub main branch
2. **Build Process**: `yarn build:prod` compilation step
3. **Dependency Cleanup**: Removes development dependencies post-build
4. **Database Support**: Adds `sqlite3` package specifically
5. **No Updates**: Source is fixed at container build time

**Sources:** [support/docker/Dockerfile-stable:42-44](), [support/docker/Dockerfile-nightly:42-52](), [support/docker/entrypoint.sh:23-27]()

## Runtime Security and User Management

The deployment system implements security best practices through user management and permission control:

```mermaid
graph TB
    subgraph "Security Setup"
        ROOT_INIT["Root Initialization<br/>System Setup"]
        USER_CREATE["User Creation<br/>useradd -d /home/user"]
        UID_MAPPING["UID Mapping<br/>LOCAL_USER_ID"]
        PERMISSION_SETUP["Permission Setup<br/>chown -R user:user"]
    end
    
    subgraph "Runtime Execution"
        CONFIG_PERMS["Config Permissions<br/>chmod 600 /opt/config.ini"]
        USER_SWITCH["User Switch<br/>exec su user"]
        APP_LAUNCH["Application Launch<br/>bin/kresus.js"]
    end
    
    ROOT_INIT --> USER_CREATE
    USER_CREATE --> UID_MAPPING
    UID_MAPPING --> PERMISSION_SETUP
    PERMISSION_SETUP --> CONFIG_PERMS
    CONFIG_PERMS --> USER_SWITCH
    USER_SWITCH --> APP_LAUNCH
```

The `entrypoint.sh` script handles the transition from root initialization to unprivileged execution, ensuring that the application runs with appropriate user permissions while maintaining access to mounted data volumes.

**Sources:** [support/docker/entrypoint.sh:9-37]()

---


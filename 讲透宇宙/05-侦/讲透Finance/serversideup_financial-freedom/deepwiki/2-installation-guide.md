<!-- source: DeepWiki mcp.deepwiki.com · repo serversideup/financial-freedom · page 2 Installation Guide · fetched 2026-11-12 -->

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/images/any-bank.png](.github/images/any-bank.png)
- [.github/images/cashflow.png](.github/images/cashflow.png)
- [.github/images/global.png](.github/images/global.png)
- [.github/images/header.png](.github/images/header.png)
- [.github/images/private-sync.png](.github/images/private-sync.png)
- [.github/images/self-host.png](.github/images/self-host.png)
- [.github/images/tagging.png](.github/images/tagging.png)
- [README.md](README.md)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.gitpod.yml](docker-compose.gitpod.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/components/content/CodeGroup.vue](docs/components/content/CodeGroup.vue)
- [docs/components/content/CodePanel.vue](docs/components/content/CodePanel.vue)
- [docs/content/docs/1.installation/2.install-on-synology.md](docs/content/docs/1.installation/2.install-on-synology.md)
- [docs/nuxt.config.ts](docs/nuxt.config.ts)
- [docs/public/images/docs/install-synology/create-project-completed.png](docs/public/images/docs/install-synology/create-project-completed.png)

</details>



This guide provides an overview of the different methods available for installing Financial Freedom, a self-hosted personal finance management application. It will help you understand each installation option and choose the most suitable one for your needs.

## Installation Methods Overview

Financial Freedom can be installed using three primary methods:

1. **Docker Compose Installation** - The recommended method for both development and production environments
2. **Gitpod Development Environment** - A cloud-based development environment for quick testing and contribution
3. **Synology NAS Installation** - Specialized deployment for Synology NAS devices

## High-Level Installation Architecture

The following diagram illustrates how the various installation methods connect to the Financial Freedom application architecture:

```mermaid
graph TD
    User["User"] --- Installation["Installation Methods"]
    Installation --- DockerCompose["Docker Compose"]
    Installation --- Gitpod["Gitpod"]
    Installation --- Synology["Synology NAS"]
    
    DockerCompose --- Environment1["Local/Server Environment"]
    Gitpod --- Environment2["Cloud Development Environment"]
    Synology --- Environment3["Synology NAS Environment"]
    
    Environment1 --- Components1["Financial Freedom Stack"]
    Environment2 --- Components2["Financial Freedom Stack"]
    Environment3 --- Components3["Financial Freedom Stack"]
    
    Components1 --- Backend1["Laravel Backend (PHP)"]
    Components1 --- Frontend1["Vue.js Frontend (Node)"]
    Components1 --- Database1["SQLite Database"]
    Components1 --- Proxy1["Traefik Reverse Proxy"]
    
    Components2 --- Backend2["Laravel Backend (PHP)"]
    Components2 --- Frontend2["Vue.js Frontend (Node)"]
    Components2 --- Database2["SQLite Database"]
    Components2 --- Proxy2["Traefik Reverse Proxy"]
    
    Components3 --- Backend3["Laravel Backend (PHP)"]
    Components3 --- Frontend3["Vue.js Frontend (Node)"]
    Components3 --- Database3["SQLite Database"]
```

Sources: [README.md:13-16]()

## Docker Compose Installation

Docker Compose is the primary method for installing Financial Freedom. It configures a complete environment with all necessary components through containerization.

```mermaid
graph TD
    DockerCompose["docker-compose.dev.yml"] --- Traefik["traefik: Traefik v3.0 Container"]
    DockerCompose --- PHP["php: Laravel Backend Container"]
    DockerCompose --- Node["node: Vue.js Frontend Container"]
    DockerCompose --- Mailpit["mailpit: axllent/mailpit Container"]
    
    Traefik --- TraefikConfig[".infrastructure/conf/traefik"]
    Traefik --- TraefikPorts["Ports: 80, 443, 5173"]
    
    PHP --- PHPConfig["Dockerfile.php (development target)"]
    PHP --- LaravelApp["/var/www/html Mount"]
    PHP --- PHPLabels["traefik.http.routers.financialfreedom"]
    
    Node --- NodeConfig["Dockerfile.node"]
    Node --- NodeVolume["/usr/src/app Mount"]
    Node --- ViteHost["VITE_HOST Environment Variable"]
    
    Mailpit --- MailpitLabels["traefik.http.routers.mailpit"]
```

The Docker Compose configuration sets up:
- A Traefik container that acts as a reverse proxy for routing and SSL handling
- A PHP container running the Laravel backend application
- A Node container for the Vue.js frontend with Vite for development
- A Mailpit container for email testing

For detailed installation instructions, see [Docker Compose Installation](#2.1).

Sources: [docker-compose.dev.yml:1-76]()

## Gitpod Development Environment

Gitpod provides a cloud-based development environment that lets you contribute to or test Financial Freedom without local installation.

```mermaid
graph TD
    Gitpod["Gitpod Workspace"] --- GitpodCompose["docker-compose.gitpod.yml"]
    GitpodCompose --- GitpodTraefik["traefik: With Gitpod-specific network aliases"]
    GitpodCompose --- GitpodPHP["php: With Gitpod-specific APP_URL"]
    GitpodCompose --- GitpodNode["node: With Gitpod-specific VITE_HOST"]
    GitpodCompose --- GitpodMailpit["mailpit: Exposed on port 8025"]
    
    GitpodTraefik --- GitpodDomain["Host: 443-WORKSPACE_ID.CLUSTER_HOST"]
    GitpodPHP --- GitpodPHPLabels["traefik.http.routers.financialfreedom"]
    GitpodNode --- GitpodNodeLabels["traefik.http.routers.vite"]
    GitpodMailpit --- GitpodMailpitConfig["traefik.enable=false"]
```

The Gitpod environment:
- Uses the same Docker container structure as the local setup
- Automatically configures the environment variables for the Gitpod workspace
- Provides preview URLs for accessing the application and services

For detailed instructions on using the Gitpod environment, see [Gitpod Development Environment](#2.2).

Sources: [docker-compose.gitpod.yml:1-38](), [README.md:10-11]()

## Synology NAS Installation

Financial Freedom can be installed on a Synology NAS using the Container Manager package available in DSM 7.2+.

```mermaid
graph TD
    SynologyNAS["Synology DSM 7.2+"] --- ContainerManager["Container Manager Package"]
    ContainerManager --- Project["Project: financial-freedom"]
    
    Project --- DockerCompose["docker-compose.yml"]
    DockerCompose --- Container["serversideup/financial-freedom:latest"]
    DockerCompose --- EnvFile[".env.conf Configuration File"]
    
    Container --- Ports["Ports: 8080:80, 8443:443"]
    Container --- Volumes["Mounted Volumes"]
    
    Volumes --- Logs["./data/logs:/var/www/html/storage/logs"]
    Volumes --- Sessions["./data/sessions:/var/www/html/storage/framework/sessions"]
    Volumes --- Database["./data/database:/var/www/html/.infrastructure/volume_data/"]
```

The Synology NAS installation:
- Uses the official Financial Freedom Docker image
- Sets up volume mappings for data persistence (logs, sessions, database)
- Configures network ports for accessing the application

For detailed instructions on installing Financial Freedom on a Synology NAS, see [Synology NAS Installation](#2.3).

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:1-91]()

## System Requirements

Below are the requirements for each installation method:

| Installation Method | Requirements |
|---------------------|--------------|
| Docker Compose | • Docker and Docker Compose<br>• Minimum 2GB RAM recommended<br>• 10GB+ free disk space<br>• Internet connection |
| Gitpod | • GitHub account<br>• Modern web browser<br>• Internet connection |
| Synology NAS | • Synology NAS with DSM 7.2+<br>• Container Manager package<br>• Minimum 2GB RAM recommended<br>• 10GB+ free disk space |

Sources: [docker-compose.dev.yml](), [docker-compose.gitpod.yml](), [docs/content/docs/1.installation/2.install-on-synology.md:13-14]()

## Choosing the Right Installation Method

Select the installation method that best fits your needs:

### Docker Compose
Best for:
- Local development environment
- Production deployment on a server
- Full control over your installation
- Active development work

### Gitpod
Best for:
- Contributing to the Financial Freedom project
- Trying the application without local installation
- Quick testing without setup overhead
- Temporary development environments

### Synology NAS Installation
Best for:
- Synology NAS owners
- Home network deployment
- User-friendly management interface
- Minimal configuration requirements

## Additional Resources

For more information about the application:
- [Architecture Overview](#3) - Learn about the application's technical architecture
- [Development Guide](#4) - Guidelines for development and contribution
- [Core Features](#5) - Information about the main features of Financial Freedom

Sources: [README.md:39-47]()

---


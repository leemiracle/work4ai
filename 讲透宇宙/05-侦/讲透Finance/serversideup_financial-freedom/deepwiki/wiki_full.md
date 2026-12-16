# Page: Financial Freedom Overview

# Financial Freedom Overview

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
- [docs/components/content/About.vue](docs/components/content/About.vue)
- [docs/content/docs/1.index.md](docs/content/docs/1.index.md)
- [docs/public/images/logos/github-white.svg](docs/public/images/logos/github-white.svg)
- [docs/public/images/logos/x-logo.svg](docs/public/images/logos/x-logo.svg)

</details>



This page provides a comprehensive introduction to the Financial Freedom project, explaining its purpose as an open-source personal finance management application, key features, and high-level architecture. For specific installation instructions, see [Installation Guide](#2).

## Introduction

Financial Freedom is an open-source alternative to commercial financial management applications like Mint, YNAB, and Monarch Money. The project aims to give users complete control over their financial data by enabling self-hosting capabilities, eliminating the need for third parties to track financial activities.

```mermaid
graph TD
    subgraph "Core Purpose"
        OwnData["Own Your Financial Data"]
        Privacy["Privacy and Security"]
        Analytics["Comprehensive Financial Analytics"]
    end
    
    OwnData --> SelfHosted["Self-hosted Application"]
    Privacy --> NoTracking["No Third-party Tracking"]
    Analytics --> FinancialInsight["Financial Insights"]
```

Sources: [README.md:13-16](), [docs/content/docs/1.index.md:18-20]()

## Key Features

Financial Freedom offers a rich set of features designed to provide comprehensive financial management capabilities:

| Feature | Description |
|---------|-------------|
| **Bank Compatibility** | Works with any financial institution through manual entry or CSV import |
| **Private Synchronization** | Keeps your financial data private on your own infrastructure |
| **Self-hosting** | Can be deployed on any device or host that supports Docker |
| **Tagging and Splitting** | Organize transactions with tags and split transactions as needed |
| **Cash Flow and Budgets** | Track cash flow and manage budgets effectively |
| **Global Currency Support** | Works with multiple currencies for international users |

The application is designed to run on any device or host that supports Docker, whether it's a cloud provider like AWS or Digital Ocean, or your own Raspberry Pi running in your basement.

Sources: [README.md:33-36](), [.github/images/tagging.png](), [.github/images/self-host.png](), [.github/images/global.png](), [.github/images/cashflow.png]()

## System Architecture

Financial Freedom is built with modern web technologies, following a layered architecture approach that separates concerns and promotes maintainability.

### High-level Architecture

```mermaid
graph TD
    User(["User"]) --- WebUI["Web Interface"]
    
    subgraph "Frontend Layer"
        WebUI --> VueComponents["Vue.js Components"]
        VueComponents --> Inertia["Inertia.js"]
        VueComponents --> Vite["Vite Build System"]
    end
    
    subgraph "Backend Layer"
        Inertia <--> Laravel["Laravel Framework"]
        Laravel --> Models["Domain Models"]
        Laravel --> Controllers["Controller Logic"]
        Laravel --> DB[("Database")]
    end
    
    subgraph "Infrastructure Layer"
        Docker["Docker Containers"]
        Traefik["Traefik Reverse Proxy"]
        Laravel --- Docker
        Traefik --- Docker
    end
    
    WebUI --- Traefik
```

The architecture combines:
- **Frontend**: Vue.js components with Inertia.js for a seamless SPA-like experience
- **Backend**: Laravel framework implementing an MVC pattern
- **Infrastructure**: Docker containers with Traefik handling routing
- **Deployment**: Supports various deployment options through Docker

Sources: [README.md:15-16]()

### Backend Structure

The backend follows Laravel's MVC architecture with models representing financial entities and controllers handling business logic.

```mermaid
graph TD
    subgraph "Web Routes"
        WebRoutes["routes/web.php"]
        WebRoutes --> AccountsRoutes["Account Routes"]
        WebRoutes --> TransactionsRoutes["Transaction Routes"] 
        WebRoutes --> SettingsRoutes["Settings Routes"]
        WebRoutes --> AuthRoutes["Auth Routes"]
    end
    
    subgraph "Controllers"
        AccountController["AccountController"]
        TransactionController["TransactionController"]
        CategoryController["CategoryController"]
        InstitutionController["InstitutionController"]
    end
    
    subgraph "Models"
        Account["Account Model"]
        Transaction["Transaction Model"]
        Category["Category Model"]
        Institution["Institution Model"]
        User["User Model"]
    end
    
    subgraph "Services"
        AddTransaction["Add Transaction Service"]
        ImportTransactions["Import Transactions Service"]
        SeedCategories["Seed Categories Service"]
    end
    
    AccountsRoutes --> AccountController
    TransactionsRoutes --> TransactionController
    SettingsRoutes --> CategoryController
    SettingsRoutes --> InstitutionController
    
    AccountController --> Account
    TransactionController --> Transaction
    TransactionController --> AddTransaction
    TransactionController --> ImportTransactions
    CategoryController --> Category
    CategoryController --> SeedCategories
    InstitutionController --> Institution
```

Key backend components include:
- **Models**: Represent financial entities like accounts, transactions, and categories
- **Controllers**: Handle API requests and implement business logic
- **Services**: Implement complex operations like transaction imports

For more details on the backend architecture, see [Backend Architecture](#3.2).

### Frontend Component Structure

The frontend is organized into Vue.js components that provide a responsive and interactive user interface.

```mermaid
graph TD
    App["App"] --> AppLayout["Authenticated Layout"]
    AppLayout --> DashboardPage["Dashboard Page"]
    AppLayout --> TransactionsPage["Transactions Page"]
    AppLayout --> AccountsPage["Accounts Page"]
    AppLayout --> SettingsPage["Settings Page"]
    
    TransactionsPage --> TransactionsTable["Transactions Table"]
    TransactionsPage --> Filters["Filters"]
    TransactionsPage --> AddTransactionModal["Add Transaction Modal"]
    
    AccountsPage --> NetWorth["Net Worth Component"]
    AccountsPage --> AccountSummary["Account Summary"]
    AccountsPage --> CashAccountsTable["Cash Accounts Table"]
    AccountsPage --> CreditCardsTable["Credit Cards Table"]
    AccountsPage --> LoansTable["Loans Table"]
    
    SettingsPage --> CategoriesSettings["Categories Settings"]
    SettingsPage --> InstitutionsSettings["Institutions Settings"]
```

The frontend features:
- **Dashboard**: For an overview of financial status
- **Transactions Management**: For tracking and categorizing financial activities
- **Accounts Overview**: For monitoring balances across different account types
- **Settings**: For configuring categories, institutions, and other preferences

For more details on the frontend architecture, see [Frontend Architecture](#3.1).

## Development Status

Financial Freedom is currently in active development. It started as a side project and gained momentum quickly, prompting the team to refactor the application to be more community-friendly and easier to deploy and customize.

Current development priorities include:
- Making the application easy to run on any device
- Improving community contribution experience
- Enhancing customization capabilities
- Simplifying the developer experience

You can track progress on the [GitHub Projects board](https://github.com/orgs/serversideup/projects/6/views/2).

Sources: [README.md:18-26](), [docs/content/docs/1.index.md:12-16]()

## Deployment Options

Financial Freedom is designed to be self-hosted, with several deployment options available:

```mermaid
graph TD
    subgraph "Development Environments"
        LocalDev["Local Development"]
        CloudDev["Cloud Development"]
    end
    
    subgraph "Production Deployment"
        DockerSelfHost["Self-hosted Docker"]
        SynologyNAS["Synology NAS"]
        CloudProvider["Cloud Providers"]
    end
    
    LocalDev --> DockerCompose["Docker Compose"]
    CloudDev --> Gitpod["Gitpod Workspace"]
    
    DockerCompose --> PHPContainer["PHP Container"]
    DockerCompose --> NodeContainer["Node Container"]
    DockerCompose --> MailpitContainer["Mailpit Container"]
    
    Gitpod --> GitpodDocker["Docker in Gitpod"]
    
    DockerSelfHost --> DockerContainer["Financial Freedom Container"]
    SynologyNAS --> ContainerManager["Container Manager"]
```

Deployment options include:
- **Docker Compose**: For local development and personal servers
- **Gitpod**: For cloud-based development
- **Synology NAS**: For home server deployment
- **Cloud Providers**: Deploy to any provider supporting Docker containers

For more information about installation options, see the [Installation Guide](#2).

Sources: [README.md:16]()

## Contributing

Financial Freedom is an open-source project that welcomes contributions from the community. There are several ways to contribute:

- **Bug Reports**: Create an issue on GitHub if you encounter problems
- **Feature Requests**: Suggest new features through GitHub Discussions
- **Code Contributions**: Submit pull requests following the contribution guidelines
- **Documentation**: Help improve documentation and this wiki
- **Testing**: Test the application and report issues

For more information on contributing, see [Contributing Guidelines](#4.3).

Sources: [README.md:39-47](), [.github/ISSUE_TEMPLATE/config.yml:1-13]()

## About the Team

Financial Freedom is developed by [Server Side Up](https://serversideup.net), a two-person team consisting of Dan Pastori and Jay Rogers who have a passion for open-source products.

```mermaid
graph TD
    SSU["Server Side Up"] --- Dan["Dan Pastori"]
    SSU --- Jay["Jay Rogers"]
    
    Dan --- DTwitter["Twitter: @danpastori"]
    Dan --- DGithub["GitHub: @danpastori"]
    
    Jay --- JTwitter["Twitter: @jaydrogers"]
    Jay --- JGithub["GitHub: @jaydrogers"]
```

The team can be found on:
- **Blog**: [serversideup.net](https://serversideup.net)
- **Community**: [community.serversideup.net](https://community.serversideup.net)
- **GitHub**: [github.com/serversideup](https://github.com/serversideup)
- **Twitter**: [@serversideup](https://twitter.com/serversideup)

Sources: [README.md:60-79](), [docs/content/docs/1.index.md:26-40](), [docs/components/content/About.vue:1-26]()

## Related Resources

For more in-depth information about specific aspects of Financial Freedom, refer to the following wiki pages:

- [Installation Guide](#2) - Different methods to install and run Financial Freedom
- [Architecture Overview](#3) - Detailed technical architecture documentation
- [Development Guide](#4) - Guidance for developers working on the project
- [Core Features](#5) - Detailed explanations of key functionality

Sources: [README.md:13-36]()

---

# Page: Installation Guide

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

# Page: Docker Compose Installation

# Docker Compose Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.infrastructure/conf/traefik/dev/certificates/local-dev-key.pem](.infrastructure/conf/traefik/dev/certificates/local-dev-key.pem)
- [.infrastructure/conf/traefik/dev/certificates/local-dev.pem](.infrastructure/conf/traefik/dev/certificates/local-dev.pem)
- [Dockerfile.php](Dockerfile.php)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.gitpod.yml](docker-compose.gitpod.yml)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



This guide provides detailed instructions for installing and running Financial Freedom using Docker Compose. Docker Compose is the recommended installation method for local development, offering a consistent and isolated environment with all necessary dependencies pre-configured.

For cloud-based development environments, see [Gitpod Development Environment](#2.2). For production deployment on NAS devices, see [Synology NAS Installation](#2.3).

## Overview

Financial Freedom uses Docker Compose to orchestrate multiple containers that work together to provide the complete application environment. This approach ensures consistent development, testing, and production environments.

```mermaid
graph TD
    subgraph "Financial Freedom Docker Environment"
        User["User Browser"] --> Traefik["Traefik Proxy Service"]
        
        subgraph "Backend Services"
            Traefik --> PHP["PHP Service<br>(Laravel + Nginx)"]
            PHP <--> Node["Node Service<br>(Vite)"]
            PHP --> Mailpit["Mailpit Service<br>(Email Testing)"]
        end
        
        subgraph "Data Persistence"
            PHP --> SQLiteDB["SQLite Database"]
            PHP --> AppStorage["Application Storage"]
        end
    end
    
    classDef default stroke-width:2px;
```

Sources: [docker-compose.yml](), [docker-compose.dev.yml](), [Dockerfile.php]()

## Prerequisites

Before installing Financial Freedom with Docker Compose, ensure you have:

1. **Docker** and **Docker Compose** installed on your system
2. **Git** for cloning the repository
3. **Terminal/Command Line** access

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/serversideup/financial-freedom.git
cd financial-freedom
```

### 2. Environment Setup

Create a `.env` file in the project root by copying the example:

```bash
cp .env.example .env
```

For local development, ensure these environment variables are properly set:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `SPIN_USER_ID` | Maps your host user ID to container user | Current user ID |
| `SPIN_GROUP_ID` | Maps your host group ID to container group | Current group ID |
| `APP_URL` | Base URL for application | https://financialfreedom.dev.test |

### 3. Start the Docker Environment

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

This command combines the base configuration from `docker-compose.yml` with development-specific settings from `docker-compose.dev.yml`.

Sources: [docker-compose.yml](), [docker-compose.dev.yml]()

## Docker Compose Architecture

Financial Freedom's Docker Compose setup consists of several interconnected services:

```mermaid
graph TD
    subgraph "docker-compose"
        subgraph "traefik_service"
            traefik["Traefik v3.0"]
            certs["TLS Certificates"]
        end
        
        subgraph "php_service"
            php["PHP 8.3 + FPM + Nginx"]
            laravel["Laravel Application"]
        end
        
        subgraph "node_service"
            node["Node.js"]
            vite["Vite Dev Server"]
        end
        
        subgraph "mailpit_service"
            mailpit["Mailpit Email Testing"]
        end
        
        traefik --> |"Routes HTTPS traffic"| php
        traefik --> |"Routes Vite HMR"| node
        traefik --> |"Routes email UI"| mailpit
        
        php <--> |"Shares codebase"| node
    end
    
    Browser["Web Browser"] --> |"HTTPS"| traefik
    
    classDef default stroke-width:2px;
```

Sources: [docker-compose.yml](), [docker-compose.dev.yml](), [Dockerfile.php]()

### Service Details

#### Traefik Service

The Traefik service functions as a reverse proxy, handling:

- SSL/TLS termination
- Routing to appropriate backend services
- Local domain name resolution

Configuration from [docker-compose.dev.yml:2-16]():
- Exposes ports 80, 443, and 5173 (for Vite)
- Uses the domain `financialfreedom.dev.test`
- Mounts Docker socket and certificate files

#### PHP Service

The PHP service hosts the Laravel application:

- Built from `Dockerfile.php` using the `development` target
- Uses PHP 8.3 with FPM and Nginx for serving the application
- Mounts the project directory for live code changes

Configuration from [docker-compose.dev.yml:18-40]():
- Builds using `Dockerfile.php` with the development target
- Maps user and group IDs for proper permissions
- Uses HTTPS with Traefik for secure local development

#### Node Service

The Node service handles JavaScript compilation and hot module replacement:

- Runs the Vite development server
- Compiles frontend assets
- Enables hot reloading for frontend development

Configuration from [docker-compose.dev.yml:42-61]():
- Builds using `Dockerfile.node`
- Exposes Vite server via Traefik at `vite.dev.test`
- Shares the codebase with the PHP service

#### Mailpit Service

The Mailpit service provides email testing capabilities:

- Captures all outgoing emails from the application
- Provides a web interface for viewing sent emails

Configuration from [docker-compose.dev.yml:63-75]():
- Uses the `axllent/mailpit` image
- Accessible via Traefik at `mailpit.dev.test`

Sources: [docker-compose.dev.yml]()

## Accessing the Application

After starting the Docker environment, the application is accessible at:

| Service | URL |
|---------|-----|
| Financial Freedom Application | https://financialfreedom.dev.test |
| Vite Development Server | https://vite.dev.test |
| Mailpit Email Testing | https://mailpit.dev.test |

### Local Domain Name Setup

The application uses `.dev.test` domains which are configured through Traefik. You may need to:

1. Add entries to your hosts file, or
2. Use a local DNS resolver like dnsmasq

## Development Workflow

Financial Freedom's Docker setup enables an efficient development workflow:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant IDE as "Code Editor"
    participant Docker as "Docker Compose"
    participant Browser as "Web Browser"
    
    Dev->>IDE: Edit code files
    IDE->>Docker: Files synced via volume mount
    Docker->>Docker: PHP/Node services detect changes
    
    alt Frontend Changes
        Docker->>Browser: Hot Module Replacement via Vite
    else Backend Changes
        Dev->>Browser: Refresh for PHP changes
    end
    
    Browser->>Dev: View changes instantly
    
    note over Docker: All services stay running<br>without manual restarts
    
    classDef default stroke-width:2px;
```

Sources: [docker-compose.dev.yml](), [Dockerfile.php]()

## Database and Storage

Financial Freedom uses SQLite by default for the database. The Docker setup includes:

- Persistence for SQLite database files
- Storage volumes for uploaded files and application data

This ensures your data is preserved between container restarts.

## CLI Access and Artisan Commands

To run Laravel Artisan commands within the container:

```bash
docker compose exec php php artisan <command>
```

For example, to run migrations:

```bash
docker compose exec php php artisan migrate
```

## Alternative Build Configurations

Financial Freedom includes several Docker Compose configurations for different environments:

### CI Environment

For automated testing and continuous integration:

```bash
docker compose -f docker-compose.yml -f docker-compose.ci.yml up -d
```

Sources: [docker-compose.ci.yml]()

### Production Environment

For production deployment:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

Sources: [docker-compose.prod.yml]()

### Gitpod Environment

For cloud-based development in Gitpod (see [Gitpod Development Environment](#2.2) for more details):

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml -f docker-compose.gitpod.yml up -d
```

Sources: [docker-compose.gitpod.yml]()

## Troubleshooting

### Port Conflicts

If you see errors about ports being in use, check if you have other services using ports 80, 443, or 5173.

### SSL Certificate Issues

The development environment uses self-signed certificates located in `.infrastructure/conf/traefik/dev/certificates/`. If you encounter certificate warnings in your browser, you can:

1. Add an exception for the certificate in your browser
2. Install the certificate in your system's trust store

Sources: [.infrastructure/conf/traefik/dev/certificates/local-dev.pem](), [.infrastructure/conf/traefik/dev/certificates/local-dev-key.pem]()

### Permission Issues

If you encounter permission problems, ensure the `SPIN_USER_ID` and `SPIN_GROUP_ID` environment variables are correctly set to match your host user and group IDs.

## Stopping the Environment

To stop the Docker environment:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml down
```

To completely remove all containers, networks, and volumes:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml down -v
```

## Next Steps

After successfully installing Financial Freedom with Docker Compose, you might want to:

1. Learn about the [Architecture Overview](#3)
2. Explore the [Frontend Architecture](#3.1) and [Backend Architecture](#3.2)
3. Set up a [Local Development Environment](#4.1) for contributing

For production deployment on NAS devices, see [Synology NAS Installation](#2.3).

---

# Page: Gitpod Development Environment

# Gitpod Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitpod.Dockerfile](.gitpod.Dockerfile)
- [.gitpod.yml](.gitpod.yml)
- [vite.config.js](vite.config.js)

</details>



## Purpose and Scope

This document details the Gitpod cloud development environment setup for Financial Freedom, enabling immediate code contributions without local environment configuration. It covers the Gitpod workspace structure, initialization process, and development workflow. For local development using Docker Compose, see [Docker Compose Installation](#2.1). For production deployment on NAS devices, see [Synology NAS Installation](#2.3).

## Environment Overview

Gitpod provides a fully configured cloud development environment for Financial Freedom with all necessary services pre-configured.

```mermaid
graph TD
    subgraph "Gitpod Workspace"
        IDE["Gitpod IDE"]
        subgraph "Containers"
            PHP["PHP Service (Laravel)"]
            Node["Node Service (Vite)"]
            Mailpit["Mailpit (Email Testing)"]
            Traefik["Traefik (Reverse Proxy)"]
        end
        Config["Configuration Files
        .gitpod.yml
        .gitpod.Dockerfile"]
    end
    
    IDE --- |"controls"| Containers
    IDE --- |"edits"| Config
    
    PHP --- |"serves web application"| Traefik
    Node --- |"serves frontend assets"| Traefik
    
    User["Developer"] --- |"accesses via browser"| IDE
    User --- |"preview application"| WebPreview["Web Preview
    (port 443)"]
    
    Traefik --- WebPreview
```

The Gitpod environment uses a containerized architecture orchestrated by Spin, a custom CLI tool used in the project.

Sources: [.gitpod.yml:1-70](), [.gitpod.Dockerfile:1-7]()

## Getting Started

### Launching a Gitpod Workspace

To start development with Gitpod:

1. Navigate to the Financial Freedom GitHub repository
2. Click the "Gitpod" button, or prefix the repository URL with `gitpod.io/#`
3. Wait for the environment to initialize (this takes a few minutes)

The initialization process executes tasks defined in the Gitpod configuration file, setting up all required services.

### Initialization Process

```mermaid
sequenceDiagram
    participant Developer
    participant Gitpod as "Gitpod Platform"
    participant Tasks as "Initialization Tasks"
    participant Services as "Application Services"
    
    Developer->>Gitpod: Launch workspace
    Gitpod->>Gitpod: Provision container using .gitpod.Dockerfile
    Gitpod->>Tasks: Execute "Build & Start" task
    Tasks->>Tasks: Create .env file if not exists
    Tasks->>Tasks: Install Spin CLI tool
    Tasks->>Tasks: Install PHP dependencies
    Tasks->>Tasks: Install Node dependencies 
    Tasks->>Tasks: Generate application key
    Tasks->>Services: Start services with "spin up"
    
    Tasks->>Tasks: Execute "Node Watch & Migrations" task
    Tasks->>Services: Run database migrations
    Tasks->>Services: Start Vite development server
    
    Tasks->>Tasks: Execute "Terminal & Welcome" task
    Tasks->>Developer: Display welcome message with preview URL
    Tasks->>Developer: Open application preview
```

Sources: [.gitpod.yml:4-47]()

## Environment Configuration

### Gitpod Configuration

The workspace is configured through the `.gitpod.yml` file which defines:

1. Base Docker image (via `.gitpod.Dockerfile`)
2. Initialization tasks
3. Exposed ports and their behavior

#### Key Initialization Tasks

| Task | Purpose | Key Operations |
|------|---------|----------------|
| Build & Start | Environment setup | Copy .env, install dependencies, generate key |
| Node Watch & Migrations | Frontend & DB setup | Run migrations, start Vite development server |
| Terminal & Welcome | User guidance | Display welcome message, open application preview |

Sources: [.gitpod.yml:4-47]()

#### Port Configuration

| Port | Service | Description |
|------|---------|-------------|
| 443 | HTTPS | Main application access |
| 5173 | Vite | Frontend development server |
| 8025 | Mailpit | Email testing interface |
| 8080 | Traefik | Reverse proxy dashboard |

Sources: [.gitpod.yml:49-70]()

### Docker Configuration

The environment uses a custom Docker image based on `gitpod/workspace-base` with the Spin CLI tool pre-configured:

```mermaid
graph TD
    BaseImage["gitpod/workspace-base"] --> GitpodImage["Financial Freedom Gitpod Image"]
    
    subgraph "Image Configuration"
        SpinEnv["SPIN_ENV=dev,gitpod"]
        PathConfig["PATH includes ~/.spin/bin"]
    end
    
    GitpodImage --- SpinEnv
    GitpodImage --- PathConfig
```

Sources: [.gitpod.Dockerfile:1-7]()

### Environment Variables

The application uses environment variables defined in the `.env` file, which is created from `.env.example` during initialization.

Key environment variables include:

- Application configuration (`APP_NAME`, `APP_ENV`, `APP_URL`, etc.)
- Database settings (using SQLite)
- Mail configuration (using Mailpit for testing)
- Spin configuration
- Registration settings

Sources: [.env.example:1-48]()

## Development Workflow

### Application Structure in Gitpod

```mermaid
graph LR
    subgraph "Financial Freedom Codebase"
        Frontend["Frontend (Vue.js)"]
        Backend["Backend (Laravel)"]
        Config["Configuration Files"]
    end
    
    subgraph "Development Services"
        LaravelServer["Laravel Server (PHP)"]
        ViteServer["Vite Dev Server"]
        MailpitServer["Mailpit Server"]
        SQLiteDB["SQLite Database
        /var/www/html/.infrastructure/volume_data/database.sqlite"]
    end
    
    Frontend --> ViteServer
    Backend --> LaravelServer
    LaravelServer --> SQLiteDB
    LaravelServer --> MailpitServer
```

Sources: [.env.example:13-15](), [.gitpod.yml:4-47]()

### Available Development URLs

After initialization, you can access:

1. The application via HTTPS on port 443 (URL provided in the welcome message)
2. Email testing interface on port 8025
3. Traefik dashboard on port 8080

### Working with Vite

The frontend uses Vite for development and building assets. The Vite configuration is set up to work seamlessly within the Gitpod environment:

```mermaid
graph TD
    ViteConfig["vite.config.js"] --> Plugins["Plugins
    - basicSsl
    - laravel
    - vue"]
    
    ViteConfig --> ServerConfig["Server Configuration
    - Host from environment
    - HMR over port 443"]
    
    EntryPoint["Entry Point:
    resources/js/app.js"] --> ViteServer["Vite Dev Server"]
    
    Plugins --> ViteServer
    ServerConfig --> ViteServer
```

The Vite server is configured to use HTTPS and to coordinate hot module replacement (HMR) through port 443, making it work properly within the Gitpod environment.

Sources: [vite.config.js:1-33]()

## Common Development Tasks

### Accessing the Terminal

Gitpod provides multiple terminal instances, already configured for different tasks. You can create additional terminals from the Gitpod menu.

### Running Commands with Spin

Most development commands should be run using the Spin CLI:

| Task | Command |
|------|---------|
| Run PHP Artisan command | `spin exec php php artisan <command>` |
| Install PHP dependency | `spin run php composer require <package>` |
| Install Node dependency | `spin run node yarn add <package>` |
| Run database migrations | `spin exec php php artisan migrate` |

### Stopping and Restarting Services

- To stop all services: Press Ctrl+C in the terminal running `spin up`
- To restart services: Run `spin up` in a terminal

## Troubleshooting

### Common Issues

1. **Preview not working**: Ensure the Vite development server is running. Check the Node Watch terminal.

2. **Database connection failure**: Verify the SQLite database path in `.env` file is correct.

3. **Dependencies not loading**: Try reinstalling dependencies with:
   ```
   spin run php composer install
   spin run node yarn install
   ```

4. **Application key issues**: Generate a new application key with:
   ```
   spin run php php artisan key:generate
   ```

### Restarting the Workspace

If you encounter persistent issues, you can restart the Gitpod workspace by:

1. Closing the workspace
2. Reopening it from the Gitpod dashboard or repository

## Conclusion

The Gitpod development environment provides a quick, consistent way to develop and contribute to Financial Freedom without complex local setup. All necessary services are pre-configured and immediately available in your browser.

---

# Page: Synology NAS Installation

# Synology NAS Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/content/CodeGroup.vue](docs/components/content/CodeGroup.vue)
- [docs/components/content/CodePanel.vue](docs/components/content/CodePanel.vue)
- [docs/content/docs/1.installation/2.install-on-synology.md](docs/content/docs/1.installation/2.install-on-synology.md)
- [docs/nuxt.config.ts](docs/nuxt.config.ts)
- [docs/public/images/docs/install-synology/create-project-completed.png](docs/public/images/docs/install-synology/create-project-completed.png)

</details>



This guide provides step-by-step instructions for installing Financial Freedom on a Synology NAS using Docker. Financial Freedom is designed to be self-hosted, and Synology NAS provides a convenient platform for personal deployment. For other installation methods, see [Docker Compose Installation](#2.1) or [Gitpod Development Environment](#2.2).

## Overview

Financial Freedom can run on Synology DSM 7.2+ using Docker and the built-in Container Manager. This deployment method lets you host the application on your own NAS without needing a separate server.

```mermaid
flowchart TD
    subgraph "Synology NAS"
        DSM["DSM 7.2+"]
        CM["Container Manager"]
        DC["docker-compose.yml"]
        ENV[".env.conf"]
        
        subgraph "Financial Freedom Container"
            FF["serversideup/financial-freedom:latest"]
            subgraph "Volumes"
                LOGS["./data/logs"]
                SESSIONS["./data/sessions"]
                DB["./data/database"]
            end
        end
        
        DSM --> CM
        CM --> DC
        DC --> FF
        ENV --> FF
        FF --> LOGS
        FF --> SESSIONS
        FF --> DB
    end
    
    USER["User"] -->|"HTTPS (8443)"| FF
    USER -->|"HTTP (8080)"| FF
```

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:1-91]()

## Prerequisites

Before beginning the installation, ensure your Synology NAS meets the following requirements:

- DSM 7.2 or higher (recommended for native Container Manager support)
- Sufficient storage space for the application and its data
- Network access to the NAS

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:13-14]()

## Installation Steps

### 1. Create Data Storage Folder

First, create a folder to store your Financial Freedom data. This folder will contain all persistent data for the application.

1. Open File Station on your Synology NAS
2. Create a new folder (recommended location is on your fastest volume, such as an SSD)
3. You might name it something like `financial-freedom` or `docker/financial-freedom`

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:16-19]()

### 2. Prepare Environment Configuration

Next, create an environment configuration file to store application settings:

1. Download the [`.env.example`](https://raw.githubusercontent.com/serversideup/financial-freedom/main/.env.example) file from the Financial Freedom repository
2. Upload the file to the folder you created in the previous step
3. Rename the file to `.env.conf` (this extension makes it easier to manage in File Station)
4. Edit the file using Synology's Text Editor package
5. Important: Set a proper `APP_KEY` value (you can generate one using [Laravel Key Generator](https://laravel-encryption-key-generator.vercel.app/))

Your folder structure should look like this:

```
financial-freedom/
└── .env.conf
```

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:21-44]()

### 3. Install Container Manager

The Container Manager is a package provided by Synology that facilitates running Docker containers:

1. Open Package Center on your Synology NAS
2. Search for "Container Manager"
3. Click "Install" to install the package

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:47-50]()

### 4. Create Docker Compose Project

Now you'll set up the Docker container for Financial Freedom:

1. Open Container Manager
2. Click "Create" under "Projects" to create a new project
3. Configure the project with the following details:
   - **Project name**: `financial-freedom`
   - **Path**: Select the folder you created earlier
   - **Source**: Select "Create docker-compose.yml"
4. Use the following template for your `docker-compose.yml` file:

```yaml
version: '3.8'
services:

  php:
    image: serversideup/financial-freedom:latest
    ports:
      - 8080:80
      - 8443:443
    env_file:
      - .env.conf
    volumes:
      - ./data/logs:/var/www/html/storage/logs
      - ./data/sessions:/var/www/html/storage/framework/sessions
      - ./data/database:/var/www/html/.infrastructure/volume_data/
```

5. Click "Next" to continue
6. You can skip enabling the web portal via Web Station if prompted

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:52-88]()

## Directory Structure and Data Flow

The installation creates the following structure on your Synology NAS:

```mermaid
graph TD
    subgraph "Synology File System"
        FF["financial-freedom/"]
        DF["data/"]
        LF["data/logs/"]
        SF["data/sessions/"]
        DBF["data/database/"]
        ENV[".env.conf"]
        DC["docker-compose.yml"]
        
        FF --> DF
        FF --> ENV
        FF --> DC
        DF --> LF
        DF --> SF
        DF --> DBF
    end
    
    subgraph "Docker Container"
        APP["Financial Freedom Web App"]
        AppLogs["/var/www/html/storage/logs"]
        AppSessions["/var/www/html/storage/framework/sessions"]
        AppDB["/var/www/html/.infrastructure/volume_data/"]
    end
    
    LF -->|"Volume Mount"| AppLogs
    SF -->|"Volume Mount"| AppSessions
    DBF -->|"Volume Mount"| AppDB
    ENV -->|"Environment Config"| APP
```

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:68-84]()

## Accessing Financial Freedom

After the container starts running, you can access Financial Freedom using your web browser:

- HTTP: `http://<your-synology-ip>:8080`
- HTTPS: `https://<your-synology-ip>:8443`

Replace `<your-synology-ip>` with the IP address of your Synology NAS.

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:90-91]()

## Troubleshooting

If you encounter issues during the installation or when accessing Financial Freedom:

1. Check that Container Manager is running properly
2. Verify that the ports (8080 and 8443) are not being used by other applications
3. Check the container logs in Container Manager for any error messages
4. Ensure your `.env.conf` file has the proper configuration, especially the `APP_KEY` value

If you need more detailed troubleshooting information, check the application logs in the mapped volume at `financial-freedom/data/logs`.

Sources: [docs/content/docs/1.installation/2.install-on-synology.md:1-91]()

---

# Page: Architecture Overview

# Architecture Overview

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
- [app/Http/Middleware/TrustProxies.php](app/Http/Middleware/TrustProxies.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.gitpod.yml](docker-compose.gitpod.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



This document provides a technical overview of the Financial Freedom application architecture, explaining the core components and their interactions. It covers the system's structure from a high-level perspective, including frontend, backend, infrastructure, and deployment aspects.

For detailed information about specific subsystems, refer to the following pages:
- For frontend architecture details, see [Frontend Architecture](#3.1)
- For backend architecture details, see [Backend Architecture](#3.2)
- For Docker infrastructure details, see [Docker Infrastructure](#3.3)

## System Overview

Financial Freedom is built as a modern web application following a client-server architecture pattern. It utilizes Laravel as the backend framework and Vue.js for the frontend, connected via Inertia.js to provide a seamless single-page application experience while leveraging Laravel's routing and controllers.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Client Side"
        Browser["Web Browser"]
        Browser --> InertiaApp["Inertia.js Client"]
        InertiaApp --> VueComponents["Vue Components"]
    end

    subgraph "Server Side"
        TraefikProxy["Traefik Reverse Proxy"]
        Browser --> TraefikProxy
        
        subgraph "PHP Container"
            LaravelApp["Laravel Application"]
            TraefikProxy --> LaravelApp
            LaravelApp --> InertiaServer["Inertia.js Server"]
            LaravelApp --> Controllers["Controllers"]
            Controllers --> Models["Models"]
            Models --> Database[(Database)]
        end
        
        subgraph "Node Container (Dev)"
            ViteServer["Vite Dev Server"]
            VueComponents -.-> ViteServer
        end
    end
```

Sources:
- [docker-compose.yml]()
- [docker-compose.dev.yml]()
- [README.md]()
- [composer.json]()

## Core Components

The application is built on several key components that work together to provide a cohesive experience:

### Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Frontend Framework | Vue.js | Component-based UI architecture |
| Backend Framework | Laravel | Server-side logic, routing, models |
| Data Layer | Laravel Eloquent | ORM for database interactions |
| API Communication | Inertia.js | Connects Laravel and Vue without building an API |
| Build System | Vite | Frontend asset compilation and hot reloading |
| Authentication | Laravel Sanctum | User authentication system |
| Containerization | Docker | Consistent development and deployment environments |
| Reverse Proxy | Traefik | Request routing, SSL termination |
| CI/CD | GitHub Actions | Automated testing and deployment |

Sources:
- [composer.json]()
- [README.md]()
- [docker-compose.dev.yml]()

### Component Relationship Diagram

```mermaid
graph TD
    subgraph "Web Interface"
        Routes["Web Routes"] --> Controllers["Controllers"]
        Controllers --> Services["Application Services"]
        Controllers --> InertiaResponse["Inertia Response"]
        InertiaResponse --> VuePages["Vue Pages"]
        VuePages --> VueComponents["Vue Components"]
    end
    
    subgraph "Data Layer"
        Services --> Models["Eloquent Models"]
        Controllers --> Models
        Models --> Database[(Database)]
    end
    
    subgraph "Auth System"
        Auth["Authentication"] --> User["User Model"]
        Controllers -.-> Auth
    end
    
    subgraph "Domain Logic"
        TransactionSystem["Transaction System"]
        AccountSystem["Accounts System"]
        CategoriesSystem["Categories System"]
        
        Services -.-> TransactionSystem
        Services -.-> AccountSystem
        Services -.-> CategoriesSystem
        
        TransactionSystem --> Models
        AccountSystem --> Models
        CategoriesSystem --> Models
    end
```

Sources:
- [app/Http/Middleware/TrustProxies.php]()
- [composer.json]()

## Infrastructure Architecture

Financial Freedom is designed as a containerized application using Docker, which allows for consistent environments across development, testing, and production.

### Container Architecture

```mermaid
graph TB
    subgraph "Docker Environment"
        Traefik["Traefik Container"]
        PHP["PHP Application Container"]
        Node["Node Container (Dev)"]
        Mailpit["Mailpit Container (Dev)"]
        
        User[("User")] --> Traefik
        Traefik --> PHP
        Traefik --> Node
        PHP --> Node
        PHP --> Mailpit
    end
    
    subgraph "Persistent Storage"
        PHP --> Volumes[("Docker Volumes")]
        Database[(Database)]
        Volumes --> Database
    end
    
    subgraph "External Services"
        PHP -.-> ExternalAPIs["External APIs"]
    end
```

Sources:
- [docker-compose.yml]()
- [docker-compose.dev.yml]()
- [docker-compose.ci.yml]()

### Development Environments

Financial Freedom supports multiple development environments, each configured for different use cases:

1. **Local Development** - Using Docker Compose with hot-reloading
2. **Gitpod Cloud Development** - Full development environment in the cloud
3. **CI Testing Environment** - Used for automated testing in GitHub Actions
4. **Production Deployment** - Self-hosted Docker deployment

#### Environment Configuration Comparison

| Feature | Local Dev | Gitpod | CI | Production |
|---------|-----------|--------|-------|------------|
| Containers | PHP, Node, Traefik, Mailpit | PHP, Node, Traefik, Mailpit | PHP, Node, Mailpit | PHP, Traefik |
| Hot Reloading | Yes (Vite) | Yes (Vite) | No | No |
| SSL | Self-signed | Gitpod managed | Not used | User provided |
| Network | Local bridge | Gitpod proxy | Internal | User defined |
| Public Access | Local only | Gitpod URL | None | User provided |

Sources:
- [docker-compose.dev.yml]()
- [docker-compose.gitpod.yml]()
- [docker-compose.ci.yml]()
- [docker-compose.yml]()

## Data Flow Architecture

The application follows a standard MVC pattern with Inertia.js bridging the gap between server and client. Here's how a typical request flows through the system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Browser as "Browser"
    participant Traefik as "Traefik Proxy"
    participant Laravel as "Laravel App"
    participant Controller as "Controller"
    participant Model as "Model"
    participant DB as "Database"
    participant Inertia as "Inertia.js"
    participant Vue as "Vue Components"

    User->>Browser: Interacts with UI
    Browser->>Traefik: HTTP Request
    Traefik->>Laravel: Route Request
    Laravel->>Controller: Handle Request
    Controller->>Model: Query/Update Data
    Model->>DB: Database Operations
    DB-->>Model: Return Results
    Model-->>Controller: Return Data
    Controller->>Inertia: Prepare Response
    Inertia-->>Vue: Send Page Props
    Vue-->>Browser: Render UI
    Browser-->>User: Display Result
```

Sources:
- [app/Http/Middleware/TrustProxies.php]()
- [docker-compose.dev.yml]()

## Application Modules and Features

Financial Freedom is organized around core financial management concepts:

```mermaid
graph LR
    subgraph "Core Features"
        Accounts["Accounts Management"]
        Transactions["Transactions System"]
        Categories["Categories & Rules"]
        Reports["Financial Reports"]
        Settings["System Settings"]
    end
    
    subgraph "Account Types"
        Accounts --> CashAccounts["Cash Accounts"]
        Accounts --> CreditCards["Credit Cards"]
        Accounts --> Loans["Loans"]
        Accounts --> Investments["Investments"]
    end
    
    subgraph "Transaction Features"
        Transactions --> Import["Import Transactions"]
        Transactions --> Categorize["Auto-Categorization"]
        Transactions --> Split["Split Transactions"]
        Transactions --> Tag["Tagging System"]
    end
    
    subgraph "Financial Analysis"
        Reports --> NetWorth["Net Worth Tracking"]
        Reports --> CashFlow["Cash Flow Analysis"]
        Reports --> Budgets["Budget Tracking"]
        Reports --> Trends["Spending Trends"]
    end
```

Sources:
- [README.md]()
- [.github/images/tagging.png]()
- [.github/images/self-host.png]()
- [.github/images/global.png]()
- [.github/images/cashflow.png]()

## Deployment Architecture

Financial Freedom is designed to be self-hosted on a variety of platforms, from cloud providers to home servers. The application is distributed as Docker images, allowing for flexible deployment options.

```mermaid
graph TB
    subgraph "CI/CD Pipeline"
        GitRepo["GitHub Repository"]
        GitRepo --> |"Push to main"| GHActions["GitHub Actions"]
        GitRepo --> |"Release tag"| ReleaseWorkflow["Release Workflow"]
        GHActions --> DockerHub["Docker Hub"]
        ReleaseWorkflow --> DockerHub
    end
    
    subgraph "Deployment Options"
        DockerHub --> CloudDeploy["Cloud Deployment"]
        DockerHub --> HomeLab["Home Server"]
        DockerHub --> NAS["Synology NAS"]
        
        CloudDeploy --> |"Docker Compose"| CloudInstance["Cloud Instance"]
        HomeLab --> |"Docker Compose"| HomeServer["Home Server"]
        NAS --> |"Container Manager"| SynologyApp["Financial Freedom App"]
    end
```

Sources:
- [docker-compose.yml]()
- [README.md]()
- [.github/ISSUE_TEMPLATE/config.yml]()

## Security Architecture

Financial Freedom is designed with security in mind, particularly for a self-hosted financial application:

1. **Authentication** - Laravel Sanctum for secure authentication
2. **Private Data** - All data remains on your self-hosted instance
3. **SSL/TLS** - Traefik handles SSL termination and secure connections
4. **Docker Isolation** - Application runs in isolated containers
5. **No External Dependencies** - Financial data doesn't leave your control

Sources:
- [app/Http/Middleware/TrustProxies.php]()
- [docker-compose.dev.yml]()
- [README.md]()

## Extension Points

Financial Freedom is designed to be extensible in several key areas:

1. **Modules System** - The application uses Laravel Modules to allow for modular extensions
2. **Custom Import Formats** - Support for custom financial data import formats
3. **Categorization Rules** - Customizable rules for transaction categorization
4. **UI Theming** - Frontend theming capabilities

Sources:
- [composer.json]()
- [README.md]()

## Conclusion

Financial Freedom's architecture is designed for flexibility, security, and ease of deployment. By leveraging modern web technologies and containerization, it provides a robust platform for personal financial management that can be self-hosted on various environments, from cloud servers to home NAS devices.

The separation of concerns between the frontend and backend components, combined with the use of Inertia.js, allows for a seamless user experience while maintaining the benefits of both Laravel and Vue.js. The containerized approach ensures consistency across development and production environments, making it easier to maintain and extend the application.

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/SeedCategories.php](app/Console/Commands/SeedCategories.php)
- [app/Providers/AuthServiceProvider.php](app/Providers/AuthServiceProvider.php)
- [resources/js/Components/Dropdown.vue](resources/js/Components/Dropdown.vue)
- [resources/js/Components/InputLabel.vue](resources/js/Components/InputLabel.vue)
- [resources/js/Components/SuffixTextInput.vue](resources/js/Components/SuffixTextInput.vue)
- [resources/js/Pages/Accounts/Index.vue](resources/js/Pages/Accounts/Index.vue)
- [resources/js/Pages/Accounts/Partials/AccountSummary.vue](resources/js/Pages/Accounts/Partials/AccountSummary.vue)
- [resources/js/Pages/Accounts/Partials/AddAccountModal.vue](resources/js/Pages/Accounts/Partials/AddAccountModal.vue)
- [resources/js/Pages/Accounts/Partials/NetWorth.vue](resources/js/Pages/Accounts/Partials/NetWorth.vue)
- [resources/js/Pages/Auth/Register.vue](resources/js/Pages/Auth/Register.vue)
- [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue](resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue)
- [resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue](resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue)
- [resources/js/Pages/Settings/Index.vue](resources/js/Pages/Settings/Index.vue)
- [resources/js/Pages/Settings/Institutions/Partials/AddInstitutionModal.vue](resources/js/Pages/Settings/Institutions/Partials/AddInstitutionModal.vue)
- [resources/js/Pages/Transactions/Index.vue](resources/js/Pages/Transactions/Index.vue)

</details>



The Frontend Architecture section outlines the structure, organization, and key patterns used in the Vue.js frontend of the Financial Freedom application. This document explains how components are structured, how pages are composed, and how different parts of the frontend communicate with each other and the backend.

For information about the backend systems that support this frontend, see [Backend Architecture](#3.2).

## Core Technologies

The Financial Freedom frontend is built using the following key technologies:

- **Vue.js 3**: For reactive UI components
- **Inertia.js**: For maintaining server-side routing with SPA-like navigation
- **Tailwind CSS**: For styling components with utility classes
- **VueUse**: For additional composable utilities, including the event bus system

Sources: [resources/js/Pages/Transactions/Index.vue:41-60](), [resources/js/Pages/Accounts/Index.vue:45-62](), [resources/js/Pages/Settings/Index.vue:67-111]()

## Component Architecture

The application follows a hierarchical component structure with layout components providing the overall page structure and specialized components handling specific functionality.

```mermaid
graph TD
    App["App"] --> Layouts["Layouts"]
    App --> Pages["Pages"]
    App --> Components["Shared Components"]
    
    Layouts --> AuthLayout["AuthenticatedLayout.vue"]
    Layouts --> GuestLayout["GuestLayout.vue"]
    
    Pages --> TransPage["Transactions/Index.vue"]
    Pages --> AccPage["Accounts/Index.vue"]
    Pages --> SettingsPage["Settings/Index.vue"]
    Pages --> AuthPages["Auth/*.vue"]
    
    TransPage --> TransTable["TransactionsTable.vue"]
    TransPage --> TransFilters["Filters.vue"]
    TransPage --> AddTransModal["AddTransactionModal.vue"]
    
    AccPage --> NetWorth["NetWorth.vue"]
    AccPage --> AccTable["Account Tables"]
    AccPage --> AccSummary["AccountSummary.vue"]
    
    Components --> TextInput["TextInput.vue"]
    Components --> InputLabel["InputLabel.vue"]
    Components --> Modal["Modal.vue"]
    Components --> PrefixInput["PrefixTextInput.vue"]
```

Sources: [resources/js/Pages/Transactions/Index.vue:40-46](), [resources/js/Pages/Accounts/Index.vue:45-60](), [resources/js/Components/InputLabel.vue:1-14]()

### Layout Components

The application uses two primary layout components:

- **AuthenticatedLayout**: Used for all pages requiring authentication, providing common navigation, headers, and structure
- **GuestLayout**: Used for authentication screens (login, registration, password reset)

Each page component specifies its layout through the `layout` property:

```javascript
export default {
    layout: AuthenticatedLayout
};
```

Sources: [resources/js/Pages/Transactions/Index.vue:40-46](), [resources/js/Pages/Accounts/Index.vue:45-50](), [resources/js/Pages/Auth/Register.vue:111-116]()

### Page Components

Page components represent the main views of the application. Each handles a specific aspect of financial management:

1. **Transactions**: Transaction listing, filtering, and management
2. **Accounts**: Account overview, net worth calculation, and account management
3. **Settings**: Application configuration, categories, and institutions
4. **Auth**: User authentication (login, registration)

Sources: [resources/js/Pages/Transactions/Index.vue:1-60](), [resources/js/Pages/Accounts/Index.vue:1-98](), [resources/js/Pages/Settings/Index.vue:1-112]()

## Page Structure and Composition

Each page is composed of multiple specialized components that handle different aspects of functionality. The following diagram shows the structure of major pages:

```mermaid
graph TD
    subgraph "Transactions Page"
        TransPage["Transactions/Index.vue"]
        TransHeader["Header with Add Button"]
        TransContent["Main Content Area"]
        
        TransPage --> TransHeader
        TransPage --> TransContent
        
        TransContent --> TransTableComp["TransactionsTable Component"]
        TransContent --> FiltersComp["Filters Component"]
        TransPage --> AddTransModalComp["AddTransactionModal Component"]
    end
    
    subgraph "Accounts Page"
        AccPage["Accounts/Index.vue"]
        AccHeader["Header with Add Button"]
        AccContent["Main Content Grid"]
        
        AccPage --> AccHeader
        AccPage --> AccContent
        
        AccContent --> NetWorthComp["NetWorth Component"]
        AccContent --> AccountTablesComp["Account Tables Section"]
        AccContent --> SummaryComp["AccountSummary Component"]
        AccPage --> AddAccModalComp["AddAccountModal Component"]
        
        AccountTablesComp --> CashAccTable["CashAccountsTable"]
        AccountTablesComp --> CreditCardTable["CreditCardsTable"]
        AccountTablesComp --> LoansTable["LoansTable"]
    end
```

Sources: [resources/js/Pages/Transactions/Index.vue:4-37](), [resources/js/Pages/Accounts/Index.vue:4-42]()

### Transactions Page

The Transactions page is structured with:

- Header with page title and action buttons (Import and Add Transaction)
- Main content area with a 2-column grid layout:
  - Transactions table (8 columns wide)
  - Filters sidebar (4 columns wide)
- Modal for adding new transactions (shown/hidden via event bus)

Sources: [resources/js/Pages/Transactions/Index.vue:4-37]()

### Accounts Page

The Accounts page features:

- Header with page title and Add Account button
- Conditional rendering based on account existence
- Main content with a responsive grid layout:
  - Net Worth component (spans full width on small screens)
  - Account tables section (3 columns on medium+ screens)
  - Account summary section (2 columns on medium+ screens)
- Conditional rendering of different account type tables
- Modal for adding new accounts

Sources: [resources/js/Pages/Accounts/Index.vue:4-42]()

## Component Communication

Components in the application communicate through several mechanisms:

1. **Props and Events**: Traditional parent-child communication
2. **Inertia Page Props**: For data from the server
3. **Event Bus System**: For communication between unrelated components

The following diagram illustrates the event bus communication pattern used throughout the application:

```mermaid
graph LR
    subgraph "Event Bus System"
        PromptBus["ff-prompt-event-bus"]
        NotifyBus["ff-notification-event-bus"]
    end
    
    subgraph "Trigger Components"
        AddTransBtn["Add Transaction Button"]
        AddAccBtn["Add Account Button"]
        AddCatBtn["Add Category Button"]
        AddInstBtn["Add Institution Button"]
    end
    
    subgraph "Modal Components"
        TransModal["AddTransactionModal"]
        AccModal["AddAccountModal"]
        CatModal["AddCategoryModal"]
        InstModal["AddInstitutionModal"]
    end
    
    AddTransBtn -->|"emit('prompt-add-transaction')"| PromptBus
    AddAccBtn -->|"emit('prompt-add-account')"| PromptBus
    AddCatBtn -->|"emit('prompt-add-category')"| PromptBus
    AddInstBtn -->|"emit('prompt-add-institution')"| PromptBus
    
    PromptBus -->|"on('prompt-add-transaction')"| TransModal
    PromptBus -->|"on('prompt-add-account')"| AccModal
    PromptBus -->|"on('prompt-add-category')"| CatModal
    PromptBus -->|"on('prompt-add-institution')"| InstModal
    
    TransModal -->|"emit('notify')"| NotifyBus
    AccModal -->|"emit('notify')"| NotifyBus
    CatModal -->|"emit('notify')"| NotifyBus
    InstModal -->|"emit('notify')"| NotifyBus
```

Sources: [resources/js/Pages/Transactions/Index.vue:53-59](), [resources/js/Pages/Accounts/Index.vue:70-74](), [resources/js/Pages/Accounts/Partials/AddAccountModal.vue:165-177]()

### Event Bus Implementation

The application uses VueUse's `useEventBus` to create two main event buses:

1. **ff-prompt-event-bus**: For triggering UI actions like showing modals
2. **ff-notification-event-bus**: For displaying notifications after actions complete

Example of emitting an event:

```javascript
const promptBus = useEventBus('ff-prompt-event-bus')
promptBus.emit('prompt-add-transaction');
```

Example of listening for an event:

```javascript
const listener = (event) => {
    if(event == 'prompt-add-account'){
        show.value = true;
    }
}
promptBus.on(listener);
```

Sources: [resources/js/Pages/Accounts/Partials/AddAccountModal.vue:168-177](), [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue:71-87](), [resources/js/Pages/Settings/Institutions/Partials/AddInstitutionModal.vue:51-65]()

## Form Handling with Inertia.js

The application uses Inertia.js for form handling, which provides a seamless way to submit forms and handle responses while maintaining the SPA experience.

### Form Definition Pattern

Forms are typically defined using Inertia's `useForm` composable:

```javascript
const form = useForm({
    name: '',
    email: '',
    password: ''
});
```

### Form Submission Pattern

Form submissions follow a consistent pattern:

```javascript
const submit = () => {
    form.post('/settings/institutions', {
        preserveScroll: true,
        onSuccess: () => {
            show.value = false;
            form.reset();
            notifyBus.emit('notify', {
                title: 'Institution Added',
                body: 'Institution has been added and is ready for use.',
                type: 'success'
            });
        }
    })
}
```

Sources: [resources/js/Pages/Auth/Register.vue:121-139](), [resources/js/Pages/Settings/Institutions/Partials/AddInstitutionModal.vue:73-86](), [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue:95-108]()

## Modal System

The application uses a consistent modal pattern for various actions:

```mermaid
graph TD
    Button["UI Button"] -->|"Click"| EventBus["Event Bus"]
    EventBus -->|"Emit Event"| Modal["Modal Component"]
    Modal -->|"Show + Initialize Data"| ModalForm["Form Inside Modal"]
    ModalForm -->|"Submit"| Backend["Backend API"]
    Backend -->|"Response"| ModalForm
    ModalForm -->|"Success"| Notification["Notification Event"]
    ModalForm -->|"Success"| CloseModal["Close Modal"]
```

### Modal Implementation

Modals follow a consistent implementation pattern:

1. Initialize with a `show` ref set to false
2. Listen to the event bus for trigger events
3. When triggered, set `show` to true and initialize form data if needed
4. Handle form submission, with success/error states
5. Close the modal and emit notification on success

Sources: [resources/js/Pages/Accounts/Partials/AddAccountModal.vue:154-229](), [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue:58-108](), [resources/js/Pages/Settings/Institutions/Partials/AddInstitutionModal.vue:40-86]()

## Reactive Data Handling

The application makes extensive use of Vue's reactivity system, particularly computed properties for derived data:

### Computed Properties Example

```javascript
const assets = computed(() => {
    return cashAccounts.value.reduce((acc, account) => {
        return parseFloat(acc) + parseFloat(account.balance);
    }, 0);
});

const liabilities = computed(() => {
    return parseFloat(creditCardTotal.value) + parseFloat(loansTotal.value);
});

const netWorth = computed(() => props.assets - props.liabilities);
```

Sources: [resources/js/Pages/Accounts/Index.vue:76-96](), [resources/js/Pages/Accounts/Partials/NetWorth.vue:8-19]()

## UI Components

The application includes numerous reusable UI components for consistent user experience:

### Input Components

- **TextInput**: Basic text input with consistent styling
- **PrefixTextInput**: Input with prefix (e.g., currency symbol)
- **SuffixTextInput**: Input with suffix (e.g., percentage sign)
- **InputLabel**: Standardized label for form fields

### Table of UI Components

| Component | Purpose | Example Usage |
|-----------|---------|---------------|
| TextInput | Basic text input field | Account name, email, descriptions |
| PrefixTextInput | Input with prefix element | Currency inputs (with $ symbol) |
| SuffixTextInput | Input with suffix element | Percentage inputs (with % symbol) |
| InputLabel | Form field label | Labels for all form inputs |
| Modal | Modal dialog container | All popup dialogs (add/edit forms) |
| InputError | Form validation error display | Error messages for form fields |

Sources: [resources/js/Components/InputLabel.vue:1-14](), [resources/js/Components/SuffixTextInput.vue:1-27](), [resources/js/Pages/Accounts/Partials/AddAccountModal.vue:155-163]()

## Styling Approach

The application uses Tailwind CSS for styling with a consistent dark theme:

- Dark backgrounds (`bg-transparent`, `border-[#333741]`)
- Light text for readability (`text-[#F5F5F6]`, `text-[#CECFD2]`)
- Consistent button styling (rounded corners, padding, colors)
- Responsive layouts using Tailwind's grid system

Sources: [resources/js/Pages/Transactions/Index.vue:4-37](), [resources/js/Pages/Accounts/Index.vue:4-42](), [resources/js/Components/InputLabel.vue:9-14]()

## Conclusion

The Financial Freedom frontend architecture employs a component-based design with Vue.js, leveraging Inertia.js for server communication while maintaining an SPA experience. The event bus system facilitates communication between unrelated components, enabling a modular and maintainable codebase. Consistent patterns for forms, modals, and UI components ensure a cohesive user experience throughout the application.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Middleware/TrustProxies.php](app/Http/Middleware/TrustProxies.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [database/seeders/DatabaseSeeder.php](database/seeders/DatabaseSeeder.php)
- [routes/api.php](routes/api.php)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Financial Freedom backend architecture, which is built on the Laravel framework. It describes the core components, their relationships, and architectural patterns that enable the system's functionality. This page focuses exclusively on server-side aspects of the application; for information about the client-side components, see [Frontend Architecture](#3.1).

## Laravel Framework Overview

Financial Freedom uses Laravel 10.x as its backbone, providing a robust foundation for the application with features like routing, middleware, ORM, and security mechanisms. The application follows Laravel's MVC (Model-View-Controller) architecture with some adaptations to support modern SPA (Single Page Application) development through Inertia.js.

```mermaid
graph TD
    Client["Client Browser"] --> |"HTTP Requests"| Web["Web Server"]
    Web --> |"PHP Execution"| Laravel["Laravel Framework"]
    
    subgraph "Laravel Application"
        Laravel --> Router["Router/Web Routes"]
        Router --> |"Dispatch"| Middleware["Middleware Stack"]
        Middleware --> Controllers["Controllers"]
        Controllers --> Models["Models (Eloquent ORM)"]
        Models <--> |"Query/Persist"| DB[(Database)]
        Controllers --> |"Return"| Inertia["Inertia.js Response"]
    end
    
    Inertia --> |"JSON + Component Name"| Client
```

Sources: `composer.json`, `routes/api.php`

## Backend Components

The Financial Freedom backend is composed of several key components that work together to provide the application's functionality:

```mermaid
graph TD
    subgraph "Backend Architecture"
        Routes["Routes"]
        Controllers["Controllers"]
        Models["Models"]
        Services["Services"]
        Middleware["Middleware"]
        Auth["Authentication"]
    end
    
    Routes --> |"map to"| Controllers
    Controllers --> |"use"| Models
    Controllers --> |"delegate to"| Services
    Models <--> Database[(Database)]
    Middleware --> |"filter"| Routes
    Auth --> |"protect"| Routes
```

Sources: `composer.json`, `app/Http/Middleware/TrustProxies.php`

## Routing System

The application's routing system is the entry point for all requests. Routes are defined in the `routes/web.php` and `routes/api.php` files, mapping URLs to controller actions.

### Web Routes

Web routes handle the main application functionality and return Inertia responses for the frontend.

```mermaid
graph LR
    subgraph "Web Routes (/routes/web.php)"
        WebRoutes["Web Routes"] --> |"/accounts/*"| AccountRoutes["Account Routes"]
        WebRoutes --> |"/transactions/*"| TransactionRoutes["Transaction Routes"]
        WebRoutes --> |"/settings/*"| SettingsRoutes["Settings Routes"]
        WebRoutes --> |"/auth/*"| AuthRoutes["Auth Routes"]
    end
    
    AccountRoutes --> AccountController["AccountController"]
    TransactionRoutes --> TransactionController["TransactionController"]
    SettingsRoutes --> SettingsController["SettingsController"]
    SettingsRoutes --> CategoryController["CategoryController"]
    SettingsRoutes --> InstitutionController["InstitutionController"]
    AuthRoutes --> AuthController["AuthController"]
```

Sources: `routes/api.php`

### API Routes

API routes (`routes/api.php`) handle AJAX requests and are protected by Laravel Sanctum authentication:

```mermaid
graph LR
    ApiRoutes["API Routes"] --> |"protected by"| SanctumMiddleware["Sanctum Middleware"]
    SanctumMiddleware --> |"/user"| UserEndpoint["User API Endpoint"]
    
    UserEndpoint --> |"returns"| UserData["Authenticated User Data"]
```

Sources: `routes/api.php`

## Controller Layer

Controllers handle the application logic, receiving requests from routes and returning responses. The application follows Laravel's resource controller convention for standard CRUD operations.

### Key Controllers

The main controllers in the Financial Freedom application include:

```mermaid
graph TD
    subgraph "Controllers"
        AccountController["AccountController"]
        TransactionController["TransactionController"]
        CategoryController["CategoryController"]
        InstitutionController["InstitutionController"]
        SettingsController["SettingsController"]
    end
    
    AccountController --> |"manages"| AccountOperations["Account Operations"]
    TransactionController --> |"manages"| TransactionOperations["Transaction Operations"]
    TransactionController --> |"uses"| AddTransactionService["AddTransactionService"]
    TransactionController --> |"uses"| ImportTransactionsService["ImportTransactionsService"]
    CategoryController --> |"manages"| CategoryOperations["Category Operations"]
    CategoryController --> |"uses"| SeedCategoriesService["SeedCategoriesService"]
    InstitutionController --> |"manages"| InstitutionOperations["Institution Operations"]
    SettingsController --> |"manages"| UserSettings["User Settings"]
```

Each controller is responsible for handling specific domain entities and operations:

| Controller | Responsibility |
|------------|----------------|
| AccountController | Manages financial accounts (cash accounts, credit cards, loans) |
| TransactionController | Handles financial transactions, including adding and importing |
| CategoryController | Manages transaction categories and their hierarchy |
| InstitutionController | Handles financial institutions that hold accounts |
| SettingsController | Manages user settings and preferences |

Sources: The backend architecture diagram in the system overview

## Model Layer

The model layer represents the application's data structures using Laravel's Eloquent ORM, which provides an object-oriented interface to the database.

### Core Models

```mermaid
graph TD
    subgraph "Models"
        User["User Model"]
        Account["Account Model"]
        Transaction["Transaction Model"]
        Category["Category Model"]
        Institution["Institution Model"]
    end
    
    User --> |"has many"| Account
    Account --> |"belongs to"| User
    Account --> |"has many"| Transaction
    Transaction --> |"belongs to"| Account
    Transaction --> |"belongs to"| Category
    Account --> |"belongs to"| Institution
    Institution --> |"has many"| Account
    User --> |"has many"| Category
    Category --> |"belongs to"| User
```

Each model represents a database table and defines relationships with other models:

| Model | Description | Key Relationships |
|-------|-------------|-------------------|
| User | Represents a user of the application | Has many Accounts, Categories |
| Account | Financial account (cash, credit card, loan) | Belongs to User, Institution; Has many Transactions |
| Transaction | Financial transaction | Belongs to Account, Category |
| Category | Transaction category | Belongs to User |
| Institution | Financial institution | Has many Accounts |

Sources: The backend architecture diagram in the system overview

## Service Layer

The service layer encapsulates complex business logic, providing a clean separation of concerns from controllers.

```mermaid
graph TD
    subgraph "Service Layer"
        AddTransactionService["AddTransactionService"]
        ImportTransactionsService["ImportTransactionsService"]
        SeedCategoriesService["SeedCategoriesService"]
    end
    
    TransactionController["TransactionController"] --> AddTransactionService
    TransactionController --> ImportTransactionsService
    CategoryController["CategoryController"] --> SeedCategoriesService
    
    AddTransactionService --> |"creates"| Transaction["Transaction Model"]
    ImportTransactionsService --> |"bulk creates"| Transaction
    SeedCategoriesService --> |"seeds default"| Category["Category Model"]
```

The service layer helps maintain clean controllers by extracting complex operations:

| Service | Responsibility |
|---------|----------------|
| AddTransactionService | Handles the logic for creating new transactions |
| ImportTransactionsService | Manages importing transactions from external sources |
| SeedCategoriesService | Provides default categories for new users |

Sources: The backend architecture diagram in the system overview

## Authentication & Authorization

Financial Freedom uses Laravel Sanctum for API authentication, providing secure token-based access to the application.

```mermaid
graph TD
    subgraph "Authentication System"
        Login["Login Request"]
        AuthController["AuthController"]
        Sanctum["Laravel Sanctum"]
        TokenStorage["Token Storage"]
        ProtectedRoutes["Protected Routes"]
    end
    
    Login --> AuthController
    AuthController --> |"authenticate"| Sanctum
    Sanctum --> |"generate token"| TokenStorage
    TokenStorage --> |"validate"| ProtectedRoutes
    ProtectedRoutes --> |"if valid token"| ProtectedResources["Protected Resources"]
```

Sanctum provides:
- Token-based API authentication
- SPA authentication through cookies
- Protection against CSRF attacks

Sources: `composer.json` (Laravel Sanctum dependency), `routes/api.php`

## Integration with Frontend

Financial Freedom uses Inertia.js to bridge the Laravel backend with the Vue.js frontend, creating a seamless SPA experience.

```mermaid
graph TD
    subgraph "Backend"
        Controller["Controller"]
        InertiaResponse["Inertia Response"]
    end
    
    subgraph "Frontend"
        VueComponents["Vue Components"]
        InertiaJS["Inertia.js Client"]
    end
    
    Controller --> |"return Inertia::render()"| InertiaResponse
    InertiaResponse --> |"JSON + Component Name"| InertiaJS
    InertiaJS --> |"renders"| VueComponents
    VueComponents --> |"Inertia.visit()"| Controller
```

This integration eliminates the need for a separate API layer, allowing controllers to directly return data along with the component name to render.

Sources: `composer.json` (Inertia.js dependency)

## Modular Architecture

Financial Freedom employs the Laravel Modules package to organize code into domain-specific modules, improving maintainability and separation of concerns.

```mermaid
graph TD
    subgraph "Modular Architecture"
        App["App Core"]
        Modules["Modules Directory"]
    end
    
    Modules --> AccountsModule["Accounts Module"]
    Modules --> TransactionsModule["Transactions Module"]
    Modules --> SettingsModule["Settings Module"]
    
    AccountsModule --> |"contains"| AccountComponents["Controllers, Models, Views"]
    TransactionsModule --> |"contains"| TransactionComponents["Controllers, Models, Views"]
    SettingsModule --> |"contains"| SettingsComponents["Controllers, Models, Views"]
    
    App --> |"loads"| Modules
```

Each module is self-contained with its own routes, controllers, models, and views, allowing for easier development and maintenance.

Sources: `composer.json` (Laravel Modules dependency)

## Data Transfer Objects

Financial Freedom uses Spatie's Laravel Data package to implement DTOs (Data Transfer Objects) for type-safe data handling between controllers and the frontend.

```mermaid
graph LR
    subgraph "Data Flow"
        Model["Eloquent Model"]
        DTO["Data Transfer Object"]
        Response["JSON Response"]
    end
    
    Model --> |"transform to"| DTO
    DTO --> |"validate & sanitize"| Response
    Response --> |"sent to frontend"| Client["Client"]
```

DTOs provide:
- Type safety
- Data validation
- Transformation capabilities
- Documentation of data structures

Sources: `composer.json` (Spatie Laravel Data dependency)

## Database Configuration

The application is configured to work with various database systems, with a focus on MySQL/MariaDB. The database configuration is handled through Laravel's standard configuration approach.

```mermaid
graph TD
    subgraph "Database Configuration"
        Config["Database Config"]
        Connection["Database Connection"]
        QueryBuilder["Query Builder"]
        Eloquent["Eloquent ORM"]
    end
    
    Config --> Connection
    Connection --> QueryBuilder
    QueryBuilder --> Eloquent
    Eloquent --> |"interacts with"| Models["Application Models"]
```

The database schema is managed through Laravel migrations, allowing for version-controlled database changes.

Sources: Database structure implied from models in the backend architecture diagram

## Middleware Stack

Laravel middleware forms a pipeline through which HTTP requests flow before reaching controllers.

```mermaid
graph LR
    Request["HTTP Request"] --> |"passes through"| Middleware["Middleware Stack"]
    
    subgraph "Middleware Stack"
        TrustProxies["TrustProxies"]
        HandleCors["HandleCors"]
        PreventRequestsDuringMaintenance["PreventRequestsDuringMaintenance"]
        ValidatePostSize["ValidatePostSize"]
        TrimStrings["TrimStrings"]
        ConvertEmptyStringsToNull["ConvertEmptyStringsToNull"]
        AuthMiddleware["Authentication"]
    end
    
    Middleware --> |"reaches"| Controller["Controller"]
```

Key middleware includes:
- TrustProxies: Trusts specified proxies for correct client information
- Authentication: Ensures the user is authenticated for protected routes

Sources: `app/Http/Middleware/TrustProxies.php`

## Error Handling

Laravel provides a robust error handling system, which Financial Freedom leverages to provide appropriate error responses.

```mermaid
graph TD
    subgraph "Error Handling"
        Exception["Exception"]
        Handler["Exception Handler"]
        Response["Error Response"]
    end
    
    Exception --> Handler
    Handler --> |"format appropriate"| Response
    Response --> |"return to"| Client["Client"]
```

The application uses Spatie's Laravel Ignition package for detailed error reporting during development.

Sources: `composer.json` (Spatie Laravel Ignition dependency)

---

# Page: Docker Infrastructure

# Docker Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.infrastructure/conf/traefik/dev/certificates/local-dev-key.pem](.infrastructure/conf/traefik/dev/certificates/local-dev-key.pem)
- [.infrastructure/conf/traefik/dev/certificates/local-dev.pem](.infrastructure/conf/traefik/dev/certificates/local-dev.pem)
- [.infrastructure/conf/traefik/dev/traefik-certs.yml](.infrastructure/conf/traefik/dev/traefik-certs.yml)
- [.infrastructure/conf/traefik/dev/traefik.yml](.infrastructure/conf/traefik/dev/traefik.yml)
- [.infrastructure/conf/traefik/prod/traefik.yml](.infrastructure/conf/traefik/prod/traefik.yml)
- [.infrastructure/volume_data/.gitignore](.infrastructure/volume_data/.gitignore)
- [Dockerfile.php](Dockerfile.php)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.gitpod.yml](docker-compose.gitpod.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



## Purpose and Scope

This document details the Docker infrastructure for the Financial Freedom application. It covers the containerization setup, service architecture, networking, volumes, and environment-specific configurations. This documentation focuses on the technical implementation details of the Docker environment rather than installation procedures. For installation instructions, refer to [Installation Guide](#2).

## Infrastructure Overview

Financial Freedom uses Docker to provide consistent development, testing, and production environments. The infrastructure consists of several containers orchestrated with Docker Compose, with Traefik as a reverse proxy for handling routing and TLS termination.

```mermaid
graph TD
    subgraph "Docker Infrastructure"
        User([User]) --> Traefik["Traefik Proxy"]
        
        Traefik --> PHP["PHP Container"]
        Traefik --> Node["Node Container"]
        Traefik --> Mailpit["Mailpit Container"]
        
        PHP --> AppCode["App Code Volume"]
        Node --> AppCode
    end
```

Sources: [docker-compose.yml](), [docker-compose.dev.yml]()

## Container Services

The application is composed of the following container services:

| Service | Base Image | Purpose | Main Configuration |
|---------|------------|---------|-------------------|
| traefik | traefik:v3.0 | Reverse proxy and SSL termination | Handles routing and TLS |
| php | serversideup/php:8.3-fpm-nginx-alpine | Main application container | Runs Laravel application |
| node | Custom Node.js container | Frontend asset building | Handles Vite for development |
| mailpit | axllent/mailpit | Email testing | Captures outgoing emails |

Sources: [docker-compose.yml:1-7](), [Dockerfile.php:7-7](), [docker-compose.dev.yml:2-75]()

### PHP Container

The PHP container is the primary application container running Laravel with PHP-FPM and Nginx. It's built using a multi-stage Dockerfile with different targets for different environments.

```mermaid
graph TD
    subgraph "PHP Container Architecture"
        Base["Base Image<br>serversideup/php:8.3-fpm-nginx-alpine"] --> Dev["Development Target"]
        Base --> CI["CI Target"]
        Base --> Release["Release Target"]
        
        Dev --> |"Mounts App Code"| DevVolume["Local Code Volume"]
        Release --> |"Contains App Code"| ReleaseCode["Embedded Code"]
    end
```

The PHP Dockerfile defines three build targets:

1. **base** - Common foundation used by all environments
2. **development** - Development environment with:
   - User ID matching configured to match host user
   - Volume mounting for live code changes
3. **ci** - Continuous Integration environment:
   - Runs as root for CI environments
   - Configures PHP-FPM pool settings
4. **release** - Production environment:
   - Copies application code into the image
   - Sets SSL mode to "mixed"

Sources: [Dockerfile.php:4-54]()

### Node Container

The Node container manages frontend assets, running Vite for development with hot reloading support.

Sources: [docker-compose.dev.yml:42-61]()

### Mailpit Container

Mailpit provides an email testing service that captures all outgoing emails during development.

Sources: [docker-compose.dev.yml:63-75]()

## Network Architecture

The Docker infrastructure uses isolated networks for different environments:

```mermaid
graph LR
    subgraph "Docker Networks"
        subgraph "Development Network"
            TraefikDev["Traefik"] --- PHPDev["PHP"]
            PHPDev --- NodeDev["Node"]
            NodeDev --- MailpitDev["Mailpit"]
        end
        
        subgraph "CI Network"
            PHPCI["PHP"] --- NodeCI["Node"]
            NodeCI --- MailpitCI["Mailpit"]
        end
    end
```

Each environment (development, CI, etc.) has its own isolated network:

- **development** - Used in local development
- **ci** - Used in continuous integration pipeline

Services within the same network can communicate with each other using service names as hostnames.

Sources: [docker-compose.dev.yml:77-78](), [docker-compose.ci.yml:29-30]()

## Environment-Specific Configurations

### Development Environment

The development environment is configured in `docker-compose.dev.yml` with these key features:

- Volume mounting for live code changes
- Traefik routing with development-specific configuration
- Self-signed TLS certificates for HTTPS
- Custom hostnames using the `.dev.test` TLD

```mermaid
graph TD
    subgraph "Development Environment"
        User([Developer]) --> |"https://financialfreedom.dev.test"| Traefik["Traefik"]
        
        Traefik --> |"Routes to PHP"| PHP["PHP Container"]
        Traefik --> |"Routes to Vite"| Node["Node Container with Vite"]
        Traefik --> |"Routes to Mailpit UI"| Mailpit["Mailpit Container"]
        
        PHP --> |"Mounts"| LocalCode["Local Code Directory"]
        Node --> |"Mounts"| LocalCode
        
        Traefik --> |"Uses"| TLSCerts["TLS Certificates<br>local-dev.pem"]
    end
```

Sources: [docker-compose.dev.yml:1-78](), [.infrastructure/conf/traefik/dev/traefik.yml:1-32]()

### CI Environment

The CI environment is configured in `docker-compose.ci.yml` with:

- Simplified container setup for automated testing
- No Traefik proxy (not needed for CI)
- Volume mounting for test execution
- Separate network isolation

Sources: [docker-compose.ci.yml:1-30]()

### Gitpod Environment

The Gitpod configuration in `docker-compose.gitpod.yml` adapts the Docker setup for cloud development:

- Uses dynamic Gitpod workspace URLs
- Configures Traefik routing for Gitpod's URL structure
- Port exposures for remote development

Sources: [docker-compose.gitpod.yml:1-38]()

## Traefik Configuration

Traefik serves as the application's reverse proxy, handling:

- HTTP/HTTPS routing
- TLS termination
- Service discovery via Docker labels
- Host-based routing

### Development Configuration

The development configuration includes:

- Automatic HTTPS redirection
- Custom entry points for web, websecure, and Vite
- Self-signed certificates for local development
- Docker provider for automatic service discovery

```mermaid
graph TD
    subgraph "Traefik Routing"
        HTTP["HTTP Port 80"] --> |"Redirect to HTTPS"| HTTPS["HTTPS Port 443"]
        HTTPS --> |"Host: financialfreedom.dev.test"| PHP["PHP Service<br>Port 8443"]
        HTTPS --> |"Host: mailpit.dev.test"| Mailpit["Mailpit Service<br>Port 8025"]
        VitePort["Vite Port 5173"] --> |"Host: vite.dev.test"| Node["Node Service<br>Port 5173"]
    end
```

Sources: [.infrastructure/conf/traefik/dev/traefik.yml:1-32](), [docker-compose.dev.yml:35-40](), [docker-compose.dev.yml:55-61]()

### Production Configuration

The production Traefik configuration offers:

- Cloudflare trusted IPs configuration
- Let's Encrypt integration for automatic TLS certificates
- HTTP challenge for certificate validation
- Production-ready logging and security settings

Sources: [.infrastructure/conf/traefik/prod/traefik.yml:1-69]()

## Volume Management

Docker volumes are used to manage persistent data and code mounting:

1. **Code Volumes**:
   - In development: Local code directory mounted into containers
   - In production: Code embedded in container image

2. **Certificate Volumes**:
   - Development: Self-signed certificates mounted from local directory
   - Production: Let's Encrypt certificates stored in persistent volume

3. **Persistent Data**:
   - Application volumes for database and user-generated content

```mermaid
graph TD
    subgraph "Volume Architecture"
        subgraph "Development"
            DevDockerSocket["Docker Socket"] --> |"Mount"| TraefikDev["Traefik Container"]
            DevCerts["Certificates Directory"] --> |"Mount"| TraefikDev
            DevCode["Local Code Directory"] --> |"Mount"| PHPDev["PHP Container"]
            DevCode --> |"Mount"| NodeDev["Node Container"]
        end
        
        subgraph "Production"
            ProdDockerSocket["Docker Socket"] --> |"Mount"| TraefikProd["Traefik Container"]
            ProdCerts["ACME Certificate Volume"] --> |"Mount"| TraefikProd
            ProdApp["App Code"] --> |"Embedded in Image"| PHPProd["PHP Container"]
        end
    end
```

Sources: [docker-compose.dev.yml:11-16](), [docker-compose.dev.yml:28-29](), [docker-compose.dev.yml:52-53](), [.infrastructure/conf/traefik/prod/traefik.yml:66-66]()

## Docker Image Build Process

### PHP Image

The PHP image build process uses multi-stage builds:

1. **Base Stage**: Common setup using serversideup/php:8.3-fpm-nginx-alpine
2. **Development Stage**: Configures user/group IDs and permissions for development
3. **CI Stage**: Sets up for CI environment with root user
4. **Release Stage**: Copies application code and optimizes for production

Sources: [Dockerfile.php:4-54]()

## Integration with CI/CD Pipeline

The Docker infrastructure is designed to integrate with CI/CD pipelines through:

- Specialized CI configuration in docker-compose.ci.yml
- GitHub Actions workflow support
- Docker Hub integration for image publishing

For more details on the CI/CD pipeline, see [CI/CD Pipeline](#4.2).

Sources: [docker-compose.ci.yml:1-30]()

## Docker Best Practices Implemented

The Financial Freedom Docker infrastructure implements several best practices:

1. **Multi-stage builds** for optimized images
2. **Environment-specific configurations** for different use cases
3. **Service isolation** through dedicated networks
4. **Consistent base images** across environments
5. **User permissions management** for security

## Troubleshooting Common Issues

### Development Environment

- **Certificate Issues**: If you encounter certificate warnings, ensure the self-signed certificates are properly generated in the `.infrastructure/conf/traefik/dev/certificates/` directory.
- **Permission Problems**: If you encounter permission issues, verify that the USER_ID and GROUP_ID environment variables are correctly set to match your host user.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/content/docs/6.community/1.contributing.md](docs/content/docs/6.community/1.contributing.md)

</details>



This page provides a comprehensive overview of the development processes and guidelines for Financial Freedom. It covers environment setup, workflow, and best practices for contributing to the project. For specific installation instructions, see [Installation Guide](#2), and for detailed architecture information, see [Architecture Overview](#3).

## Development Environment Overview

Financial Freedom is designed to provide a consistent development experience across different platforms. The project uses Docker as the foundation for all development environments, ensuring that every developer works with the same stack regardless of their local machine.

```mermaid
flowchart TD
    subgraph "Development Environments"
        Local["Local Development"] --> DockerCompose["Docker Compose Environment"]
        Cloud["Cloud Development"] --> Gitpod["Gitpod Environment"]
        
        DockerCompose --> Spin["Spin CLI Tool"]
        
        subgraph "Docker Services"
            Spin --> PHP["PHP Service (Laravel)"]
            Spin --> Node["Node Service (Frontend)"]
            Spin --> Traefik["Traefik (Reverse Proxy)"]
            Spin --> Mailpit["Mailpit (Mail Testing)"]
        end
        
        Gitpod --> GitpodWorkspace["Gitpod Workspace"]
        GitpodWorkspace --> GitpodServices["Docker Services"]
    end
```

Sources: [docs/content/docs/6.community/1.contributing.md:17-65]()

### Local Development with Docker and Spin

Financial Freedom uses a tool called [Spin](https://serversideup.net/open-source/spin/) to improve the developer experience with Docker. Spin is a lightweight bash wrapper for Docker Compose that streamlines common tasks and provides consistency across development environments.

#### Setup Process

```mermaid
flowchart TD
    Clone["Clone Repository"] --> CopyEnv["Copy .env File"]
    CopyEnv --> InstallComposer["Install PHP Dependencies"]
    InstallComposer --> InstallNode["Install Node Dependencies"]
    InstallNode --> GenerateKey["Generate App Key"]
    GenerateKey --> RunMigrations["Run Database Migrations"]
    RunMigrations --> ConfigureHosts["Configure Hosts File"]
    ConfigureHosts --> StartContainers["Start Containers"]
    StartContainers --> RunVite["Run Vite for Frontend (if needed)"]
```

Sources: [docs/content/docs/6.community/1.contributing.md:67-178]()

The local development setup involves the following steps:

1. **Docker Installation**: Docker must be installed on your machine.

2. **Spin Setup**: You can either:
   - Install Spin globally following the [official documentation](https://serversideup.net/open-source/spin/docs)
   - Use the version included with the project via Composer

3. **Repository Setup**:
   ```bash
   # Clone the repository
   git clone git@github.com:serversideup/financial-freedom.git
   
   # Navigate to the project directory
   cd financial-freedom
   
   # Copy environment file
   cp .env.example .env
   ```

4. **Installing Dependencies**:
   ```bash
   # Install PHP dependencies
   spin run php composer install
   
   # Install Node.js dependencies
   spin run node yarn install
   ```

5. **Application Setup**:
   ```bash
   # Generate Laravel application key
   spin run php php artisan key:generate
   
   # Run database migrations
   spin run php php artisan migrate
   ```

6. **Configure Hosts File**:
   Add the following entries to your hosts file:
   ```
   127.0.0.1 financialfreedom.dev.test
   127.0.0.1 mailpit.dev.test
   127.0.0.1 vite.dev.test
   ```

7. **Start the Development Environment**:
   ```bash
   spin up
   ```

8. **Frontend Development**:
   ```bash
   spin run node yarn dev
   ```

Sources: [docs/content/docs/6.community/1.contributing.md:67-178]()

## Development Workflow

The Financial Freedom development workflow follows a structured approach to ensure code quality and maintainability.

```mermaid
stateDiagram-v2
    [*] --> SetupEnvironment
    SetupEnvironment --> CreateBranch
    CreateBranch --> ImplementChanges
    ImplementChanges --> RunTests
    RunTests --> TestsFail
    RunTests --> TestsPass
    TestsFail --> ImplementChanges
    TestsPass --> CreatePR
    CreatePR --> ReviewProcess
    ReviewProcess --> ChangesRequested
    ReviewProcess --> Approved
    ChangesRequested --> ImplementChanges
    Approved --> Merged
    Merged --> [*]
```

Sources: [CONTRIBUTING.md:1-2]() [docs/content/docs/6.community/1.contributing.md:9-15]()

### Project Structure

Financial Freedom follows the standard Laravel and Vue.js project structure with some specific directories:

```mermaid
graph TD
    Root["Project Root"] --> App["app/ (PHP Backend Code)"]
    Root --> Resources["resources/ (Frontend Code)"]
    Root --> Database["database/ (Migrations & Seeds)"]
    Root --> Routes["routes/ (API & Web Routes)"]
    Root --> Tests["tests/ (PHP & JS Tests)"]
    Root --> Config["config/ (Laravel Config)"]
    Root --> Docker["docker/ (Container Configs)"]
    
    App --> Models["Models/"]
    App --> Http["Http/"]
    App --> Services["Services/"]
    
    Http --> Controllers["Controllers/"]
    Http --> Middleware["Middleware/"]
    
    Resources --> JS["js/ (Vue Components)"]
    Resources --> Views["views/ (Blade Templates)"]
    Resources --> CSS["css/ (Styling)"]
    
    JS --> Components["Components/"]
    JS --> Pages["Pages/"]
    JS --> Layouts["Layouts/"]
```

### Code Organization

The codebase follows a typical Laravel + Inertia.js + Vue.js structure:

| Directory | Purpose |
|-----------|---------|
| `app/Models/` | Database models (Account, Transaction, Category, etc.) |
| `app/Http/Controllers/` | Request handlers (AccountController, TransactionController, etc.) |
| `app/Services/` | Business logic services |
| `resources/js/Pages/` | Vue.js page components for Inertia.js |
| `resources/js/Components/` | Reusable Vue.js components |
| `resources/js/Layouts/` | Layout components for pages |
| `routes/web.php` | Web route definitions |
| `database/migrations/` | Database schema migrations |
| `tests/` | Automated tests |

## Frontend Development

The frontend of Financial Freedom is built with Vue.js and uses Inertia.js to connect with the Laravel backend. Vite is used as the build tool.

```mermaid
graph TD
    ViteEntryPoint["resources/js/app.js"]
    InertiaSetup["Inertia.js Setup"]
    VueComponents["Vue.js Components"]
    Pages["Page Components"]
    
    ViteEntryPoint --> InertiaSetup
    InertiaSetup --> CreateApp["Create Vue App"]
    CreateApp --> MountApp["Mount App to DOM"]
    
    VueComponents --> Pages
    Pages --> Layouts["Layout Components"]
    Pages --> SharedComponents["Shared Components"]
    
    subgraph "Vue Component Hierarchy"
        Layouts --> AppLayout["Authenticated Layout"]
        AppLayout --> PageContent["Page Content"]
        PageContent --> Dashboard["Dashboard"]
        PageContent --> Transactions["Transactions Page"]
        PageContent --> Accounts["Accounts Page"]
        PageContent --> Settings["Settings Page"]
    end
```

### Running Frontend Development Server

To work on the frontend, you need to run the Vite development server:

```bash
spin run node yarn dev
```

This will watch for changes in your frontend files and automatically rebuild them.

### Frontend Structure

The frontend code follows a component-based architecture with the following organization:

1. **Pages**: Located in `resources/js/Pages/`, these are the main page components rendered by Inertia.js.
2. **Layouts**: Located in `resources/js/Layouts/`, these provide the common structure for pages.
3. **Components**: Located in `resources/js/Components/`, these are reusable UI components.

## Backend Development

The backend of Financial Freedom is built with Laravel and follows the MVC pattern.

```mermaid
graph TD
    subgraph "HTTP Request Flow"
        Request["HTTP Request"] --> WebRoutes["routes/web.php"]
        WebRoutes --> Controllers["App\Http\Controllers"]
        Controllers --> Models["App\Models"]
        Models --> Database["Database"]
        Controllers --> Services["App\Services"]
        Controllers --> Response["HTTP Response"]
    end
    
    subgraph "Key Controllers"
        AccountController["AccountController"]
        TransactionController["TransactionController"]
        CategoryController["CategoryController"] 
        InstitutionController["InstitutionController"]
    end
    
    subgraph "Key Models"
        Account["Account"]
        Transaction["Transaction"]
        Category["Category"]
        Institution["Institution"]
        User["User"]
    end
```

### Database Migrations

Database schema changes are managed through Laravel migrations. To create a new migration:

```bash
spin run php php artisan make:migration create_new_table
```

To run migrations:

```bash
spin run php php artisan migrate
```

To rollback the last migration:

```bash
spin run php php artisan migrate:rollback
```

### Artisan Commands

Laravel's Artisan command-line tool provides various utilities for development:

| Command | Purpose |
|---------|---------|
| `php artisan make:controller ControllerName` | Create a new controller |
| `php artisan make:model ModelName` | Create a new model |
| `php artisan make:migration create_table_name` | Create a new migration |
| `php artisan make:seeder SeederName` | Create a new database seeder |
| `php artisan make:test TestName` | Create a new test class |

## Testing

Financial Freedom uses PHPUnit for backend testing and Jest for frontend testing.

### Running Tests

```bash
# Run PHP tests
spin run php php artisan test

# Run JavaScript tests
spin run node yarn test
```

### Writing Tests

Backend tests are located in the `tests/` directory, with feature tests in `tests/Feature/` and unit tests in `tests/Unit/`.

Frontend tests are located alongside the components they test, with a `.spec.js` or `.test.js` extension.

## Accessing the Application

Once your development environment is up and running, you can access the application at:

- Main application: https://financialfreedom.dev.test
- Mail testing: https://mailpit.dev.test

You'll need to register a new account at https://financialfreedom.dev.test/register to begin using the application.

Sources: [docs/content/docs/6.community/1.contributing.md:180-182]()

## Contributing Guidelines

Before making contributions to Financial Freedom, please note the following guidelines:

1. This project is in the early stages of development.
2. For feature requests, open a discussion first before submitting a pull request.
3. Follow the Laravel and Vue.js coding standards.
4. Ensure all tests pass before submitting a pull request.
5. Document any new features or changes.

Sources: [CONTRIBUTING.md:1-2]() [docs/content/docs/6.community/1.contributing.md:9-15]()

## Development Tools

Financial Freedom uses several tools to support development:

| Tool | Purpose |
|------|---------|
| Docker | Containerization platform for consistent development |
| Spin | CLI tool to simplify Docker Compose workflows |
| Laravel | PHP framework for the backend |
| Vue.js | JavaScript framework for the frontend |
| Inertia.js | Library to connect Laravel and Vue.js |
| Vite | Frontend build tool |
| PHPUnit | PHP testing framework |
| Mailpit | Email testing tool |
| Traefik | Reverse proxy for local development |

## Troubleshooting

Here are solutions to common development issues:

1. **Port conflicts**: If you see errors about ports being in use, make sure you've stopped other services like MAMP or XAMPP.

2. **Container issues**: If containers aren't starting properly, try:
   ```bash
   spin down
   spin up
   ```

3. **Database issues**: If you're having database problems, try refreshing the database:
   ```bash
   spin run php php artisan migrate:fresh
   ```

4. **Frontend build issues**: If the frontend isn't building correctly, try:
   ```bash
   spin run node yarn clean
   spin run node yarn install
   spin run node yarn dev
   ```

5. **Hosts file issues**: If you can't access the development URLs, make sure your hosts file is configured correctly.

For more detailed information about development environments, see [Local Development Setup](#4.1).

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitpod.Dockerfile](.gitpod.Dockerfile)
- [.gitpod.yml](.gitpod.yml)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.gitpod.yml](docker-compose.gitpod.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/content/docs/6.community/1.contributing.md](docs/content/docs/6.community/1.contributing.md)
- [vite.config.js](vite.config.js)

</details>



This document provides a comprehensive guide to setting up the Financial Freedom application for local development. The guide covers prerequisites, installation steps, development workflow, and troubleshooting tips. For cloud-based development with Gitpod, see [Gitpod Development Environment](#2.2).

## Prerequisites

Before starting, ensure you have the following software installed on your development machine:

| Software | Version | Purpose |
|----------|---------|---------|
| Docker   | Latest  | Container runtime for running all services |
| Docker Compose | Latest | Managing multi-container applications |
| Git      | Latest  | Version control for cloning the repository |
| Bash     | Latest  | Shell for running commands (built into macOS/Linux, use Git Bash for Windows) |

Sources: [docker-compose.dev.yml](), [docker-compose.yml]()

## Development Architecture

The Financial Freedom application uses a containerized development environment with multiple services:

```mermaid
graph TD
    subgraph "Financial Freedom Local Development"
        Browser["Local Browser"]
        
        subgraph "Docker Environment"
            Traefik["Traefik Reverse Proxy"]
            PHP["PHP Container"]
            Node["Node Container"]
            Mailpit["Mailpit Container"]
            DB[("SQLite Database File")]
        end
        
        Browser -->|"HTTPS (Port 443)"| Traefik
        Traefik -->|"Routes to"| PHP
        Traefik -->|"Routes to"| Node
        Traefik -->|"Routes to"| Mailpit
        PHP -->|"Uses"| DB
    end
    
    PHP -->|"Runs Laravel Application"| LaravelServices["Laravel Services"]
    Node -->|"Compiles Frontend Assets"| ViteHMR["Vite with HMR"]
    
    subgraph "Domain Mapping"
        PM1["financialfreedom.dev.test:443"] -->|"Maps to"| PHP
        PM2["vite.dev.test:5173"] -->|"Maps to"| Node
        PM3["mailpit.dev.test:443"] -->|"Maps to"| Mailpit
    end
```

Sources: [docker-compose.dev.yml](), [.env.example]()

## Setup with Spin

Financial Freedom uses a tool called Spin, which is a lightweight wrapper around Docker Compose that simplifies the development workflow for Laravel applications.

### Spin Installation

There are two ways to use Spin:

1. **Install Spin globally** (recommended):
   ```bash
   bash -c "$(curl -fsSL https://raw.githubusercontent.com/serversideup/spin/main/tools/install.sh)"
   ```

2. **Use Spin from the project** (installed via Composer):
   ```bash
   alias spin='[ -f node_modules/.bin/spin ] && bash node_modules/.bin/spin || bash vendor/bin/spin'
   ```

Sources: [docs/content/docs/6.community/1.contributing.md:28-65]()

## Step-by-Step Setup Process

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Copy .env.example to .env"]
    B --> C["Install Composer Dependencies"]
    C --> D["Install Node Dependencies"]
    D --> E["Generate Laravel App Key"]
    E --> F["Run Database Migrations"]
    F --> G["Configure Hosts File"]
    G --> H["Start Docker Services"]
    H --> I["Run Vite Development Server"]
    
    I --> J["Access Application at\nfinancialfreedom.dev.test"]
```

Sources: [docs/content/docs/6.community/1.contributing.md:67-181]()

### 1. Clone the Repository

```bash
git clone git@github.com:serversideup/financial-freedom.git
cd financial-freedom
```

### 2. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

The default configuration in `.env.example` includes:
- App settings (name, environment, URL)
- Database configuration (SQLite)
- Mail settings (Mailpit for local mail testing)
- SSL configuration

Sources: [.env.example]()

### 3. Install Dependencies

Install PHP dependencies using Spin:

```bash
spin run php composer install
```

Install Node.js dependencies:

```bash
spin run node yarn install
```

### 4. Generate Application Key

```bash
spin run php php artisan key:generate
```

### 5. Run Database Migrations

```bash
spin run php php artisan migrate
```

Sources: [docs/content/docs/6.community/1.contributing.md:93-137]()

### 6. Configure Hosts File

Add the following entries to your hosts file (`/etc/hosts` on macOS/Linux, `C:\Windows\System32\drivers\etc\hosts` on Windows):

```
127.0.0.1 financialfreedom.dev.test
127.0.0.1 mailpit.dev.test
127.0.0.1 vite.dev.test
```

Sources: [docs/content/docs/6.community/1.contributing.md:139-156](), [docker-compose.dev.yml:9-11]()

### 7. Start the Development Environment

Start all services:

```bash
spin up
```

This command starts the Docker services defined in `docker-compose.yml` and `docker-compose.dev.yml`.

Sources: [docs/content/docs/6.community/1.contributing.md:158-166](), [docker-compose.dev.yml]()

## Docker Services

The local development environment consists of the following Docker services:

| Service | Purpose | Port Mapping | Hostname |
|---------|---------|--------------|----------|
| Traefik | Reverse proxy with SSL termination | 80, 443, 5173 | N/A |
| PHP | Runs Laravel application | 8443 (internal) | financialfreedom.dev.test |
| Node | Compiles frontend assets with Vite | 5173 | vite.dev.test |
| Mailpit | Email testing tool | 8025 (internal) | mailpit.dev.test |

Sources: [docker-compose.dev.yml:1-73]()

### Traefik Configuration

Traefik handles SSL termination and routing to the appropriate services. It's configured with:
- Automatic SSL certificate generation for local development
- Routing based on hostname

Sources: [docker-compose.dev.yml:2-16]()

### PHP Service

The PHP service:
- Builds from `Dockerfile.php` using the development target
- Mounts the project directory to `/var/www/html/`
- Runs with SSL enabled
- Serves the Laravel application

Sources: [docker-compose.dev.yml:18-40]()

### Node Service

The Node service:
- Builds from `Dockerfile.node`
- Mounts the project directory to `/usr/src/app/`
- Serves frontend assets via Vite with HMR (Hot Module Replacement)

Sources: [docker-compose.dev.yml:42-61](), [vite.config.js]()

### Mailpit Service

The Mailpit service:
- Catches all emails sent by the application for testing
- Provides a web interface to view sent emails

Sources: [docker-compose.dev.yml:63-75]()

## Development Workflow

### Frontend Development

To make changes to the frontend, run the Vite development server:

```bash
spin run node yarn dev
```

This command starts Vite with hot module replacement, which automatically reloads the browser when you make changes to the frontend code.

Sources: [docs/content/docs/6.community/1.contributing.md:168-178](), [vite.config.js:10-33]()

### Backend Development

The PHP container automatically detects changes to PHP files. You don't need to restart the container when making changes to PHP code.

### Accessing the Application

After setup, you can access:
- The application at https://financialfreedom.dev.test
- The mail testing interface at https://mailpit.dev.test

To register a new account, visit https://financialfreedom.dev.test/register

Sources: [docs/content/docs/6.community/1.contributing.md:180-181](), [.env.example:8]()

## Common Development Commands

| Command | Purpose |
|---------|---------|
| `spin up` | Start all Docker services |
| `spin down` | Stop all Docker services |
| `spin run php <command>` | Run a command in the PHP container |
| `spin run node <command>` | Run a command in the Node container |
| `spin logs` | View logs from all services |
| `spin logs <service>` | View logs for a specific service |

## Troubleshooting

### Port Conflicts

If you encounter port conflicts, ensure you don't have other services running on ports 80, 443, or 5173. Common conflicting services include:
- Apache/Nginx
- MAMP/XAMPP
- Other Docker containers

### SSL Issues

If you encounter SSL certificate issues:
1. Ensure your hosts file is correctly configured
2. Try clearing your browser cache
3. Make sure Traefik is running correctly: `spin logs traefik`

### Database Issues

For database issues:
1. Ensure the SQLite database file exists
2. Check file permissions on the database file
3. Try running migrations again: `spin run php php artisan migrate:fresh`

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/action_app-publish-edge.yml](.github/workflows/action_app-publish-edge.yml)
- [.github/workflows/action_app-publish-release.yml](.github/workflows/action_app-publish-release.yml)
- [.github/workflows/action_marketing-site-preview.yml](.github/workflows/action_marketing-site-preview.yml)
- [.github/workflows/action_marketing-site-publish.yml](.github/workflows/action_marketing-site-publish.yml)
- [.github/workflows/service_docker-build-and-publish.yml](.github/workflows/service_docker-build-and-publish.yml)
- [.github/workflows/service_install-and-build-node.yml](.github/workflows/service_install-and-build-node.yml)
- [.github/workflows/service_install-and-test-php.yml](.github/workflows/service_install-and-test-php.yml)
- [Dockerfile.node](Dockerfile.node)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Financial Freedom application. It covers the automated processes that build, test, and deploy the application when code changes are made. For information about setting up a local development environment, see [Local Development Setup](#4.1).

## Pipeline Overview

Financial Freedom uses GitHub Actions for its CI/CD pipeline, which automates testing, building, and deploying the application. The pipeline is built with a modular approach using reusable workflow components that are combined for different deployment scenarios.

```mermaid
flowchart TD
    subgraph "Triggers"
        push["Push to main branch"] --> edge
        schedule["Weekly schedule\n(Monday 8 AM)"] --> edge
        release["Release published"] --> rel
        manual["Manual trigger\n(workflow_dispatch)"] --> edge
        manual --> rel
    end

    subgraph "Workflows"
        edge["Edge Image Workflow\n(action_app-publish-edge.yml)"]
        rel["Release Image Workflow\n(action_app-publish-release.yml)"]
    end

    subgraph "Build Process"
        php["PHP Build & Test\n(service_install-and-test-php.yml)"]
        node["Node.js Build\n(service_install-and-build-node.yml)"]
        docker["Docker Build & Publish\n(service_docker-build-and-publish.yml)"]
    end

    subgraph "Artifacts"
        edge_img["Edge Image\n(serversideup/financial-freedom:edge)"]
        latest_img["Latest Image\n(serversideup/financial-freedom:latest)"]
        version_img["Version Image\n(serversideup/financial-freedom:X.Y.Z)"]
    end

    edge --> docker
    rel --> docker
    
    docker --> php
    php --> node
    node --> build["Build Docker Image"]
    
    build --> push_img["Push to Docker Hub"]
    
    push_img --> edge_img
    push_img --> latest_img
    push_img --> version_img
```

Sources:
- [.github/workflows/action_app-publish-edge.yml:1-35]()
- [.github/workflows/action_app-publish-release.yml:1-13]()
- [.github/workflows/service_docker-build-and-publish.yml:1-68]()

## Workflow Components

The CI/CD pipeline is composed of several reusable workflow components that handle specific aspects of the build process:

### 1. PHP Build and Test

This workflow component installs PHP dependencies and would normally run tests (though the test execution is currently commented out in the workflow file).

```mermaid
flowchart TD
    start["Start PHP Build & Test"] --> restore["Restore composer cache"]
    
    restore --> cache_hit{"Cache hit?"}
    
    cache_hit -- "Yes" --> finish["Finish PHP process"]
    cache_hit -- "No" --> list["List composer packages"]
    
    list --> install["Install composer dependencies"]
    install --> save["Save composer cache"]
    
    save --> finish
```

Sources:
- [.github/workflows/service_install-and-test-php.yml:1-76]()

### 2. Node.js Build

This workflow component installs Node.js dependencies and builds the frontend assets.

```mermaid
flowchart TD
    start["Start Node.js Build"] --> restore_composer["Restore composer cache"]
    
    restore_composer --> composer_check{"Composer cache\navailable?"}
    composer_check -- "No" --> fail["Fail build"]
    
    composer_check -- "Yes" --> restore_node["Restore node_modules cache"]
    
    restore_node --> node_check{"node_modules\ncache hit?"}
    
    node_check -- "Yes" --> build["Run yarn build"]
    node_check -- "No" --> install["Run yarn install"]
    
    install --> build
    build --> save_node["Save node_modules cache"]
    
    save_node --> save_build["Save public/build cache"]
    
    save_build --> finish["Finish Node.js process"]
```

Sources:
- [.github/workflows/service_install-and-build-node.yml:1-65]()

### 3. Docker Build and Publish

This workflow component builds and publishes Docker images to Docker Hub.

```mermaid
flowchart TD
    start["Start Docker Build & Publish"] 
    --> deps["Run PHP Build & Test\nRun Node.js Build"]
    
    deps --> restore_composer["Restore composer cache"]
    restore_composer --> restore_build["Restore public/build cache"]
    
    restore_build --> build["Build Docker Image\n(using serversideup/github-action-docker-build)"]
    
    build --> push["Push to Docker Hub\n(serversideup/financial-freedom)"]
    
    push --> finish["Finish Docker process"]
```

Sources:
- [.github/workflows/service_docker-build-and-publish.yml:17-68]()

## Workflow Triggers and Image Types

The CI/CD pipeline produces two main types of Docker images:

### 1. Edge Image

The edge image is built from the latest code in the `main` branch and is tagged as `serversideup/financial-freedom:edge`.

Triggers:
- Push to the `main` branch (excluding changes to only the `docs` directory)
- Weekly schedule (Monday at 8 AM)
- Manual trigger via GitHub Actions UI

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GitHub as GitHub Repository
    participant Edge as Edge Workflow
    participant DockerHub as Docker Hub
    
    Dev->>GitHub: Push to main branch
    Note over GitHub: Weekly schedule or manual trigger
    
    GitHub->>Edge: Trigger edge workflow
    
    Edge->>Edge: Build & test PHP
    Edge->>Edge: Build Node.js assets
    Edge->>Edge: Build Docker image
    
    Edge->>DockerHub: Push edge image
    Edge->>DockerHub: Update README
```

Sources:
- [.github/workflows/action_app-publish-edge.yml:1-35]()

### 2. Release Image

Release images are built when a new release is published on GitHub. They are tagged as:
- `serversideup/financial-freedom:latest`
- `serversideup/financial-freedom:X.Y.Z` (where X.Y.Z is the release version)

Triggers:
- Release publication on GitHub
- Manual trigger via GitHub Actions UI

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GitHub as GitHub Repository
    participant Release as Release Workflow
    participant DockerHub as Docker Hub
    
    Dev->>GitHub: Create release
    Note over GitHub: Or manual trigger
    
    GitHub->>Release: Trigger release workflow
    
    Release->>Release: Build & test PHP
    Release->>Release: Build Node.js assets
    Release->>Release: Build Docker image
    
    Release->>DockerHub: Push latest image
    Release->>DockerHub: Push version-tagged image
```

Sources:
- [.github/workflows/action_app-publish-release.yml:1-13]()

## Caching Strategy

The pipeline uses GitHub Actions' caching mechanism extensively to speed up builds:

1. **Composer cache** - Caches PHP dependencies to avoid reinstalling them on every run
2. **Node modules cache** - Caches Node.js dependencies
3. **Public/build cache** - Caches the compiled frontend assets

This caching strategy significantly reduces build times by only installing or building what has changed.

| Cache Type | Cache Key Pattern | Restored In |
|------------|-------------------|-------------|
| Composer vendor | `${{ runner.os }}-composer-vendor-${{ hashFiles('composer.lock') }}` | PHP Build & Test, Node.js Build, Docker Build |
| Node modules | `${{ runner.os }}-node-modules-${{ hashFiles('yarn.lock') }}` | Node.js Build |
| Public build | `${{ runner.os }}-public-build-${{ github.sha }}` | Docker Build |

Sources:
- [.github/workflows/service_install-and-test-php.yml:13-64]()
- [.github/workflows/service_install-and-build-node.yml:13-65]()
- [.github/workflows/service_docker-build-and-publish.yml:36-58]()

## Multi-Architecture Support

Financial Freedom Docker images are built for multiple platforms to ensure compatibility with different systems:

```mermaid
flowchart TD
    build["Docker Build Process"] --> platforms

    subgraph "platforms"
        amd64["linux/amd64\n(Standard x86_64)"]
        arm7["linux/arm/v7\n(32-bit ARM)"]
        arm64["linux/arm64/v8\n(64-bit ARM)"]
    end
    
    platforms --> push["Push to Docker Hub"]
```

By default, the pipeline builds images for:
- `linux/amd64` - Standard x86_64 processors (most desktop/server computers)
- `linux/arm/v7` - 32-bit ARM processors (some Raspberry Pi models)
- `linux/arm64/v8` - 64-bit ARM processors (newer Raspberry Pi, M1/M2 Macs)

This makes the application deployable on a wide range of devices, from small home servers to cloud instances.

Sources:
- [.github/workflows/service_docker-build-and-publish.yml:4-6]()

## Docker Image Configuration

The Docker image used for deployment is built from `Dockerfile.php` with a target stage of `release`. This configuration ensures that only the necessary components for running the application in production are included, keeping the image size minimal.

The build process also updates the Docker Hub repository description, ensuring that users who find the image on Docker Hub have access to the latest information about the application.

Sources:
- [.github/workflows/action_app-publish-edge.yml:16-18]()
- [.github/workflows/action_app-publish-release.yml:11-12]()
- [.github/workflows/action_app-publish-edge.yml:20-35]()

## Conclusion

The CI/CD pipeline for Financial Freedom automates the process of testing, building, and deploying the application, ensuring that new code changes are properly validated before being made available to users. The use of Docker enables easy deployment in various environments, while the multi-architecture support ensures compatibility with a wide range of devices.

For more information about contributing to the project, including the pull request process that triggers parts of this pipeline, see [Contributing Guidelines](#4.3).

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/content/docs/6.community/1.contributing.md](docs/content/docs/6.community/1.contributing.md)

</details>



This guide outlines how to contribute to the Financial Freedom project, including setting up your development environment, our code standards, and the pull request process. For information about the CI/CD pipeline, see [CI/CD Pipeline](#4.2). For local development setup details, see [Local Development Setup](#4.1).

## Project Status and Feature Requests

Financial Freedom is in the early stages of development. Before opening a pull request, we encourage you to open a discussion to explain the change you wish to make. This helps ensure your contribution aligns with the project's roadmap and avoids duplicated efforts.

```mermaid
flowchart TD
    idea["New Feature Idea"]
    discussion["Open GitHub Discussion"]
    approval["Community Feedback & Approval"]
    implement["Implement Feature"]
    pr["Submit Pull Request"]
    
    idea --> discussion
    discussion --> approval
    approval --> implement
    implement --> pr
```

Sources: [docs/content/docs/6.community/1.contributing.md:13-14]()

## Development Environment Requirements

Financial Freedom uses Docker for its entire development stack, which simplifies environment setup across platforms.

```mermaid
flowchart TD
    requirements["Requirements"]
    docker["Docker"]
    git["Git"]
    composer["Composer"]
    spin["Spin CLI Tool"]
    
    requirements --> docker
    requirements --> git
    requirements --> composer
    requirements --> spin
    
    subgraph "Optional Tools"
        direct["Direct Spin Installation"]
        alias["Spin as Composer Alias"]
    end
    
    spin --> direct
    spin --> alias
```

Key points about the development environment:

- Docker is used to run the entire stack - no local services required
- All local services like MAMP or XAMPP should be shut down to avoid port conflicts
- Docker Overrides are used to apply environment-specific configurations
- Spin CLI tool is recommended to improve the development experience

Sources: [docs/content/docs/6.community/1.contributing.md:17-24]()

## Setting Up Spin CLI

Spin is a lightweight bash wrapper for Docker Compose that improves the development experience for Laravel developers on macOS, Windows, and Linux.

### Option 1: Install Spin globally (recommended)

Follow the instructions at the Spin documentation site to install Docker and Spin globally.

### Option 2: Use Spin through Composer

If you prefer not to install Spin globally, you can use it through Composer:

```sh
bash vendor/bin/spin
```

Or create an alias to simplify the command:

```sh
alias spin='[ -f node_modules/.bin/spin ] && bash node_modules/.bin/spin || bash vendor/bin/spin'
```

Add this alias to your `~/.bash_profile` or `~/.zshrc` file and reload your terminal.

Sources: [docs/content/docs/6.community/1.contributing.md:27-65]()

## Local Development Setup Process

The following diagram illustrates the process of setting up Financial Freedom for local development:

```mermaid
flowchart TD
    clone["Clone Repository"] --> env["Copy .env.example to .env"]
    env --> composer["Install Composer Dependencies"]
    composer --> node["Install Node Dependencies"]
    node --> key["Generate Laravel App Key"]
    key --> migrations["Run Database Migrations"]
    migrations --> hosts["Configure Hosts File"]
    hosts --> up["Bring Containers Up"]
    up --> frontend["Start Frontend Development Process (if needed)"]
    
    subgraph "Commands"
        cmdClone["git clone git@github.com:serversideup/financial-freedom.git"]
        cmdEnv["cp .env.example .env"]
        cmdComposer["spin run php composer install"]
        cmdNode["spin run node yarn install"]
        cmdKey["spin run php php artisan key:generate"]
        cmdMigrations["spin run php php artisan migrate"]
        cmdUp["spin up"]
        cmdFrontend["spin run node yarn dev"]
    end
    
    clone --- cmdClone
    env --- cmdEnv
    composer --- cmdComposer
    node --- cmdNode
    key --- cmdKey
    migrations --- cmdMigrations
    up --- cmdUp
    frontend --- cmdFrontend
```

Follow these steps to set up your local development environment:

1. **Clone the repository:**
   ```sh
   git clone git@github.com:serversideup/financial-freedom.git
   ```

2. **Copy the example environment file:**
   ```sh
   cp .env.example .env
   ```

3. **Install Composer dependencies:**
   ```sh
   spin run php composer install
   ```

4. **Install Node dependencies:**
   ```sh
   spin run node yarn install
   ```

5. **Generate a Laravel application key:**
   ```sh
   spin run php php artisan key:generate
   ```

6. **Run database migrations:**
   ```sh
   spin run php php artisan migrate
   ```

7. **Configure your hosts file:**
   Add the following entries to your hosts file:
   ```
   127.0.0.1 financialfreedom.dev.test
   127.0.0.1 mailpit.dev.test
   127.0.0.1 vite.dev.test
   ```

8. **Start the Docker containers:**
   ```sh
   spin up
   ```

9. **For frontend development:**
   ```sh
   spin run node yarn dev
   ```

10. **Access the application:**
    Visit https://financialfreedom.dev.test/register to register an account.

Sources: [docs/content/docs/6.community/1.contributing.md:67-181]()

## Development Architecture

The following diagram shows the key components of Financial Freedom's architecture that contributors need to understand:

```mermaid
graph TD
    subgraph "Frontend Components"
        vueComponents["Vue.js Components"]
        inertia["Inertia.js"]
        vite["Vite Build System"]
    end
    
    subgraph "Backend Components"
        routes["Laravel Routes"]
        controllers["Controllers"]
        models["Models"]
        services["Services"]
        migrations["Migrations"]
    end
    
    subgraph "Infrastructure"
        docker["Docker Containers"]
        docker --> php["PHP Container"]
        docker --> node["Node Container"]
        docker --> mailpit["Mailpit Container"]
        traefik["Traefik"]
    end
    
    vueComponents --> inertia
    inertia <--> routes
    routes --> controllers
    controllers --> models
    controllers --> services
    models <--> migrations
    vueComponents <--> vite
```

When contributing to Financial Freedom, you'll typically work with these components:

- **Frontend**: Vue.js components and Inertia.js for seamless SPA experience
- **Backend**: Laravel routes, controllers, models, and services
- **Infrastructure**: Docker containers managed by Spin

Sources: [docs/content/docs/6.community/1.contributing.md:13-181]()

## Code Standards and Best Practices

When contributing to Financial Freedom, please adhere to the following standards:

| Component | Standards |
|-----------|-----------|
| PHP/Laravel | Follow PSR-1, PSR-2, and PSR-4 standards. Use Laravel best practices for controllers, models, and services. |
| JavaScript/Vue | Follow Vue.js style guide. Use composition API for components. |
| CSS | Use Tailwind CSS utility classes. Avoid custom CSS unless necessary. |
| Documentation | Document all public methods and complex logic. Keep documentation up to date with code changes. |
| Tests | Write tests for new features and bug fixes. Ensure existing tests pass. |

## Pull Request Process

1. **Fork the repository** and create a feature branch with a descriptive name.
2. **Ensure that your code passes all tests** and linting rules.
3. **Update documentation** to reflect any changes you've made.
4. **Submit a pull request** with a clear description of the changes and any relevant issue numbers.
5. **Address any feedback** from maintainers during the review process.

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub
    participant Maintainer
    
    Contributor->>GitHub: Fork Repository
    Contributor->>Contributor: Create Branch
    Contributor->>Contributor: Make Changes
    Contributor->>Contributor: Run Tests Locally
    Contributor->>GitHub: Push Changes & Open PR
    GitHub->>GitHub: Run Automated Tests
    GitHub-->>Maintainer: Notification of New PR
    Maintainer->>GitHub: Review Code
    Maintainer-->>Contributor: Request Changes (if needed)
    Contributor->>GitHub: Address Feedback
    Maintainer->>GitHub: Approve PR
    GitHub->>GitHub: Merge PR
```

## Getting Help

If you need assistance during the contribution process, you can:

- Open an issue in the GitHub repository
- Join the community discussions
- Refer to the existing documentation in the `/docs` directory

Remember that Financial Freedom is an open-source project, and all contributions are valued.

---

# Page: Core Features

# Core Features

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
- [app/Providers/AuthServiceProvider.php](app/Providers/AuthServiceProvider.php)
- [resources/js/Pages/Accounts/Index.vue](resources/js/Pages/Accounts/Index.vue)
- [resources/js/Pages/Accounts/Partials/AccountSummary.vue](resources/js/Pages/Accounts/Partials/AccountSummary.vue)
- [resources/js/Pages/Accounts/Partials/NetWorth.vue](resources/js/Pages/Accounts/Partials/NetWorth.vue)
- [resources/js/Pages/Transactions/Index.vue](resources/js/Pages/Transactions/Index.vue)

</details>



This page provides an overview of the main features and functionality of Financial Freedom, the open-source personal finance management application. It documents the key capabilities that allow users to track their finances, manage accounts, record transactions, and gain financial insights.

For installation instructions, see [Installation Guide](#2), and for technical architecture details, see [Architecture Overview](#3).

## Feature Overview

Financial Freedom offers a comprehensive set of features for personal finance management, designed to give users complete control over their financial data while maintaining privacy and flexibility.

```mermaid
graph TD
    subgraph "Core Features"
        AM["Account Management"]
        TS["Transaction System"]
        CR["Categories & Rules"]
        RE["Reporting & Analysis"]
    end

    AM --> |"contains"| AA["Account Types"]
    AA --> |"includes"| CA["Cash Accounts"]
    AA --> |"includes"| CC["Credit Cards"]
    AA --> |"includes"| LA["Loans"]

    TS --> |"enables"| TT["Transaction Tracking"]
    TS --> |"supports"| TI["Transaction Import"]

    CR --> |"allows"| TC["Transaction Categorization"]
    CR --> |"supports"| TA["Transaction Tags"]

    RE --> |"calculates"| NW["Net Worth"]
    RE --> |"shows"| AS["Account Summary"]

    TT --> CR
    AM --> NW
    AM --> AS
```

Sources: [README.md:28-36](), [resources/js/Pages/Accounts/Index.vue](), [resources/js/Pages/Transactions/Index.vue]()

## Account Management

Financial Freedom supports multiple account types to give users a complete view of their financial situation. Each account type has its own specialized attributes and display format.

### Account Types

The system supports three primary account types:

| Account Type | Description | Balance Type | Key Properties |
|-------------|-------------|--------------|----------------|
| Cash Accounts | Regular bank accounts, savings, investments | Asset | Balance, institution |
| Credit Cards | Credit card accounts | Liability | Balance, credit limit, institution |
| Loans | Mortgages, personal loans, etc. | Liability | Remaining balance, interest rate, payment schedule |

Accounts are categorized as either assets (positive contribution to net worth) or liabilities (negative contribution to net worth).

```mermaid
classDiagram
    class Account {
        id
        name
        type
        balance
        currency
        institution_id
        created_at
        updated_at
    }
    
    class CashAccount {
        account_number
        routing_number
    }
    
    class CreditCard {
        last_four
        credit_limit
        due_date
    }
    
    class Loan {
        interest_rate
        term_months
        remaining_balance
        monthly_payment
    }
    
    Account <|-- CashAccount
    Account <|-- CreditCard
    Account <|-- Loan
```

Sources: [resources/js/Pages/Accounts/Index.vue:24-29](), [resources/js/Pages/Accounts/Partials/CashAccountsTable.vue](), [resources/js/Pages/Accounts/Partials/CreditCardsTable.vue](), [resources/js/Pages/Accounts/Partials/LoansTable.vue]()

### Account Creation and Management

Users can add new accounts through an intuitive interface that adapts based on the selected account type. The account creation process involves:

1. Selecting the account type
2. Entering basic account information (name, institution)
3. Providing account-specific details (balance, credit limit, etc.)
4. Adding the account to the system

```mermaid
sequenceDiagram
    participant User
    participant UI as "Account Interface"
    participant Modal as "AddAccountModal"
    participant Controller as "AccountController"
    participant DB as "Database"
    
    User->>UI: Click "Add Account"
    UI->>Modal: Open modal with event bus
    Note right of UI: promptBus.emit('prompt-add-account')
    User->>Modal: Enter account details
    Modal->>Controller: Submit account data
    Controller->>DB: Store new account
    DB-->>Controller: Confirm storage
    Controller-->>UI: Return updated account list
    UI-->>User: Display updated accounts
```

Sources: [resources/js/Pages/Accounts/Index.vue:67-74](), [resources/js/Pages/Accounts/Partials/AddAccountModal.vue]()

## Transaction System

The transaction system is the central feature for tracking financial activity across accounts. It allows users to record, categorize, and analyze their spending and income.

### Transaction Management

Users can view transactions in a tabular format with filtering options. The transaction interface provides:

1. A comprehensive list view of transactions
2. Filtering by date, account, category, and amount
3. Adding new transactions manually
4. Importing transactions from external sources

```mermaid
graph TD
    subgraph "Transaction System Components"
        TI["Transaction Interface"]
        TT["TransactionsTable"]
        F["Filters"]
        ATM["AddTransactionModal"]
        ITI["Import Transactions Interface"]
    end
    
    TI --> TT
    TI --> F
    TI --> ATM
    TI --> ITI
    
    TT --> |"displays"| TR["Transaction Records"]
    F --> |"filters"| TR
    ATM --> |"creates"| TR
    ITI --> |"imports"| TR
    
    TR --> |"stored in"| DB[(Database)]
```

Sources: [resources/js/Pages/Transactions/Index.vue:1-38](), [resources/js/Pages/Transactions/Partials/TransactionsTable.vue](), [resources/js/Pages/Transactions/Partials/Filters.vue](), [resources/js/Pages/Transactions/Partials/AddTransactionModal.vue]()

### Transaction Creation

The application provides a modal interface for adding new transactions with these key features:

- Selection of account
- Transaction date picker
- Amount input with automatic detection of expense or income
- Category assignment
- Description field
- Optional tagging for more detailed categorization

```mermaid
sequenceDiagram
    participant User
    participant TI as "Transaction Interface"
    participant Modal as "AddTransactionModal"
    participant Controller as "TransactionController"
    participant DB as "Database"
    
    User->>TI: Click "Add Transaction"
    TI->>Modal: Open modal with event bus
    Note right of TI: promptBus.emit('prompt-add-transaction')
    User->>Modal: Enter transaction details
    Modal->>Controller: Submit transaction data
    Controller->>DB: Store new transaction
    DB-->>Controller: Confirm storage
    Controller-->>TI: Return updated transaction list
    TI-->>User: Display updated transactions
```

Sources: [resources/js/Pages/Transactions/Index.vue:56-59](), [resources/js/Pages/Transactions/Partials/AddTransactionModal.vue]()

### Transaction Import

Financial Freedom allows users to import transactions from external sources, supporting various file formats. The import process involves:

1. Uploading transaction data files
2. Mapping fields from the file to the application's data structure
3. Reviewing and confirming transactions before import
4. Managing duplicates automatically

This functionality makes it easier to maintain a complete financial record without manual data entry.

Sources: [resources/js/Pages/Transactions/Index.vue:8-16]()

## Categories and Rules

The categorization system helps users organize their financial data for better analysis and understanding of spending patterns.

### Transaction Categories

Categories allow transactions to be grouped by purpose. The application includes:

- Default category set covering common expense and income types
- Ability to create custom categories
- Hierarchical category structure (main categories and subcategories)
- Color-coding for visual identification

```mermaid
graph TD
    subgraph "Category System"
        MC["Main Categories"]
        SC["Subcategories"]
        T["Transactions"]
    end
    
    MC --> |"contains"| SC
    SC --> |"applied to"| T
    
    MC --> |"examples"| E1["Housing"]
    MC --> |"examples"| E2["Food"]
    MC --> |"examples"| E3["Transportation"]
    MC --> |"examples"| E4["Income"]
    
    E1 --> |"contains"| S1["Rent"]
    E1 --> |"contains"| S2["Utilities"]
    E2 --> |"contains"| S3["Groceries"]
    E2 --> |"contains"| S4["Dining Out"]
```

### Tagging System

Beyond primary categorization, Financial Freedom includes a tagging system for more granular organization:

- Multiple tags per transaction
- Tag-based filtering and reporting
- Custom tag creation
- Ability to create transaction splits with different tags

Tags provide a flexible way to track spending across categories, such as separating business expenses from personal ones, or tracking project-specific costs.

Sources: [.github/images/tagging.png](), [resources/js/Pages/Transactions/Partials/AddTransactionModal.vue]()

## Financial Analysis and Reporting

Financial Freedom provides tools for analyzing financial data and generating insights.

### Net Worth Calculation

The application automatically calculates net worth based on all accounts:

```mermaid
graph LR
    subgraph "Net Worth Calculation"
        A["Assets"] --> |"sum of"| CA["Cash Accounts"]
        L["Liabilities"] --> |"sum of"| CC["Credit Cards"]
        L --> |"sum of"| LO["Loans"]
        NW["Net Worth"] --> |"equals"| D["Assets - Liabilities"]
    end
```

The Net Worth component displays a snapshot of the user's financial health by subtracting total liabilities from total assets.

Sources: [resources/js/Pages/Accounts/Partials/NetWorth.vue:1-20](), [resources/js/Pages/Accounts/Index.vue:76-96]()

### Account Summary

The Account Summary provides a consolidated view of financial information:

- Total assets across all cash accounts
- Total liabilities combining credit cards and loans
- Breakdown of accounts by type
- Currency formatting according to user preferences

```mermaid
sequenceDiagram
    participant A as "Accounts Page"
    participant NW as "NetWorth Component"
    participant AS as "AccountSummary Component"
    participant CA as "CashAccountsTable"
    participant CC as "CreditCardsTable"
    participant L as "LoansTable"
    
    A->>A: Compute assets/liabilities
    A->>NW: Pass assets/liabilities
    A->>AS: Pass assets/liabilities
    A->>CA: Render cash accounts
    A->>CC: Render credit cards
    A->>L: Render loans
    
    NW-->>A: Display net worth
    AS-->>A: Display summary
```

Sources: [resources/js/Pages/Accounts/Partials/AccountSummary.vue:1-29](), [resources/js/Pages/Accounts/Index.vue:33-36]()

## Global Currency Support

Financial Freedom supports multiple currencies throughout the application:

- Account balances in various currencies
- Transaction recording in the native currency of the account
- Automatic currency formatting based on locale
- Currency conversion for consolidated reporting

This global currency support allows users to manage accounts across different countries and financial systems while maintaining a unified view of their finances.

Sources: [.github/images/global.png](), [resources/js/Composables/useFormatters.js]()

## Self-Hosting and Privacy

As a privacy-focused application, Financial Freedom is designed to be self-hosted, giving users full control over their financial data:

- Docker-based deployment for easy self-hosting
- No external data sharing or third-party tracking
- Complete data ownership and privacy
- Ability to run on a local network without internet access

This focus on privacy and self-hosting distinguishes Financial Freedom from commercial alternatives that might share or use financial data for other purposes.

Sources: [.github/images/self-host.png](), [README.md:15-16]()

---

# Page: Accounts Management

# Accounts Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Providers/AuthServiceProvider.php](app/Providers/AuthServiceProvider.php)
- [resources/js/Pages/Accounts/Index.vue](resources/js/Pages/Accounts/Index.vue)
- [resources/js/Pages/Accounts/Partials/AccountSummary.vue](resources/js/Pages/Accounts/Partials/AccountSummary.vue)
- [resources/js/Pages/Accounts/Partials/NetWorth.vue](resources/js/Pages/Accounts/Partials/NetWorth.vue)
- [resources/js/Pages/Cash/Show.vue](resources/js/Pages/Cash/Show.vue)
- [resources/js/Pages/CreditCards/Show.vue](resources/js/Pages/CreditCards/Show.vue)
- [resources/js/Pages/Loans/Show.vue](resources/js/Pages/Loans/Show.vue)

</details>



## Purpose and Scope

This document describes the accounts management system in Financial Freedom, a core component that allows users to track their various financial accounts. The accounts system forms the foundation of the application by organizing a user's finances into different account types, calculating financial metrics like net worth, and providing a structured way to store and categorize transactions. For information about tracking transactions within these accounts, see [Transactions System](#5.2).

## Account Types and Structure

Financial Freedom organizes accounts into three primary types, each serving different financial purposes:

```mermaid
graph TD
    subgraph "Account Types"
        User(["User"]) --> Accounts["Accounts"]
        Accounts --> CashAccounts["Cash Accounts"]
        Accounts --> CreditCards["Credit Cards"]
        Accounts --> Loans["Loans"]
    end

    subgraph "Financial Classification"
        CashAccounts --> Assets["Assets"]
        CreditCards --> Liabilities["Liabilities"]
        Loans --> Liabilities
        Assets --> NetWorth["Net Worth Calculation"]
        Liabilities --> NetWorth
    end
```

### Cash Accounts
Cash accounts represent accounts with positive balances that contribute to a user's assets, such as:
- Checking accounts
- Savings accounts
- Money market accounts
- Investment accounts

### Credit Cards
Credit card accounts track credit card balances, which are considered liabilities in the system.

### Loans
Loan accounts track various types of loans, such as:
- Mortgages
- Car loans
- Student loans
- Personal loans

Sources: [resources/js/Pages/Accounts/Index.vue:65-67]()

## User Interface Components

The accounts management interface consists of several Vue.js components organized hierarchically:

```mermaid
graph TD
    subgraph "Accounts UI Structure"
        A["Index.vue"] --> B["NetWorth.vue"]
        A --> C["Account Components"]
        A --> D["AccountSummary.vue"]
        A --> E["AddAccountModal.vue"]
        
        C --> F["CashAccountsTable.vue"]
        C --> G["CreditCardsTable.vue"]
        C --> H["LoansTable.vue"]
        
        F --> I["Cash Account Details"]
        G --> J["Credit Card Details"]
        H --> K["Loan Details"]
    end
```

### Main Accounts Page
The main accounts page (`Index.vue`) serves as the central hub for viewing and managing all accounts. It displays:
- Net worth calculation
- List of accounts by type
- Account summary with assets and liabilities
- Option to add new accounts

Sources: [resources/js/Pages/Accounts/Index.vue:1-43]()

### Net Worth Component
The Net Worth component calculates and displays the user's overall financial position by subtracting liabilities from assets:

```
Net Worth = Total Assets - Total Liabilities
```

Sources: [resources/js/Pages/Accounts/Partials/NetWorth.vue:1-20]()

### Account Summary Component
The Account Summary component provides a breakdown of total assets and liabilities, offering users a quick overview of their financial standing.

Sources: [resources/js/Pages/Accounts/Partials/AccountSummary.vue:1-30]()

### Account Type Tables
The system displays accounts organized by type in dedicated table components:
- CashAccountsTable - For displaying all cash accounts
- CreditCardsTable - For displaying all credit cards
- LoansTable - For displaying all loans

Sources: [resources/js/Pages/Accounts/Index.vue:23-30]()

## Account Data Calculations

The system performs several key calculations to derive financial metrics:

```mermaid
flowchart TD
    A["Calculate Assets"] --> D["Sum all Cash Account Balances"]
    B["Calculate Liabilities"] --> E["Sum Credit Card Balances"]
    B --> F["Sum Loan Remaining Balances"]
    E --> G["Total Credit Card Debt"]
    F --> H["Total Loan Debt"]
    G --> I["Combined Total Liabilities"]
    H --> I
    D --> J["Net Worth Calculation"]
    I --> J
    J --> K["Net Worth = Assets - Liabilities"]
```

### Assets Calculation
Assets are calculated by summing the balances of all cash accounts:

```javascript
assets = cashAccounts.reduce((acc, account) => {
  return parseFloat(acc) + parseFloat(account.balance);
}, 0);
```

Sources: [resources/js/Pages/Accounts/Index.vue:76-80]()

### Liabilities Calculation
Liabilities are calculated by summing the balances of credit cards and loans:

```javascript
creditCardTotal = creditCards.reduce((acc, account) => {
  return parseFloat(acc) + parseFloat(account.balance);
}, 0);

loansTotal = loans.reduce((acc, account) => {
  return parseFloat(acc) + parseFloat(account.remaining_balance);
}, 0);

liabilities = parseFloat(creditCardTotal) + parseFloat(loansTotal);
```

Sources: [resources/js/Pages/Accounts/Index.vue:82-96]()

## Account Operations

### Adding Accounts
The system provides a modal interface for adding new accounts, accessible from the main accounts page:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Accounts Page (Index.vue)" as AP
    participant "Event Bus" as EB
    participant "AddAccountModal" as AM
    
    U->>AP: Click "Add Account"
    AP->>EB: Emit "prompt-add-account" event
    EB->>AM: Trigger modal display
    U->>AM: Enter account details
    AM->>AP: Submit new account data
    AP->>U: Display updated accounts list
```

The "Add Account" button on the accounts page emits an event via the event bus that triggers the display of the modal:

```javascript
const addAccount = () => {
    promptBus.emit('prompt-add-account');
}
```

Sources: [resources/js/Pages/Accounts/Index.vue:72-74](), [resources/js/Pages/Accounts/Index.vue:8-13]()

### Account Detail Views
Each account type has its own detail view page that displays account-specific information and transactions:

- Cash accounts: `Cash/Show.vue`
- Credit cards: `CreditCards/Show.vue`
- Loans: `Loans/Show.vue`

The credit card detail view, for example, shows the credit card name and provides options to add transactions specific to that card.

Sources: [resources/js/Pages/CreditCards/Show.vue:1-39](), [resources/js/Pages/Cash/Show.vue:1-3](), [resources/js/Pages/Loans/Show.vue:1-3]()

## Integration with Other Systems

The accounts management system integrates with other components of the Financial Freedom application:

```mermaid
graph TD
    subgraph "Financial Freedom System"
        A["Accounts Management"] <--> B["Transactions System"]
        A <--> C["Categories and Rules"]
        B <--> C
        A --> D["Reports and Analytics"]
        B --> D
    end
```

### Transactions System
Accounts serve as containers for transactions. Each transaction is associated with a specific account, allowing users to track financial activities within the context of the appropriate account.

### Net Worth Reporting
The accounts system provides data for the net worth calculation, which is a key financial metric displayed throughout the application.

## User Interface Mockup

Below is a conceptual representation of the main accounts page layout:

```mermaid
graph TD
    subgraph "Accounts Page Layout"
        A["Page Header: 'Accounts'"] --- B["Add Account Button"]
        C["Net Worth Component"] --- D["Account Tables Section"]
        D --- E["Cash Accounts Table"]
        D --- F["Credit Cards Table"]
        D --- G["Loans Table"]
        H["Account Summary Component"] --- I["Assets Total"]
        H --- J["Liabilities Total"]
    end
```

This layout provides users with a comprehensive view of their financial accounts and key metrics, organized in a logical and accessible manner.

Sources: [resources/js/Pages/Accounts/Index.vue:4-39]()

---

# Page: Transactions System

# Transactions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/js/Components/PrefixTextInput.vue](resources/js/Components/PrefixTextInput.vue)
- [resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue](resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue)
- [resources/js/Pages/Transactions/Import/Partials/SelectAccount.vue](resources/js/Pages/Transactions/Import/Partials/SelectAccount.vue)
- [resources/js/Pages/Transactions/Index.vue](resources/js/Pages/Transactions/Index.vue)

</details>



## Purpose and Scope

The Transactions System is a core component of Financial Freedom that enables users to view, add, manage, and import financial transactions across different account types. This documentation covers the transaction management interface, transaction data structure, import functionality, and the rules-based categorization system. For information about account management, see [Accounts Management](#5.1), and for details about categories and categorization rules, see [Categories and Rules](#5.3).

## System Architecture Overview

The Transactions System integrates with several other components of the Financial Freedom application to provide comprehensive transaction management capabilities.

```mermaid
graph TD
    subgraph "Frontend"
        TView["TransactionsPage"]
        TModal["AddTransactionModal"]
        TTable["TransactionsTable"]
        TFilter["TransactionFilters"]
        TImport["TransactionImport"]
    end

    subgraph "Backend"
        TController["TransactionController"]
        TModel["Transaction Model"]
        RController["RulesController"]
        RModel["Rule Model"]
        CModel["Category Model"]
        AModel["Account Model"]
    end

    TView --> TModal
    TView --> TTable
    TView --> TFilter
    TView --> TImport
    
    TModal --> TController
    TTable --> TController
    TImport --> TController
    TImport --> RController
    
    TController --> TModel
    TController --> CModel
    TController --> AModel
    RController --> RModel
    
    TModel --- AModel
    TModel --- CModel
    RModel --- AModel
    RModel --- CModel
```

Sources: 
- [resources/js/Pages/Transactions/Index.vue:1-60]()
- [resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue:1-186]()

## Transaction Interface Components

The transaction management interface consists of several interconnected Vue components that work together to provide a complete transaction management experience.

```mermaid
graph TD
    subgraph "Transactions Page"
        Index["Index.vue"]
        ATM["AddTransactionModal.vue"]
        TTable["TransactionsTable.vue"]
        TFilters["Filters.vue"]
    end

    subgraph "Import System"
        Import["Import/Index.vue"]
        SelAcc["SelectAccount.vue"]
        UpFile["UploadFile.vue"]
        MapFields["MapFields.vue"]
        Review["ReviewTransactions.vue"]
        RuleSlideout["AddRuleSlideout.vue"]
    end

    Index --> ATM
    Index --> TTable
    Index --> TFilters
    
    Import --> SelAcc
    SelAcc --> UpFile
    UpFile --> MapFields
    MapFields --> Review
    Review --> RuleSlideout

    ATM -.-> |"EventBus: prompt-add-transaction"| Index
    RuleSlideout -.-> |"EventBus: apply-rules"| Review
```

Sources:
- [resources/js/Pages/Transactions/Index.vue:1-60]()
- [resources/js/Pages/Transactions/Import/Partials/SelectAccount.vue:1-147]()
- [resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue:1-186]()

## Transaction Management Features

The Transactions System provides several key features for managing financial transactions:

### 1. Transaction Viewing

The TransactionsTable component displays all transactions in a tabular format with sorting and pagination capabilities. The interface shows key information including date, description, category, and amount.

Sources:
- [resources/js/Pages/Transactions/Index.vue:27-32]()

### 2. Transaction Filtering

The Filters component allows users to filter transactions by various criteria including:
- Date range
- Account
- Category
- Amount range
- Transaction type (income, expense)

Sources:
- [resources/js/Pages/Transactions/Index.vue:32-34]()

### 3. Adding Transactions

Users can add new transactions through the AddTransactionModal component. The modal is triggered via an event bus when the "Add Transaction" button is clicked.

```mermaid
sequenceDiagram
    participant User
    participant Index as "Index.vue"
    participant EventBus as "ff-prompt-event-bus"
    participant Modal as "AddTransactionModal.vue"
    participant Controller as "TransactionController"
    participant DB as "Database"
    
    User->>Index: Click "Add Transaction"
    Index->>EventBus: emit('prompt-add-transaction')
    EventBus->>Modal: Show modal
    User->>Modal: Fill transaction details
    Modal->>Controller: POST /transactions
    Controller->>DB: Store transaction
    DB->>Controller: Confirm storage
    Controller->>Modal: Success response
    Modal->>Index: Close modal and refresh
```

Sources:
- [resources/js/Pages/Transactions/Index.vue:18-23]()
- [resources/js/Pages/Transactions/Index.vue:57-59]()

## Transaction Import System

The import system allows users to import transactions from external files (e.g., CSV) into their accounts.

### Import Workflow

```mermaid
graph TD
    Start["Start Import"] --> SelectAccount["Select Account"]
    SelectAccount --> UploadFile["Upload File"]
    UploadFile --> MapFields["Map Fields"]
    MapFields --> ReviewTransactions["Review Transactions"]
    ReviewTransactions --> ApplyRules["Apply Categorization Rules"]
    ApplyRules --> ConfirmImport["Confirm Import"]
    ConfirmImport --> ImportComplete["Import Complete"]
```

Sources:
- [resources/js/Pages/Transactions/Import/Partials/SelectAccount.vue:1-147]()

### Account Selection

The import process begins with selecting the account to which transactions will be imported. The interface provides a searchable dropdown of all account types:

- Cash Accounts
- Credit Cards
- Loans

Sources:
- [resources/js/Pages/Transactions/Import/Partials/SelectAccount.vue:28-47]()
- [resources/js/Pages/Transactions/Import/Partials/SelectAccount.vue:128-140]()

## Transaction Categorization Rules

The Transactions System includes a rules engine that automatically categorizes transactions based on predefined patterns.

### Rule Structure

Each rule consists of:
- Account association (which account the rule applies to)
- Search string (text to match in transaction description)
- Replace string (optional text to replace the matched text)
- Category (category to apply to matching transactions)

```mermaid
classDiagram
    class Rule {
        id: int
        account_id: int
        search_string: string
        replace_string: string
        category_id: int
    }
    
    class Account {
        id: int
        name: string
        type: string
    }
    
    class Category {
        id: int
        name: string
        group_id: int
        color: string
    }
    
    Rule "many" --> "1" Account: belongs to
    Rule "many" --> "1" Category: applies
```

Sources:
- [resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue:133-138]()

### Adding Rules

Rules can be added during the transaction import process. The AddRuleSlideout component provides an interface for creating new rules:

```mermaid
sequenceDiagram
    participant User
    participant ReviewPage as "ReviewTransactions.vue"
    participant EventBus as "ff-prompt-event-bus"
    participant RuleSlideout as "AddRuleSlideout.vue"
    participant RulesController as "RulesController"
    participant DB as "Database"
    
    User->>ReviewPage: Click "Add Rule"
    ReviewPage->>EventBus: emit('prompt-add-rule', {account})
    EventBus->>RuleSlideout: Show slideout with account
    User->>RuleSlideout: Enter rule details
    User->>RuleSlideout: Click "Add"
    RuleSlideout->>RulesController: POST /rules
    RulesController->>DB: Store rule
    DB->>RulesController: Confirm storage
    RulesController->>RuleSlideout: Success response
    RuleSlideout->>EventBus: emit('apply-rules')
    EventBus->>ReviewPage: Apply rules to transactions
```

Sources:
- [resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue:173-184]()
- [resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue:156-166]()

## User Interface Components

The Transactions System utilizes several reusable UI components to create a consistent user experience:

### Input Components

| Component | Description | Usage in Transactions System |
|-----------|-------------|------------------------------|
| TextInput | Standard text input field | Transaction descriptions, amounts |
| PrefixTextInput | Text input with prefix label | Transaction amounts with currency prefix |
| Combobox | Searchable dropdown selector | Account selection, category selection |
| SlideOut | Slide-in panel for forms | Adding rules during import |

Sources:
- [resources/js/Components/PrefixTextInput.vue:1-26]()
- [resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue:3-94]()
- [resources/js/Pages/Transactions/Import/Partials/SelectAccount.vue:4-51]()

## Event Communication

The Transactions System uses Vue event buses to communicate between components:

1. `ff-prompt-event-bus`: Used to trigger UI elements like modals and slideouts
2. `ff-function-event-bus`: Used to trigger functional actions like applying rules

This event-based architecture allows for loose coupling between components while maintaining functional cohesion.

Sources:
- [resources/js/Pages/Transactions/Index.vue:55-59]()
- [resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue:156-166]()
- [resources/js/Pages/Transactions/Import/Partials/AddRuleSlideout.vue:171-185]()

---

# Page: Categories and Rules

# Categories and Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/SeedCategories.php](app/Console/Commands/SeedCategories.php)
- [database/seeders/DatabaseSeeder.php](database/seeders/DatabaseSeeder.php)
- [resources/js/Components/Dropdown.vue](resources/js/Components/Dropdown.vue)
- [resources/js/Components/InputLabel.vue](resources/js/Components/InputLabel.vue)
- [resources/js/Components/SuffixTextInput.vue](resources/js/Components/SuffixTextInput.vue)
- [resources/js/Pages/Accounts/Partials/AddAccountModal.vue](resources/js/Pages/Accounts/Partials/AddAccountModal.vue)
- [resources/js/Pages/Auth/Register.vue](resources/js/Pages/Auth/Register.vue)
- [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue](resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue)
- [resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue](resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue)
- [resources/js/Pages/Settings/Index.vue](resources/js/Pages/Settings/Index.vue)
- [resources/js/Pages/Settings/Institutions/Partials/AddInstitutionModal.vue](resources/js/Pages/Settings/Institutions/Partials/AddInstitutionModal.vue)

</details>



## Purpose and Overview

The Categories and Rules system in Financial Freedom allows users to organize and classify their financial transactions. This system enables better tracking, analysis, and reporting of spending patterns. This documentation covers the architecture of the categories system, management of categories and groups, and how categorization works within the application.

For information about the transactions system that uses these categories, see [Transactions System](#5.2).

## Category System Architecture

The Categories system is built around a hierarchical structure where individual categories belong to broader category groups. Each user has their own set of categories that can be customized according to their financial tracking needs.

### Category Hierarchy Diagram

```mermaid
graph TD
    User["User"] --> owns["owns"]
    owns --> CategoryGroups["CategoryGroups"]
    owns --> Categories["Categories"]
    Categories -->|"belongs to"| CategoryGroups
    Transactions["Transactions"] -->|"categorized by"| Categories
    Categories -->|"has properties"| Properties["Name, Color, Group ID"]
```

Sources: 
- [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue:22-29]()
- [resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue:22-29]()

### Data Model

Categories in Financial Freedom are organized with the following structure:

| Entity | Properties | Description |
|--------|------------|-------------|
| Category Group | name, id | A broad grouping of similar categories (e.g., "Housing", "Food", "Transportation") |
| Category | name, color, group_id | A specific classification for transactions (e.g., "Rent", "Groceries", "Gas") |

Categories have visual identification through colors, with the following options available:
- Green
- Purple
- Orange
- Gray
- Blue
- Pink
- Red

Sources:
- [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue:33-43]()
- [resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue:33-43]()

## Default Categories

When users register for Financial Freedom, they automatically receive a set of default categories to help them get started. These default categories cover common expense and income types and are organized into logical groups.

### Default Categories Seeding Process

```mermaid
flowchart TD
    A["SeedCategories Command"] -->|"executes"| B["SeedUserCategories Service"]
    B -->|"creates categories for"| C["User"]
    B -->|"creates"| D["Category Records"]
    D -->|"stored in"| E["Database"]
```

Sources:
- [app/Console/Commands/SeedCategories.php:28-35]()

The `SeedCategories` command iterates through all users and creates a set of default categories for each user using the `SeedUserCategories` service. This command can be run manually or is automatically executed during the user registration process.

## Category Management

Users can manage their categories through the Settings interface. The system allows for creating, editing, and organizing categories according to the user's financial tracking needs.

### Adding New Categories

Users can add new categories through the "Add Category" modal, which collects the following information:
- Category name
- Category group
- Category color

```mermaid
sequenceDiagram
    participant User
    participant AddCategoryModal as "AddCategoryModal.vue"
    participant Server as "CategoryController"
    participant Database as "Categories Table"
    
    User->>AddCategoryModal: Click "Create Category"
    AddCategoryModal->>AddCategoryModal: Fill form (name, group, color)
    AddCategoryModal->>Server: POST /settings/categories
    Server->>Database: Create new category
    Server->>AddCategoryModal: Return success response
    AddCategoryModal->>User: Show success notification
```

Sources:
- [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue:1-109]()

### Editing Categories

Users can modify existing categories through the "Edit Category" modal, allowing them to change:
- Category name
- Category group assignment
- Category color

The system preserves the relationships between transactions and categories, ensuring that changes to a category are reflected across the user's financial data.

Sources:
- [resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue:1-115]()

## Transaction Categorization

Categories are a key component of the transaction management system in Financial Freedom. When users add or import transactions, they assign categories to help track spending patterns.

### Category Selection in Transactions

When adding a transaction, users select from their available categories to classify the transaction. This selection is stored with the transaction record and used for reporting and analysis.

Categories are color-coded in the interface to make them visually identifiable, helping users quickly recognize and select appropriate categories during transaction entry.

## Technical Implementation

### Component Structure

The categories system is implemented through the following key components:

1. **Backend Components**:
   - `SeedUserCategories` service - Creates default categories for users
   - Category model - Handles data storage and retrieval
   - CategoryController - Manages category CRUD operations

2. **Frontend Components**:
   - `AddCategoryModal.vue` - UI component for creating new categories
   - `EditCategoryModal.vue` - UI component for modifying existing categories
   - Event bus system for triggering category management modals

```mermaid
graph LR
    A["Settings UI"] -->|"contains"| B["Categories Settings"]
    B -->|"uses"| C["AddCategoryModal.vue"]
    B -->|"uses"| D["EditCategoryModal.vue"]
    C -->|"POST request"| E["/settings/categories"]
    D -->|"PUT request"| F["/settings/categories/{id}"]
    E -->|"handled by"| G["CategoryController"]
    F -->|"handled by"| G
    G -->|"manipulates"| H["Category Model"]
```

Sources:
- [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue:96-108]()
- [resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue:99-113]()

### API Endpoints

The Categories system exposes the following API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/settings/categories` | POST | Create a new category |
| `/settings/categories/{id}` | PUT | Update an existing category |

Sources:
- [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue:96]()
- [resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue:100]()

## Event Communication

The application uses an event bus system to handle category management actions:

1. `ff-prompt-event-bus` for triggering category management modals:
   - `prompt-add-category` - Opens the Add Category modal
   - `prompt-edit-category` - Opens the Edit Category modal with pre-filled data

2. `ff-notification-event-bus` for success notifications:
   - Emits notifications when categories are successfully created or updated

Sources:
- [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue:71-87]()
- [resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue:71-91]()

## Integration with Other Systems

Categories are tightly integrated with the Transactions system, allowing users to classify and analyze their financial activities. This integration enables:

1. Transaction categorization during entry
2. Filtered views of transactions by category
3. Reports and analytics based on category spending patterns

For more detailed information on how categories integrate with transactions, refer to the [Transactions System](#5.2) documentation.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Middleware/TrustProxies.php](app/Http/Middleware/TrustProxies.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [routes/api.php](routes/api.php)

</details>



This document provides a comprehensive overview of the Financial Freedom API system, including the available endpoints, authentication mechanisms, and integration options. The API enables programmatic access to the application's data and functionality for both internal and external client applications.

For information about specific web routes and their controllers, see [Web Routes](#6.1). For detailed information about user authentication implementation, see [Authentication](#6.2).

## API Architecture Overview

Financial Freedom implements a RESTful API using Laravel's routing system with Laravel Sanctum for authentication. The API is designed to provide secure, authenticated access to the application's core functionality.

### API Structure Diagram

```mermaid
graph TD
    Client["Client Application"] --> |"HTTP Request"| APIRoutes["routes/api.php Routes"]
    APIRoutes --> |"auth:sanctum Middleware"| Sanctum["Laravel\Sanctum\Sanctum"]
    Sanctum --> |"Valid Token"| UserEndpoint["GET /api/user Handler"]
    Sanctum --> |"Invalid Token"| Error["401 Unauthorized Response"]
    UserEndpoint --> |"$request->user()"| User["App\Models\User"]
    User --> |"Query"| DB["Database users Table"]
    UserEndpoint --> |"JSON Response"| Client
```

Sources: [routes/api.php:17-19](), [composer.json:13]()

The API currently exposes a limited set of endpoints but is designed to be extensible as the application evolves. All API routes are defined in the `routes/api.php` file and are automatically prefixed with `/api` by Laravel's route service provider.

## Authentication

Financial Freedom uses Laravel Sanctum for API authentication. Sanctum provides a lightweight token-based authentication system suitable for:

- Single Page Applications (SPAs)
- Mobile applications
- Third-party API integrations

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant LoginRoute as "POST /login (AuthController)"
    participant Sanctum as "Laravel\Sanctum\HasApiTokens"
    participant User as "App\Models\User"
    participant DB as "personal_access_tokens Table"
    
    Client->>LoginRoute: POST credentials
    LoginRoute->>User: Attempt to authenticate
    User->>DB: Query user record
    DB->>User: Return user data
    User->>Sanctum: createToken() method
    Sanctum->>DB: Store new token
    DB->>Sanctum: Confirmation
    Sanctum->>LoginRoute: Return token
    LoginRoute->>Client: Return token in response
    
    Note over Client,LoginRoute: For subsequent requests
    
    Client->>APIRoutes: Request with "Authorization: Bearer {token}"
    APIRoutes->>Sanctum: Verify token via middleware
    Sanctum->>DB: Check token validity
    DB->>Sanctum: Token information
    Sanctum->>APIRoutes: Authenticate request
    APIRoutes->>Client: Return requested data
```

Sources: [routes/api.php:17](), [composer.json:13]()

To authenticate, clients must obtain a token by logging in with valid credentials. This token must then be included in the `Authorization` header of subsequent requests using the Bearer token scheme.

## Available Endpoints

Currently, the Financial Freedom API provides the following endpoint:

| Endpoint | Method | Description | Authentication |
|----------|--------|-------------|---------------|
| `/api/user` | GET | Returns the authenticated user's information | Required |

Sources: [routes/api.php:17-19]()

### User Endpoint

The user endpoint retrieves information about the currently authenticated user:

```
GET /api/user
```

**Headers:**
```
Authorization: Bearer {your-token}
```

**Example Response:**
```json
{
  "id": 1,
  "name": "Example User",
  "email": "user@example.com",
  "created_at": "2023-01-01T00:00:00.000000Z",
  "updated_at": "2023-01-01T00:00:00.000000Z"
}
```

This endpoint is protected by the `auth:sanctum` middleware which ensures that only requests with valid authentication tokens can access the data.

Sources: [routes/api.php:17-19]()

## API and Frontend Integration

The Financial Freedom application uses Inertia.js to create a seamless single-page application experience. While most internal interactions use Inertia.js, the API provides an alternative access path, particularly useful for external integrations.

```mermaid
graph TD
    subgraph "Frontend"
        VueComponents["Vue.js Components"]
        InertiaJS["inertiajs/inertia-vue3"]
    end
    
    subgraph "Backend Routes"
        WebRoutes["routes/web.php"]
        APIRoutes["routes/api.php"]
    end
    
    subgraph "Application Logic"
        Controllers["App\Http\Controllers\*"]
        Models["App\Models\*"]
        DB["Database Tables"]
    end
    
    VueComponents --> InertiaJS
    InertiaJS --> WebRoutes
    ExternalApp["External Application"] --> APIRoutes
    
    WebRoutes --> Controllers
    APIRoutes --> Controllers
    Controllers --> Models
    Models --> DB
```

Sources: [composer.json:10-17](), [routes/api.php:1-19]()

## Security Considerations

The API implements several security measures:

1. **Token Authentication**: All endpoints are protected using Laravel Sanctum's token authentication.
2. **HTTPS**: The API should always be accessed over HTTPS in production environments.
3. **Proxy Support**: The application is configured to work correctly when deployed behind load balancers or proxies.

Sources: [app/Http/Middleware/TrustProxies.php:22-27]()

## Planned API Extensions

The Financial Freedom API is designed to be expanded in future releases. Anticipated endpoints include:

| Resource | Methods | Description |
|----------|---------|-------------|
| Accounts | GET, POST, PUT, DELETE | Manage financial accounts |
| Transactions | GET, POST, PUT, DELETE | Record and manage financial transactions |
| Categories | GET, POST, PUT, DELETE | Manage transaction categories |
| Reports | GET | Generate financial reports and analytics |

These endpoints will follow RESTful principles and will be documented in this reference as they become available.

## Error Handling

API responses follow standard HTTP status codes:

| Status Code | Description |
|-------------|-------------|
| 200 | Successful request |
| 400 | Bad request (invalid input) |
| 401 | Unauthorized (invalid or missing authentication) |
| 403 | Forbidden (authenticated but insufficient permissions) |
| 404 | Resource not found |
| 422 | Validation error |
| 500 | Server error |

Error responses include a message field with details about the error.

## Related Documentation

- For specific routes and controllers, see [Web Routes](#6.1)
- For detailed authentication information, see [Authentication](#6.2)
- For information about core features, see [Core Features](#5)

---

# Page: Web Routes

# Web Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [routes/api.php](routes/api.php)
- [routes/web.php](routes/web.php)
- [yarn.lock](yarn.lock)

</details>



This document provides a comprehensive reference of the web routes in the Financial Freedom application. It covers all publicly accessible HTTP endpoints, their associated controllers, HTTP methods, and route names. For information about API-specific endpoints that return JSON data, see [Authentication](#6.2).

## Overview of Web Routes

Financial Freedom uses Laravel's routing system to define URLs that users can access in the web application. All web routes in the application are defined in the `routes/web.php` file and are protected by the authentication middleware, ensuring that only logged-in users can access the application features.

The route system follows RESTful principles for resource management, with clear naming conventions that reflect the resource being manipulated and the action being performed.

```mermaid
graph TD
    subgraph "Web Routes Structure"
        Request["HTTP Request"]
        WebRoute["routes/web.php"]
        AuthMiddleware["Authentication Middleware"]
        Controller["Controller"]
        View["Inertia View"]
        
        Request --> WebRoute
        WebRoute --> AuthMiddleware
        AuthMiddleware --> Controller
        Controller --> View
    end
```

Sources: [routes/web.php:27-82]()

## Route Organization

The routes in Financial Freedom are organized into functional groups that correspond to the main features of the application:

```mermaid
graph TD
    subgraph "Route Groups"
        WebRoutes["Web Routes"]
        
        WebRoutes --> Dashboard["Dashboard Route"]
        WebRoutes --> Rules["Rules Routes"]
        WebRoutes --> Accounts["Account Management Routes"]
        WebRoutes --> Settings["Settings Routes"]
        WebRoutes --> Profile["Profile Routes"]
        WebRoutes --> Auth["Authentication Routes"]
        
        Accounts --> CashAccounts["Cash Account Routes"]
        Accounts --> CreditCards["Credit Card Routes"]
        Accounts --> Loans["Loan Routes"]
        
        Settings --> Categories["Category Routes"]
        Settings --> Institutions["Institution Routes"]
        Settings --> Portfolio["Portfolio Routes"]
    end
```

Sources: [routes/web.php:27-84]()

## Authentication Middleware

All routes in the Financial Freedom application are protected by the authentication middleware. This ensures that only authenticated users can access the application's features, providing security and data isolation between users.

```mermaid
flowchart LR
    subgraph "Authentication Flow"
        Request["User Request"]
        AuthCheck{"Is User Authenticated?"}
        Redirect["Redirect to Login"]
        RouteHandler["Route Handler"]
        
        Request --> AuthCheck
        AuthCheck -- "Yes" --> RouteHandler
        AuthCheck -- "No" --> Redirect
    end
```

Sources: [routes/web.php:27-32]()

## Dashboard Routes

The dashboard is the main landing page for authenticated users. It provides an overview of the user's financial status and summary information.

| HTTP Method | URI        | Controller Action              | Route Name    |
|-------------|------------|--------------------------------|---------------|
| GET         | /          | DashboardController@index      | dashboard     |

Sources: [routes/web.php:27-30]()

## Account Management Routes

These routes handle the management of different types of financial accounts, including general account operations, cash accounts, credit cards, and loans.

### General Account Routes

| HTTP Method | URI       | Controller Action        | Route Name      |
|-------------|-----------|--------------------------|-----------------|
| GET         | /accounts | AccountController@index  | accounts.index  |
| POST        | /accounts | AccountController@store  | accounts.store  |

### Credit Card Routes

| HTTP Method | URI                       | Controller Action            | Route Name          |
|-------------|---------------------------|------------------------------|---------------------|
| GET         | /credit-cards/{creditCard}| CreditCardController@show    | credit-cards.show   |
| PUT         | /credit-cards/{creditCard}| CreditCardController@update  | credit-cards.update |

### Loan Routes

| HTTP Method | URI            | Controller Action    | Route Name    |
|-------------|----------------|----------------------|---------------|
| PUT         | /loans/{loan}  | LoanController@update| loans.update  |

### Cash Account Routes

| HTTP Method | URI                        | Controller Action            | Route Name          |
|-------------|----------------------------|------------------------------|---------------------|
| PUT         | /cash-accounts/{cashAccount}| CashAccountController@update| cash-accounts.update|

Sources: [routes/web.php:36-50]()

## Settings Routes

These routes manage application settings, including categories, institutions, and portfolio configurations.

### General Settings

| HTTP Method | URI        | Controller Action       | Route Name      |
|-------------|------------|-------------------------|-----------------|
| GET         | /settings  | SettingsController@index| settings.index  |

### Portfolio Settings

| HTTP Method | URI                   | Controller Action          | Route Name             |
|-------------|----------------------|----------------------------|------------------------|
| PUT         | /settings/portfolio  | PortfolioController@update | settings.portfolio.update |

### Category Management

| HTTP Method | URI                           | Controller Action           | Route Name                |
|-------------|-------------------------------|-----------------------------|-----------------------------|
| GET         | /settings/categories          | CategoryController@index    | settings.categories.index   |
| POST        | /settings/categories          | CategoryController@store    | settings.categories.store   |
| PUT         | /settings/categories/{category}| CategoryController@update  | settings.categories.update  |
| DELETE      | /settings/categories/{category}| CategoryController@destroy | settings.categories.delete  |

### Institution Management

| HTTP Method | URI                                | Controller Action              | Route Name                   |
|-------------|------------------------------------|---------------------------------|------------------------------|
| GET         | /settings/institutions             | InstitutionController@index    | settings.institutions.index  |
| POST        | /settings/institutions             | InstitutionController@store    | settings.institutions.store  |
| PUT         | /settings/institutions/{institution}| InstitutionController@update  | settings.institutions.update |
| DELETE      | /settings/institutions/{institution}| InstitutionController@destroy | settings.institutions.delete |

Sources: [routes/web.php:52-74]()

## Profile Routes

These routes handle user profile management, allowing users to view, update, and delete their profile information.

| HTTP Method | URI         | Controller Action          | Route Name        |
|-------------|-------------|----------------------------|-------------------|
| GET         | /profile    | ProfileController@edit     | profile.edit      |
| PATCH       | /profile    | ProfileController@update   | profile.update    |
| DELETE      | /profile    | ProfileController@destroy  | profile.destroy   |

Sources: [routes/web.php:79-81]()

## Rules Routes

These routes handle transaction rules management, which are used for automatic categorization.

| HTTP Method | URI     | Controller Action   | Route Name  |
|-------------|---------|---------------------|-------------|
| POST        | /rules  | RulesController@store | rules.store |

Sources: [routes/web.php:33-34]()

## Authentication Routes

Authentication routes are defined in a separate file (`auth.php`) and are included in the main routes file. These routes handle user registration, login, password resets, and email verification.

```mermaid
graph LR
    subgraph "Authentication Routes"
        AuthRoutes["auth.php"] --- Login["Login Routes"]
        AuthRoutes --- Register["Registration Routes"]
        AuthRoutes --- PasswordReset["Password Reset Routes"]
        AuthRoutes --- Verification["Email Verification Routes"]
    end
```

Sources: [routes/web.php:84]()

## Controller to Route Mapping

The following diagram shows the relationship between controllers and the routes they handle:

```mermaid
graph TD
    subgraph "Controllers and Routes"
        DashboardController["DashboardController"] --- Dashboard["/"]
        
        AccountController["AccountController"] --- AccountsIndex["/accounts (GET)"]
        AccountController --- AccountsStore["/accounts (POST)"]
        
        CreditCardController["CreditCardController"] --- CreditCardShow["/credit-cards/{creditCard} (GET)"]
        CreditCardController --- CreditCardUpdate["/credit-cards/{creditCard} (PUT)"]
        
        LoanController["LoanController"] --- LoanUpdate["/loans/{loan} (PUT)"]
        
        CashAccountController["CashAccountController"] --- CashAccountUpdate["/cash-accounts/{cashAccount} (PUT)"]
        
        SettingsController["SettingsController"] --- SettingsIndex["/settings (GET)"]
        
        PortfolioController["PortfolioController"] --- PortfolioUpdate["/settings/portfolio (PUT)"]
        
        CategoryController["CategoryController"] --- CategoryIndex["/settings/categories (GET)"]
        CategoryController --- CategoryStore["/settings/categories (POST)"]
        CategoryController --- CategoryUpdate["/settings/categories/{category} (PUT)"]
        CategoryController --- CategoryDestroy["/settings/categories/{category} (DELETE)"]
        
        InstitutionController["InstitutionController"] --- InstitutionIndex["/settings/institutions (GET)"]
        InstitutionController --- InstitutionStore["/settings/institutions (POST)"]
        InstitutionController --- InstitutionUpdate["/settings/institutions/{institution} (PUT)"]
        InstitutionController --- InstitutionDestroy["/settings/institutions/{institution} (DELETE)"]
        
        ProfileController["ProfileController"] --- ProfileEdit["/profile (GET)"]
        ProfileController --- ProfileUpdate["/profile (PATCH)"]
        ProfileController --- ProfileDestroy["/profile (DELETE)"]
        
        RulesController["RulesController"] --- RulesStore["/rules (POST)"]
    end
```

Sources: [routes/web.php:3-14](), [routes/web.php:27-81]()

## Route Parameters

Several routes in the Financial Freedom application use route parameters to identify specific resources. These parameters are part of the URI and are passed to the controller method for processing.

| Route Parameter | Description | Used In |
|-----------------|-------------|---------|
| {creditCard}    | ID of a credit card account | /credit-cards/{creditCard} |
| {loan}          | ID of a loan account | /loans/{loan} |
| {cashAccount}   | ID of a cash account | /cash-accounts/{cashAccount} |
| {category}      | ID of a transaction category | /settings/categories/{category} |
| {institution}   | ID of a financial institution | /settings/institutions/{institution} |

Sources: [routes/web.php:41-50](), [routes/web.php:62-74]()

## Named Routes

Financial Freedom uses named routes extensively for generating URLs in the application. The naming convention follows the pattern `resource.action`, making it easy to understand the purpose of each route. Named routes are used with Laravel's `route()` helper function in the backend and with Inertia.js's route handling in the frontend.

```mermaid
graph TD
    subgraph "Named Route Structure"
        RouteName["Route Name"] --- Resource["Resource Name"]
        RouteName --- Action["Action"]
        
        Resource --- Examples["accounts, categories, institutions, etc."]
        Action --- ActionExamples["index, store, update, destroy, etc."]
    end
```

Sources: [routes/web.php:28-81]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/SeedCategories.php](app/Console/Commands/SeedCategories.php)
- [app/Http/Middleware/TrustProxies.php](app/Http/Middleware/TrustProxies.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [resources/js/Components/Dropdown.vue](resources/js/Components/Dropdown.vue)
- [resources/js/Components/InputLabel.vue](resources/js/Components/InputLabel.vue)
- [resources/js/Components/SuffixTextInput.vue](resources/js/Components/SuffixTextInput.vue)
- [resources/js/Pages/Accounts/Partials/AddAccountModal.vue](resources/js/Pages/Accounts/Partials/AddAccountModal.vue)
- [resources/js/Pages/Auth/Register.vue](resources/js/Pages/Auth/Register.vue)
- [resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue](resources/js/Pages/Settings/Categories/Partials/AddCategoryModal.vue)
- [resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue](resources/js/Pages/Settings/Categories/Partials/EditCategoryModal.vue)
- [resources/js/Pages/Settings/Index.vue](resources/js/Pages/Settings/Index.vue)
- [resources/js/Pages/Settings/Institutions/Partials/AddInstitutionModal.vue](resources/js/Pages/Settings/Institutions/Partials/AddInstitutionModal.vue)

</details>



This page documents the authentication system used in the Financial Freedom application. It covers the components, flows, and configurations related to user authentication, including registration, login, and API authentication.

## Overview

Financial Freedom uses Laravel Sanctum for authentication, integrated with Inertia.js to provide a seamless single-page application experience with Vue.js frontend components. The authentication system supports traditional username/password authentication for web interfaces and token-based authentication for APIs.

```mermaid
graph TD
    User(["User"]) --- WebUI["Web Interface"]
    User --- API["API Client"]
    
    subgraph "Authentication System"
        WebUI --> Inertia["Inertia.js"]
        API --> Sanctum["Laravel Sanctum"]
        
        Inertia --> AuthControllers["Auth Controllers"]
        Sanctum --> AuthMiddleware["Auth Middleware"]
        
        AuthControllers --> AuthServices["Auth Services"]
        AuthMiddleware --> AuthGuards["Auth Guards"]
        
        AuthServices --> UserModel["User Model"]
        AuthGuards --> UserModel
    end
    
    subgraph "Database"
        UserModel --> UsersTable["users table"]
        UserModel --> PersonalAccessTokens["personal_access_tokens table"]
        UserModel --> RememberTokens["remember_tokens"]
    end
```

Sources: [composer.json:7-17]()

## Authentication Components

### Backend Components

The backend authentication system is powered by Laravel's authentication mechanisms with Sanctum integration:

1. **Laravel Sanctum** - Provides a lightweight authentication system for SPAs and simple API token authentication
2. **Auth Controllers** - Handle registration, login, logout, and password reset requests
3. **Auth Middleware** - Protects routes that require authentication
4. **User Model** - Represents authenticated users

```mermaid
graph TD
    subgraph "Laravel Authentication"
        Sanctum["Laravel Sanctum"] --- AuthMiddleware["Auth Middleware"]
        AuthMiddleware --- WebGuard["web guard"]
        AuthMiddleware --- ApiGuard["api guard"]
        
        WebGuard --- SessionAuth["Session Authentication"]
        ApiGuard --- TokenAuth["Token Authentication"]
        
        SessionAuth --- UserModel["User Model"]
        TokenAuth --- UserModel
        
        UserModel --- TokensRelationship["tokens() relationship"]
    end
    
    subgraph "Database Tables"
        UsersTable["users table"] --- PersonalAccessTokens["personal_access_tokens table"]
    end
    
    UserModel --> UsersTable
    TokensRelationship --> PersonalAccessTokens
```

Sources: [composer.json:13-14]()

### Frontend Components

The frontend authentication components are built with Vue.js and integrated with the backend through Inertia.js:

1. **Auth Pages** - Vue components for login, registration, and password reset
2. **Inertia Adapter** - Handles authentication requests and responses between Vue and Laravel
3. **Form Handling** - Manages authentication form submissions and validation

Key components:
- `Register.vue` - Registration component with password strength validation
- `Login.vue` - Login component (not shown in provided files but implied)
- `GuestLayout.vue` - Layout for unauthenticated pages

Sources: [resources/js/Pages/Auth/Register.vue:1-140]()

## Authentication Flows

### Registration Flow

The registration process follows these steps:

1. User visits the registration page
2. User fills out name, email, and password
3. Client-side validation checks password strength using zxcvbn
4. Form is submitted to `/register` endpoint
5. Server validates the input and creates a new user
6. User is authenticated and redirected to the dashboard

```mermaid
sequenceDiagram
    participant User
    participant Register as "Register.vue"
    participant Inertia as "Inertia.js"
    participant RegisterController as "RegisterController"
    participant UserModel as "User Model"
    participant DB as "Database"
    
    User->>Register: Fills registration form
    Register->>Register: Validates password strength (zxcvbn)
    Register->>Inertia: Submit form (POST to /register)
    Inertia->>RegisterController: Forward request
    RegisterController->>RegisterController: Validate input
    RegisterController->>UserModel: Create new user
    UserModel->>DB: Insert user record
    RegisterController->>RegisterController: Authenticate user
    RegisterController->>Inertia: Return success response
    Inertia->>User: Redirect to dashboard
```

Sources: [resources/js/Pages/Auth/Register.vue:111-139]()

### Login Flow

Although the login component isn't directly provided in the files, we can infer the login flow based on Laravel's authentication patterns:

1. User visits the login page
2. User enters email and password
3. Form is submitted to the `/login` endpoint
4. Server validates credentials
5. On success, a session is created and the user is redirected to the dashboard
6. On failure, the user is returned to the login page with error messages

## API Authentication

Financial Freedom uses Laravel Sanctum for API authentication, providing token-based auth for API clients:

```mermaid
graph TD
    subgraph "API Authentication Flow"
        Client["API Client"] -->|"1. Request token (POST /api/tokens)"| TokenRoute["Token Creation Route"]
        TokenRoute -->|"2. Validate credentials"| AuthService["Auth Service"]
        AuthService -->|"3. Create token"| UserModel["User Model"]
        UserModel -->|"4. Save token"| AccessTokensTable["personal_access_tokens table"]
        TokenRoute -->|"5. Return token"| Client
        
        Client -->|"6. Request with Bearer token"| ProtectedRoute["Protected API Route"]
        ProtectedRoute -->|"7. Verify token"| SanctumMiddleware["Sanctum Middleware"]
        SanctumMiddleware -->|"8. Find token"| AccessTokensTable
        SanctumMiddleware -->|"9. Authenticate user"| UserModel
        ProtectedRoute -->|"10. Return protected data"| Client
    end
```

Sources: [composer.json:13]()

## Implementation Details

### User Registration

The registration component (`Register.vue`) includes:

1. Form fields for name, email, and password
2. Password strength checking using zxcvbn library
3. Visual password strength indicator
4. Client-side validation before form submission

The registration form requires a strong password (score of 4) before submission:

```javascript
const submit = () => {
    if( passwordStrength.value.score < 4 ) {
        form.setError('password', 'A secure password must be entered.' )
    } else {
        form.post(route('register'), {
            onFinish: () => form.reset('password'),
        });
    } 
};
```

Sources: [resources/js/Pages/Auth/Register.vue:131-139]()

### Form Handling

Authentication forms are managed using Inertia.js's `useForm` method, which provides:

1. Form state management
2. Error handling
3. Submission methods
4. Redirection handling

Example from Register.vue:

```javascript
const form = useForm({
    name: '',
    email: '',
    password: ''
});
```

Sources: [resources/js/Pages/Auth/Register.vue:121-125]()

### Protected Routes

Protected routes in Financial Freedom require authentication through Laravel's auth middleware. These routes would be defined in the web routes file with middleware groups:

```php
Route::middleware(['auth', 'verified'])->group(function () {
    // Protected routes
    Route::get('/dashboard', DashboardController::class);
    
    // Settings routes
    Route::get('/settings', [SettingsController::class, 'index']);
    
    // Account routes
    Route::post('/accounts', [AccountController::class, 'store']);
    
    // Other protected routes...
});
```

## Security Considerations

### Proxy Handling

The application is configured to handle requests through trusted proxies, which is essential for proper authentication in environments using reverse proxies:

```php
protected $headers =
    Request::HEADER_X_FORWARDED_FOR |
    Request::HEADER_X_FORWARDED_HOST |
    Request::HEADER_X_FORWARDED_PORT |
    Request::HEADER_X_FORWARDED_PROTO |
    Request::HEADER_X_FORWARDED_AWS_ELB;
```

Sources: [app/Http/Middleware/TrustProxies.php:22-27]()

### CSRF Protection

All form submissions, including authentication forms, are protected by Laravel's CSRF protection, which helps prevent cross-site request forgery attacks. This is automatically included with Inertia.js forms.

## Integration with Other Systems

The authentication system is integrated with other features in Financial Freedom:

1. **User Settings** - Authenticated users can update their settings
2. **Accounts Management** - Only authenticated users can manage financial accounts
3. **Categories Management** - User-specific categories for transaction categorization
4. **Institutions Management** - Financial institutions are managed per user

When a new user registers, the system seeds default categories for them using the `SeedUserCategories` service:

```php
public function handle()
{
    $users = User::all();

    foreach( $users as $user ){
        ( new SeedUserCategories() )->seed( $user );
    }
}
```

Sources: [app/Console/Commands/SeedCategories.php:28-35]()

## Configuration and Customization

The authentication system can be configured through Laravel's standard configuration files:

1. `config/auth.php` - Define guards, providers, and password reset settings
2. `config/sanctum.php` - Configure Sanctum-specific settings like token expiration
3. `.env` - Set environment-specific variables like session lifetime

## Conclusion

Financial Freedom's authentication system provides secure user management through Laravel Sanctum, integrated with a modern SPA frontend using Inertia.js and Vue.js. The system supports both web and API authentication flows, with strong password policies and security features built in.

For more information about the API endpoints available to authenticated users, see [Web Routes](#6.1).

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/Global/ServerSideUp.vue](docs/components/Global/ServerSideUp.vue)
- [docs/components/content/About.vue](docs/components/content/About.vue)
- [docs/components/content/LandingSignup.vue](docs/components/content/LandingSignup.vue)
- [docs/content/docs/1.index.md](docs/content/docs/1.index.md)
- [docs/layouts/docs.vue](docs/layouts/docs.vue)
- [docs/layouts/marketing.vue](docs/layouts/marketing.vue)
- [docs/public/images/logos/github-white.svg](docs/public/images/logos/github-white.svg)
- [docs/public/images/logos/x-logo.svg](docs/public/images/logos/x-logo.svg)
- [docs/public/images/ui/dan.png](docs/public/images/ui/dan.png)
- [docs/public/images/ui/jay.png](docs/public/images/ui/jay.png)

</details>



## Purpose and Scope

The Documentation System for Financial Freedom provides a structured approach to creating, maintaining, and delivering technical documentation for the application. This page explains the architecture, workflows, and components of the documentation system, which is built using Nuxt Content. The system enables developers and contributors to write and organize documentation efficiently while providing users with an easy-to-navigate interface.

This page covers the documentation infrastructure only. For information about the application's architecture, see [Architecture Overview](#3).

## Documentation Architecture Overview

### Documentation System Architecture

```mermaid
graph TD
    subgraph "Content Creation"
        MDFiles["Markdown Files"]
        FrontMatter["YAML Front Matter"]
        ContentComponents["Content Components"]
    end

    subgraph "Documentation Engine"
        NuxtContent["Nuxt Content Module"]
        Layouts["Documentation Layouts"]
        Navigation["Navigation System"]
        GlobalComponents["Global Components"]
    end

    subgraph "Output"
        StaticSite["Static HTML Site"]
        InteractiveComponents["Interactive Components"]
    end

    MDFiles --> NuxtContent
    FrontMatter --> NuxtContent
    ContentComponents --> NuxtContent
    NuxtContent --> Layouts
    Layouts --> StaticSite
    GlobalComponents --> StaticSite
    Navigation --> StaticSite
    StaticSite --> InteractiveComponents

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/content/docs/1.index.md:1-56](), [docs/layouts/docs.vue:1-72]()

The documentation for Financial Freedom is built as a static site using Nuxt Content, allowing for a fast, searchable, and well-structured documentation system. Content files are written in Markdown with YAML front matter for metadata, which are then processed and rendered into HTML pages with interactive components.

## Content Structure and Organization

Documentation content is organized in a hierarchical structure with numeric prefixes determining the order and nesting of pages.

```mermaid
graph TD
    subgraph "Content Structure"
        root["Root (/)"]
        root --> section1["1. Financial Freedom Overview"]
        root --> section2["2. Installation Guide"]
        root --> section3["3. Architecture Overview"]
        root --> section4["4. Development Guide"]
        root --> section5["5. Core Features"]
        root --> section6["6. API Reference"]
        root --> section7["7. Documentation System"]
        
        section2 --> section2_1["2.1 Docker Compose Installation"]
        section2 --> section2_2["2.2 Gitpod Development Environment"]
        section2 --> section2_3["2.3 Synology NAS Installation"]
        
        section3 --> section3_1["3.1 Frontend Architecture"]
        section3 --> section3_2["3.2 Backend Architecture"]
        section3 --> section3_3["3.3 Docker Infrastructure"]
    end

    classDef default stroke:#333,stroke-width:1px;
```

Sources: JSON TOC structure provided in the task

Each documentation page is stored as a markdown file with a numeric prefix that determines its position in the navigation hierarchy. For example, `1.index.md` is the main overview page, while nested pages like `2.1.docker-compose.md` would represent section 2.1.

## Technical Stack Components

### Documentation Technology Stack

```mermaid
graph TD
    subgraph "Documentation Stack"
        markdown["Markdown Files"]
        nuxt["Nuxt Framework"]
        nuxtContent["Nuxt Content Module"]
        vue["Vue.js Components"]
        tailwind["Tailwind CSS"]
        staticGen["Static Site Generation"]
    end

    markdown --> nuxtContent
    nuxtContent --> nuxt
    vue --> nuxt
    tailwind --> nuxt
    nuxt --> staticGen
    
    subgraph "Runtime Components"
        contentDoc["ContentDoc Component"]
        layoutSystem["Layout System"]
        componentSystem["Vue Component System"]
    end
    
    nuxt --> contentDoc
    nuxt --> layoutSystem
    nuxt --> componentSystem

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/layouts/docs.vue:1-72](), [docs/layouts/marketing.vue:1-69]()

The Financial Freedom documentation is built using:

1. **Nuxt Framework**: Provides the underlying infrastructure for the documentation site
2. **Nuxt Content**: A file-based CMS that reads markdown files and converts them to HTML
3. **Vue.js**: For interactive components within the documentation
4. **Tailwind CSS**: For styling the documentation UI

## Content Authoring

### Markdown Format and Front Matter

Documentation pages are authored in Markdown with YAML front matter for page metadata. Here's an example structure from the index page:

```
---
description: 'An open source alternative to Mint, YNAB, and more. Built on Laravel.'
head.title: 'Introduction - Financial Freedom'
layout: docs
---

# Introduction
::lead-p
The days of owning your financial data are near. Goodbye data harvesting, hello Financial Freedom.👋
::
```

Sources: [docs/content/docs/1.index.md:1-10]()

The front matter (between the `---` markers) defines:
- `description`: Meta description for SEO
- `head.title`: Page title displayed in the browser tab
- `layout`: Which layout template to use (docs or marketing)

After the front matter, standard Markdown syntax is used for content. Special directives like `::lead-p` and `::note` provide custom styling for specific content blocks.

## Layout System

The documentation uses two primary layouts:

### Documentation Layout (`docs.vue`)

```mermaid
flowchart TD
    subgraph "Docs Layout Structure"
        docsLayout["Docs Layout"]
        serverSideUp["ServerSideUp Component"]
        marketingHeader["Marketing Header"]
        sidebar["Sidebar Navigation"]
        mainContent["Main Content Area"]
        contentDoc["ContentDoc Component"]
        docsFooter["Docs Footer"]
    end
    
    docsLayout --> serverSideUp
    docsLayout --> marketingHeader
    docsLayout --> sidebar
    docsLayout --> mainContent
    mainContent --> contentDoc
    mainContent --> docsFooter
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/layouts/docs.vue:1-72]()

The docs layout provides the structure for documentation pages with:
- Global header component
- Navigation sidebar
- Main content area that renders markdown content
- Documentation footer

### Marketing Layout (`marketing.vue`)

Used for landing pages and promotional content with a different structure focused on marketing rather than documentation.

Sources: [docs/layouts/marketing.vue:1-69]()

## Component System

### Component Hierarchy

```mermaid
graph TD
    subgraph "Component Structure"
        GlobalComponents["Global Components"]
        ContentComponents["Content Components"]
        LayoutComponents["Layout Components"]
    end
    
    GlobalComponents --> ServerSideUp["ServerSideUp.vue"]
    GlobalComponents --> MarketingHeader["MarketingHeader.vue"]
    
    ContentComponents --> AboutComponent["About.vue"]
    ContentComponents --> LandingSignup["LandingSignup.vue"]
    
    LayoutComponents --> DocsLayout["docs.vue"]
    LayoutComponents --> MarketingLayout["marketing.vue"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/components/Global/ServerSideUp.vue:1-232](), [docs/components/content/About.vue:1-26](), [docs/components/content/LandingSignup.vue:1-75]()

The documentation system uses several types of Vue components:

1. **Global Components**: Used across multiple layouts (headers, footers, navigation)
2. **Content Components**: Embedded in markdown content for rich interactive elements
3. **Layout Components**: Define the structure of different page types

### Special Content Components

Components like `About.vue` and `LandingSignup.vue` can be embedded directly in markdown using custom directives:

```markdown
::about
::
```

This renders the About component showing the Financial Freedom team members and their social links.

Sources: [docs/content/docs/1.index.md:29-30](), [docs/components/content/About.vue:1-26]()

## Workflow for Documentation Updates

### Documentation Update Process

```mermaid
sequenceDiagram
    participant Author as "Documentation Author"
    participant Repo as "GitHub Repository"
    participant Build as "Build System"
    participant Site as "Documentation Site"
    
    Author->>Author: Create/Edit Markdown File
    Author->>Repo: Submit Pull Request
    Repo->>Build: Trigger Build Process
    Build->>Build: Process Markdown
    Build->>Build: Generate Static Site
    Build->>Site: Deploy Documentation
    Site->>Author: View Updated Documentation
    
    classDef default stroke:#333,stroke-width:1px;
```

The general workflow for updating documentation:

1. **Create or Edit**: Author creates or edits a markdown file in the `docs/content/docs/` directory
2. **Submit**: Changes are submitted via pull request to the repository
3. **Build**: The documentation site is automatically built, processing all markdown files
4. **Deploy**: The updated documentation is deployed to the documentation site

## SEO and Metadata

The documentation system includes comprehensive SEO metadata handling through the Nuxt head management:

```javascript
useSeoMeta({
    ogLocale: 'en_US',
    ogUrl: domain+basePath+route.path,
    ogType: 'website',
    ogSiteName: 'Financial Freedom - An open source alternative to Mint, YNAB, and more.',
    ogImage: domain+basePath+'/images/social-image.png',
    ogImageWidth: 1200,
    ogImageHeight: 627,
    ogImageType: 'image/png',
    // ogTitle: () => page.value?.head.title,
    twitterCard: 'summary_large_image',
    // twitterDescription: () => page.value?.description,
    twitterImage: domain+basePath+'/images/social-image.png',
    twitterSite: '@serversideup'
})
```

Sources: [docs/layouts/docs.vue:56-71](), [docs/layouts/marketing.vue:51-67]()

## Technical Implementation Details

### Content Rendering Process

```mermaid
flowchart LR
    subgraph "Content Rendering"
        MDFile["Markdown File"] --> FrontMatterProcessing["Front Matter Processing"]
        FrontMatterProcessing --> MarkdownParsing["Markdown Parsing"]
        MarkdownParsing --> ComponentRendering["Component Rendering"]
        ComponentRendering --> HTMLOutput["HTML Output"]
    end
    
    subgraph "Runtime Features"
        HTMLOutput --> Navigation["Navigation System"]
        HTMLOutput --> SEOMetadata["SEO Metadata"]
        HTMLOutput --> Interactivity["Interactive Elements"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/layouts/docs.vue:29-33]()

When a user accesses a documentation page:

1. The Nuxt Content module loads the corresponding markdown file
2. Front matter is extracted and processed for page metadata
3. Markdown content is parsed into HTML
4. Any embedded components are rendered
5. The final HTML is inserted into the layout template
6. Navigation, SEO metadata, and interactive elements are added

The core rendering occurs in the docs layout with the `ContentDoc` component:

```html
<ContentDoc
    class="prose prose-invert" 
    tag="article" />
```

Sources: [docs/layouts/docs.vue:30-32]()

## Conclusion

The Financial Freedom Documentation System provides a robust framework for creating, organizing, and delivering comprehensive technical documentation. Built on modern web technologies, it enables a seamless documentation experience for both authors and users.

The system balances technical accuracy with usability, providing interactive elements while maintaining the simplicity of markdown-based content authoring. This ensures that documentation remains up-to-date and valuable for users at all technical levels.
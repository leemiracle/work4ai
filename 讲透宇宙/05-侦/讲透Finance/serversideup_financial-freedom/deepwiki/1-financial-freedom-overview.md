<!-- source: DeepWiki mcp.deepwiki.com · repo serversideup/financial-freedom · page 1 Financial Freedom Overview · fetched 2026-11-12 -->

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


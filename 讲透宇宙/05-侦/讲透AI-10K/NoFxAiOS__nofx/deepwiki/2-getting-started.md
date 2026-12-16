<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [cli.go](cli.go)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile.backend](docker/Dockerfile.backend)
- [install.sh](install.sh)
- [logger/config.go](logger/config.go)
- [logger/logger.go](logger/logger.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



This page provides an overview of the installation, configuration, and initial login process for the NOFX AI Trading Operating System. It serves as the parent guide for setting up your trading environment, configuring environment variables, managing user authentication, and launching your first trading session.

For detailed deployment instructions, see [Installation & Deployment](#2.1). For comprehensive environment options, see [Configuration Guide](#2.2). For user registration and security controls, see [Authentication & User Management](#2.3). For beginner onboarding and automated setups, see [Onboarding & Autopilot Quickstart](#2.4).

---

## Deployment & Installation Overview

NOFX supports multiple deployment targets ranging from automated one-click scripts for Linux/macOS to containerized Docker Compose stacks and manual source builds. 

### Deployment Architecture & Scripts
This diagram bridges deployment concepts in natural language to their corresponding shell scripts and container specifications in the codebase.

```mermaid
graph TB
    subgraph "Deployment Methods (Natural Language Space)"
        OneClick["One-Click Local Setup"]
        ComposeDeploy["Docker Compose Stack"]
        RailwayCloud["Cloud Deployment"]
        ManualBuild["Manual Developer Build"]
    end

    subgraph "Code Entity Space"
        InstallSH["install.sh"]
        ComposeProd["docker-compose.prod.yml"]
        StartSH["start.sh"]
        DockerBackend["docker/Dockerfile.backend"]
        GoMain["main.go"]
    end

    OneClick --> InstallSH
    InstallSH --> ComposeProd
    ComposeDeploy --> StartSH
    RailwayCloud --> DockerBackend
    ManualBuild --> GoMain
```

Sources: [install.sh:1-30](), [docker-compose.prod.yml:1-15](), [start.sh:1-25](), [docker/Dockerfile.backend:1-15](), [main.go:1-20]()

For complete details on choosing and executing a deployment method, refer to [Installation & Deployment](#2.1).

---

## Configuration & Environment Management

The system relies on an environment configuration file (`.env`) copied from the template `.env.example`. This file defines server ports, database connections, and cryptographic keys required for secure operations.

Key configuration parameters managed at startup include:
- **Server Ports**: `NOFX_BACKEND_PORT` (default `8080`) and `NOFX_FRONTEND_PORT` (default `3000`) [ .env.example:8-12]().
- **Cryptographic Keys**: `JWT_SECRET`, `DATA_ENCRYPTION_KEY`, and `RSA_PRIVATE_KEY` used for encrypting API keys at rest in the database [ .env.example:21-38]().
- **Database Selection**: Configurable via `DB_TYPE` supporting SQLite (`data/data.db`) or PostgreSQL [ .env.example:55-66]().

For detailed instructions on configuring environment variables, validating config loaders, and tuning security flags, see [Configuration Guide](#2.2).

Sources: [.env.example:1-66]()

---

## Authentication & User Management

NOFX uses token-based authentication with JSON Web Tokens (JWT) issued upon successful login. For security hardening, destructive operations such as password resets and account wipes are restricted to local CLI commands rather than public HTTP endpoints.

### Authentication & CLI Recovery Flow
This diagram maps authentication user interfaces to their backend handlers and CLI administrative safeguards.

```mermaid
graph LR
    subgraph "User Interaction (Natural Language Space)"
        LoginWeb["Web Login Interface"]
        PasswordRecovery["Password Recovery Guidance"]
        AccountWipe["Account Reset Request"]
    end

    subgraph "Code Entity Space"
        LoginPageCode["web/src/components/auth/LoginPage.tsx"]
        ResetPageCode["web/src/components/auth/ResetPasswordPage.tsx"]
        CLIAdmin["cli.go (nofx reset-password / reset-account)"]
    end

    LoginWeb --> LoginPageCode
    PasswordRecovery --> ResetPageCode
    AccountWipe --> CLIAdmin
```

Sources: [web/src/components/auth/LoginPage.tsx:40-47](), [web/src/components/auth/ResetPasswordPage.tsx:9-11]()

For details on registration controls, JWT configuration, and session management, see [Authentication & User Management](#2.3).

---

## Onboarding & Autopilot Quickstart

Once the system is running and you have logged in through the web terminal, the onboarding flow introduces new users to the interface. You can configure exchange credentials, link AI model providers, and launch your first automated trading session using the Autopilot preflight sequence.

For a complete walkthrough of the beginner onboarding flow, guest launch pages, and live trader activation, see [Onboarding & Autopilot Quickstart](#2.4).

Sources: [web/src/components/auth/LoginPage.tsx:1-65]()

---


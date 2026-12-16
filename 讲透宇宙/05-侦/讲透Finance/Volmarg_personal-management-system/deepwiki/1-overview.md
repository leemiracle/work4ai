<!-- source: DeepWiki mcp.deepwiki.com · repo Volmarg/personal-management-system · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [config/services.yaml](config/services.yaml)
- [docker-compose.yml](docker-compose.yml)
- [docker-first-run.sh](docker-first-run.sh)
- [docker/nginx/nginx.conf](docker/nginx/nginx.conf)
- [docker/php-fpm/Dockerfile](docker/php-fpm/Dockerfile)
- [docker/php-fpm/php.ini](docker/php-fpm/php.ini)
- [src/.preload.php](src/.preload.php)
- [src/Controller/Core/ConfigLoaders.php](src/Controller/Core/ConfigLoaders.php)
- [src/Controller/Core/Env.php](src/Controller/Core/Env.php)
- [src/Listeners/OnKernelRequestListener.php](src/Listeners/OnKernelRequestListener.php)
- [src/Security/LoginFormAuthenticator.php](src/Security/LoginFormAuthenticator.php)
- [src/Services/ConfigLoaders/ConfigLoaderSession.php](src/Services/ConfigLoaders/ConfigLoaderSession.php)
- [src/Services/ConfigLoaders/ConfigLoaderSystem.php](src/Services/ConfigLoaders/ConfigLoaderSystem.php)
- [src/Services/External/NotifierProxyLoggerService.php](src/Services/External/NotifierProxyLoggerService.php)
- [src/Services/Session/ExpirableSessionsService.php](src/Services/Session/ExpirableSessionsService.php)
- [src/assets/translations/en/modules.en.yaml](src/assets/translations/en/modules.en.yaml)
- [translations/messages.en.yaml](translations/messages.en.yaml)

</details>



This document provides a high-level overview of the Personal Management System (PMS), a self-hosted web application that serves as a central point for managing various types of personal data. It covers the system's purpose, architecture, modules, and key technical components.

## Purpose and Scope

Personal Management System is designed to consolidate personal information that would otherwise be scattered across various services and applications. It provides a unified interface for managing notes, passwords, files, contacts, schedules, financial records, and more—without relying on third-party cloud services. PMS is built with privacy in mind, allowing users to maintain full control of their data by self-hosting the application.

For detailed installation instructions, see [Deployment](#9), and for specific module documentation, refer to [Modules](#5).

Sources: [README.md:26-41]()

## System Architecture Overview

```mermaid
graph TD
    subgraph "Frontend Layer"
        UI["UI Components"]
        JS["JavaScript/TypeScript"]
        Assets["CSS/Images"]
    end
    
    subgraph "Symfony Framework"
        Controllers["Controller Layer"]
        Services["Service Layer"]
        DTOs["Data Transfer Objects"]
        Repositories["Repository Layer"]
    end
    
    subgraph "Security Layer"
        Auth["LoginFormAuthenticator"]
        Sessions["ExpirableSessionsService"]
        Lock["System Lock"]
        Listener["OnKernelRequestListener"]
    end
    
    subgraph "Database Layer"
        DB[(MariaDB)]
    end
    
    subgraph "Docker Environment"
        NginxServer["Nginx Server"]
        PhpFpm["PHP-FPM Container"]
        DBContainer["MariaDB Container"]
        Adminer["Adminer DB UI"]
    end
    
    UI --> JS
    JS --> Controllers
    Controllers --> Services
    Services --> Repositories
    Repositories --> DB
    
    Listener --> Auth
    Listener --> Sessions
    Listener --> Lock
    
    NginxServer --> PhpFpm
    PhpFpm --> Controllers
    DBContainer --> DB
    Adminer --> DBContainer
```

The Personal Management System follows a layered architecture based on the Symfony framework. The system is fully containerized with Docker, making deployment consistent across different environments.

Sources: [docker-compose.yml:1-35](), [config/services.yaml:1-103](), [src/Listeners/OnKernelRequestListener.php:1-373]()

## Core Components

### Application Configuration

PMS uses environment variables for configuration, stored in the `.env` file. These variables control:

- Application behavior (debug mode, demo mode, maintenance mode)
- Security settings (session lifetimes, IP restrictions)
- File storage paths
- Database connection
- External service integrations

The configuration is loaded through specialized ConfigLoader services that make settings available throughout the application.

```mermaid
graph LR
    EnvFile[".env File"] --> ConfigLoaders["ConfigLoader Services"]
    ConfigLoaders --> Security["ConfigLoaderSecurity"]
    ConfigLoaders --> Session["ConfigLoaderSession"]
    ConfigLoaders --> System["ConfigLoaderSystem"]
    
    Security --> AppServices["Application Services"]
    Session --> AppServices
    System --> AppServices
```

Sources: [.env:1-40](), [src/Controller/Core/Env.php:1-173](), [src/Controller/Core/ConfigLoaders.php:1-62]()

### Security System

PMS implements a multi-layered security approach:

1. **Authentication**: Standard username/password authentication through Symfony's security system
2. **Session Management**: Custom session expiration that automatically logs out inactive users
3. **System Lock**: A secondary password that protects sensitive resources
4. **Request Validation**: Every request is logged and validated for security purposes

```mermaid
graph TD
    Request["HTTP Request"] --> Listener["OnKernelRequestListener"]
    
    Listener --> ValidateRequest["1. Validate Request Type"]
    Listener --> CheckIP["2. Check IP Restrictions"]
    Listener --> CheckSession["3. Check Session Expiration"]
    
    CheckSession --> ExpiredSession{"Session Expired?"}
    ExpiredSession -->|Yes| Logout["Force Logout"]
    ExpiredSession -->|No| Continue["Continue Processing"]
    
    Continue --> CheckLock["4. Check System Lock"]
    CheckLock --> ResourceProtected{"Resource Protected?"}
    ResourceProtected -->|Yes| HasAccess{"Has Lock Access?"}
    ResourceProtected -->|No| ProcessRequest["Process Request"]
    
    HasAccess -->|Yes| ProcessRequest
    HasAccess -->|No| Redirect["Redirect to Dashboard"]
```

The system also features IP-based access restrictions, configurable through environment variables, providing an additional layer of security for self-hosted instances.

Sources: [src/Listeners/OnKernelRequestListener.php:32-373](), [src/Security/LoginFormAuthenticator.php:28-151](), [src/Services/Session/ExpirableSessionsService.php:25-214]()

### Module System

PMS is organized into functional modules, each addressing a specific aspect of personal data management:

| Module Category | Modules | Purpose |
|----------------|---------|---------|
| Core | Dashboard, Settings | Core system functionality and configuration |
| Files | Files, Images, Videos, Upload | Management of various file types |
| Personal Information | Notes, Contacts, Passwords | Storage of text-based personal information |
| Financial | Payments, Reports, Shopping | Financial tracking and planning |
| Planning | Todo/Goals, Schedules, Issues | Task and schedule management |
| Work | Job (Afterhours, Holidays) | Work-related tracking |
| Miscellaneous | Travels, Achievements | Additional personal data categories |

Each module typically consists of:
- One or more controllers in `src/Controller/Modules/[ModuleName]`
- Service classes for business logic
- Entity classes for database persistence
- JavaScript for UI interaction
- Template files for rendering

Sources: [README.md:55-76](), [translations/messages.en.yaml:1-240]()

## Docker Environment

PMS is containerized using Docker, making it easy to deploy and isolate. The Docker environment consists of:

1. **Nginx**: Web server that handles HTTP requests
2. **PHP-FPM**: PHP processor running in a separate container
3. **MariaDB**: Database server for data storage
4. **Adminer**: Web-based database management interface

The Docker configuration ensures that all dependencies are properly installed and that the system can be quickly deployed on any platform that supports Docker.

```mermaid
graph LR
    Client["Client Browser"] --> Nginx["Nginx:80"]
    
    subgraph "Docker Environment"
        Nginx --> PhpFpm["PHP-FPM:9000"]
        PhpFpm --> MariaDB["MariaDB"]
        Adminer["Adminer:8081"] --> MariaDB
    end
    
    subgraph "Storage Volumes"
        MariaDB --> DBVolume["./data"]
        PhpFpm --> AppFiles["./application"]
    end
```

Sources: [docker-compose.yml:1-35](), [docker/php-fpm/Dockerfile:1-35](), [docker/nginx/nginx.conf:1-26]()

## External Integrations

PMS includes integrations with external services for extended functionality:

1. **NotifierProxyLogger**: A service for sending notifications via email or Discord
2. **PMS-IO**: A bridge for synchronizing data with external services

These integrations are optional and can be configured through environment variables.

```mermaid
graph TD
    PMS["Personal Management System"] --> NPL["NotifierProxyLoggerBridge"]
    PMS --> PMSIO["PmsIoBridge"]
    
    NPL --> Email["Email Notifications"]
    NPL --> Discord["Discord Notifications"]
    
    PMSIO --> External["External PMS-IO Service"]
    
    subgraph "NPL Notification Types"
        Email --> Schedules["Schedule Reminders"]
        Discord --> Schedules
    end
```

Sources: [src/Services/External/NotifierProxyLoggerService.php:1-109](), [config/services.yaml:73-92]()

## Conclusion

Personal Management System provides a comprehensive solution for organizing personal data in a secure, self-hosted environment. Its modular architecture allows users to focus on the specific types of data they want to manage, while the Docker-based deployment ensures consistent operation across different environments.

For more detailed information about specific aspects of the system, refer to the other sections of this documentation.

---


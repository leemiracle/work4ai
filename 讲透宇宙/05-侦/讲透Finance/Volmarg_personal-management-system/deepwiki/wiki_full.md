# Page: Overview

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

# Page: Core Architecture

# Core Architecture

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
- [public/assets/app.css](public/assets/app.css)
- [public/assets/app.js](public/assets/app.js)
- [public/assets/manifest.json](public/assets/manifest.json)
- [public/assets/service-worker.js](public/assets/service-worker.js)
- [src/.preload.php](src/.preload.php)
- [src/Action/Modules/Issues/MyIssuesAction.php](src/Action/Modules/Issues/MyIssuesAction.php)
- [src/Controller/Core/ConfigLoaders.php](src/Controller/Core/ConfigLoaders.php)
- [src/Controller/Core/Env.php](src/Controller/Core/Env.php)
- [src/Controller/Core/Repositories.php](src/Controller/Core/Repositories.php)
- [src/Controller/Modules/Issues/MyIssuesController.php](src/Controller/Modules/Issues/MyIssuesController.php)
- [src/DTO/Modules/Issues/IssueCardDTO.php](src/DTO/Modules/Issues/IssueCardDTO.php)
- [src/Entity/Modules/Issues/MyIssue.php](src/Entity/Modules/Issues/MyIssue.php)
- [src/Entity/Modules/Issues/MyIssueProgress.php](src/Entity/Modules/Issues/MyIssueProgress.php)
- [src/Listeners/OnKernelRequestListener.php](src/Listeners/OnKernelRequestListener.php)
- [src/Migrations/Version20200425125908.php](src/Migrations/Version20200425125908.php)
- [src/Security/LoginFormAuthenticator.php](src/Security/LoginFormAuthenticator.php)
- [src/Services/ConfigLoaders/ConfigLoaderSession.php](src/Services/ConfigLoaders/ConfigLoaderSession.php)
- [src/Services/ConfigLoaders/ConfigLoaderSystem.php](src/Services/ConfigLoaders/ConfigLoaderSystem.php)
- [src/Services/External/NotifierProxyLoggerService.php](src/Services/External/NotifierProxyLoggerService.php)
- [src/Services/Session/ExpirableSessionsService.php](src/Services/Session/ExpirableSessionsService.php)
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts](src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts)
- [src/assets/scss/index.scss](src/assets/scss/index.scss)
- [src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss](src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss)
- [templates/modules/my-issues/components/my-issue-card.twig](templates/modules/my-issues/components/my-issue-card.twig)
- [templates/modules/my-schedules/my-schedules.twig](templates/modules/my-schedules/my-schedules.twig)

</details>



This document provides an overview of the core architecture of the Personal Management System (PMS). It describes the fundamental components, their interactions, and the overall system design. For specific details about the frontend implementation, see [Frontend Architecture](#2.1) and for backend details, see [Backend Architecture](#2.2).

## Overview

Personal Management System is a modular web application built with Symfony 5.x that serves as a central point for managing personal data. The system follows a typical layered architecture pattern while implementing a modular approach to organize different functionalities.

```mermaid
flowchart TD
    subgraph "Client Layer"
        Browser["Web Browser (Chrome)"]
    end
    
    subgraph "Frontend Layer"
        Assets["Assets (JS/CSS)"]
        UI["UI Components"]
        ServiceWorker["Service Worker"]
    end
    
    subgraph "Backend Layer"
        Controller["Controllers"]
        Service["Services"]
        Repository["Repositories"]
        Entity["Entities"]
        Listener["Event Listeners"]
    end
    
    subgraph "Persistence Layer"
        Database["MariaDB"]
    end
    
    subgraph "Infrastructure"
        Docker["Docker Environment"]
        Nginx["Nginx Server"]
        PhpFpm["PHP-FPM"]
        Adminer["Adminer UI"]
    end
    
    Browser <--> Nginx
    Nginx <--> PhpFpm
    PhpFpm <--> Controller
    Controller <--> Service
    Service <--> Repository
    Repository <--> Entity
    Entity <--> Database
    Listener <--> Controller
    Assets <--> UI
    UI <--> Controller
    ServiceWorker <--> Browser
    Adminer <--> Database
    Docker --> Nginx
    Docker --> PhpFpm
    Docker --> Database
    Docker --> Adminer
```

Sources:
- [docker-compose.yml:1-35]()
- [docker/php-fpm/Dockerfile:1-35]()
- [src/Controller/Core/Repositories.php:1-356]()
- [public/assets/app.js:1-5]()
- [public/assets/app.css:1-50]()
- [public/assets/service-worker.js:1-20]()

## Core Components

### Application Class

The `Application` class serves as the central service that provides access to various components of the system. It functions as a service locator pattern implementation, offering convenient access to repositories, controllers, services, and configuration loaders.

```mermaid
classDiagram
    class Application {
        +repositories: Repositories
        +controllers: Controllers
        +configLoaders: ConfigLoaders
        +translator: Translator
        +getCurrentlyLoggedInUser(): User
        +logoutCurrentlyLoggedInUser(): void
    }
    
    class Repositories {
        +myNotesRepository: MyNotesRepository
        +myContactRepository: MyContactRepository
        +myPasswordsRepository: MyPasswordsRepository
        +myScheduleRepository: MyScheduleRepository
        +findOneById(entityId, repositoryName): Entity
        +saveEntity(entity): void
        +deleteEntity(entity): void
    }
    
    class Controllers {
        +getMyIssuesController(): MyIssuesController
        +getMyNotesController(): MyNotesController
        +getMySchedulesController(): MySchedulesController
    }
    
    class ConfigLoaders {
        +getConfigLoaderSecurity(): ConfigLoaderSecurity
        +getConfigLoaderSession(): ConfigLoaderSession
        +getConfigLoaderSystem(): ConfigLoaderSystem
    }
    
    Application --> Repositories
    Application --> Controllers
    Application --> ConfigLoaders
```

Sources:
- [src/Controller/Core/Repositories.php:75-357]()
- [src/Controller/Core/ConfigLoaders.php:1-15]()
- [src/Controller/Modules/Issues/MyIssuesController.php:20-35]()

### Request Handling Flow

The request handling flow starts with the `OnKernelRequestListener` which intercepts all incoming requests and performs security checks, session management, and resource locking before passing the request to the appropriate controller.

```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant Nginx as "Nginx"
    participant Kernel as "Symfony Kernel"
    participant Listener as "OnKernelRequestListener"
    participant Security as "Security Layer"
    participant Controller as "Controller"
    participant Repository as "Repository"
    participant Database as "Database"
    
    Client->>Nginx: HTTP Request
    Nginx->>Kernel: Forward Request
    Kernel->>Listener: onRequest()
    Listener->>Listener: handleSessionsLifetimes()
    Listener->>Listener: logRequest()
    Listener->>Listener: blockRequestTypes()
    Listener->>Listener: blockIp()
    Listener->>Listener: handleAnnotations()
    Listener->>Security: Authentication Check
    Security->>Listener: Authentication Result
    
    alt If Not Authenticated
        Listener->>Client: Redirect to Login
    else If Authenticated
        Listener->>Controller: Process Request
        Controller->>Repository: Data Access
        Repository->>Database: Query
        Database->>Repository: Result
        Repository->>Controller: Data
        Controller->>Client: Response
    end
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:32-107]()
- [src/Security/LoginFormAuthenticator.php:1-10]()

### Environment Configuration

The system uses environment variables stored in `.env` files for configuration. The `Env` class provides a centralized way to access these configuration values throughout the application.

```mermaid
classDiagram
    class Env {
        +getUploadDirs(): array
        +getUploadDir(): string
        +getImagesUploadDir(): string
        +getVideoUploadDir(): string
        +getMiniaturesUploadDir(): string
        +getFilesUploadDir(): string
        +getDatabaseUrl(): string
        +isGuide(): bool
        +isDemo(): bool
        +isMaintenance(): bool
        +getDatabaseCredentials(): DatabaseCredentialsDTO
    }
    
    class DatabaseCredentialsDTO {
        -databaseLogin: string
        -databasePassword: string
        -databaseHost: string
        -databasePort: string
        -databaseName: string
        +setDatabaseLogin(string): void
        +getDatabaseLogin(): string
        +setDatabasePassword(string): void
        +getDatabasePassword(): string
        +setDatabaseHost(string): void
        +getDatabaseHost(): string
        +setDatabasePort(string): void
        +getDatabasePort(): string
        +setDatabaseName(string): void
        +getDatabaseName(): string
    }
    
    Env ..> DatabaseCredentialsDTO
```

Sources:
- [src/Controller/Core/Env.php:1-173]()
- [.env:1-40]()

### Repository System

The repository system is managed through the `Repositories` class, which serves as a central point for accessing all entity repositories. It provides methods for common operations such as finding, saving, and deleting entities.

```mermaid
flowchart TD
    subgraph "Repository Layer"
        Repositories["Repositories Class"]
        
        subgraph "Module-Specific Repositories"
            NotesRepo["MyNotesRepository"]
            PasswordsRepo["MyPasswordsRepository"]
            ContactsRepo["MyContactRepository"]
            IssuesRepo["MyIssueRepository"]
            SchedulesRepo["MyScheduleRepository"]
            FilesRepo["FilesTagsRepository"]
        end
        
        EntityValidator["EntityValidatorService"]
    end
    
    subgraph "Entity Layer"
        MyNote["MyNotes Entity"]
        MyPassword["MyPasswords Entity"]
        MyContact["MyContact Entity"]
        MyIssue["MyIssue Entity"]
        MySchedule["MySchedule Entity"]
        FileTag["FileTag Entity"]
    end
    
    subgraph "Database Layer"
        DB["MariaDB"]
    end
    
    Repositories --> NotesRepo
    Repositories --> PasswordsRepo
    Repositories --> ContactsRepo
    Repositories --> IssuesRepo
    Repositories --> SchedulesRepo
    Repositories --> FilesRepo
    
    Repositories --> EntityValidator
    
    NotesRepo --> MyNote
    PasswordsRepo --> MyPassword
    ContactsRepo --> MyContact
    IssuesRepo --> MyIssue
    SchedulesRepo --> MySchedule
    FilesRepo --> FileTag
    
    MyNote --> DB
    MyPassword --> DB
    MyContact --> DB
    MyIssue --> DB
    MySchedule --> DB
    FileTag --> DB
```

Sources:
- [src/Controller/Core/Repositories.php:75-357]()
- [src/Entity/Modules/Issues/MyIssue.php:1-50]()
- [src/Entity/Modules/Issues/MyIssueProgress.php:1-15]()

### Session Management

The session management system is handled by the `ExpirableSessionsService`, which provides functionality for working with session data that expires after a certain period of inactivity. This is used for features like system locking and automatic logout.

```mermaid
classDiagram
    class ExpirableSessionsService {
        +KEY_SESSIONS_KEYS_LIFETIMES: string
        +KEY_SESSION_SYSTEM_LOCK_LIFETIME: string
        +KEY_SESSION_USER_LOGIN_LIFETIME: string
        +KEY_SESSION_ALL_SESSION_KEY: string
        +hasExpirableSession(sessionKey): bool
        +handleSessionExpiration(request): void
        +createExpirableSession(sessionKey, lifetime): void
        +removeExpirableSession(sessionKey): void
        +getAllSessionsLifetimeDtos(): AllSessionsKeysLifetimesVO
    }
    
    class AllSessionsKeysLifetimesVO {
        -sessionsLifetimes: array
        +addSessionLifetimeVo(SingleSessionKeyLifetimeVO): void
        +getSessionsLifetimes(): array
    }
    
    class SingleSessionKeyLifetimeVO {
        -sessionKey: string
        -lifetime: int
        -lastUpdateTimestamp: int
        +getSessionKey(): string
        +getLifetime(): int
        +getLastUpdateTimestamp(): int
    }
    
    ExpirableSessionsService --> AllSessionsKeysLifetimesVO
    AllSessionsKeysLifetimesVO --> SingleSessionKeyLifetimeVO
```

Sources:
- [src/Services/Session/ExpirableSessionsService.php:1-40]()
- [src/Listeners/OnKernelRequestListener.php:100-120]()

### Module System

The system is organized into modules, each representing a specific functionality (e.g., Notes, Passwords, Contacts). Each module has its own controllers, entities, and repositories.

```mermaid
flowchart TD
    subgraph "Core"
        ModulesController["ModulesController"]
        Application["Application"]
        Repositories["Repositories"]
    end
    
    subgraph "Modules"
        NotesModule["Notes Module"]
        PasswordsModule["Passwords Module"]
        ContactsModule["Contacts Module"]
        IssuesModule["Issues Module"]
        SchedulesModule["Schedules Module"]
        FilesModule["Files Module"]
        ImagesModule["Images Module"]
        VideosModule["Videos Module"]
        TodoModule["Todo Module"]
        PaymentsModule["Payments Module"]
    end
    
    ModulesController --> NotesModule
    ModulesController --> PasswordsModule
    ModulesController --> ContactsModule
    ModulesController --> IssuesModule
    ModulesController --> SchedulesModule
    ModulesController --> FilesModule
    ModulesController --> ImagesModule
    ModulesController --> VideosModule
    ModulesController --> TodoModule
    ModulesController --> PaymentsModule
    
    Application --> ModulesController
    Application --> Repositories
```

Sources:
- [src/Action/Modules/Issues/MyIssuesAction.php:1-30]()
- [src/Controller/Modules/Issues/MyIssuesController.php:1-30]()
- [templates/modules/my-issues/components/my-issue-card.twig:1-30]()
- [templates/modules/my-schedules/my-schedules.twig:1-20]()

### Security Layer

The security layer is responsible for authentication, authorization, and protecting system resources. It includes features like system locking, IP restrictions, and expirable sessions.

```mermaid
flowchart TD
    subgraph "Security Layer"
        LoginFormAuthenticator["LoginFormAuthenticator"]
        OnKernelRequestListener["OnKernelRequestListener"]
        ExpirableSessionsService["ExpirableSessionsService"]
        LockedResourceController["LockedResourceController"]
    end
    
    subgraph "Configuration"
        ConfigLoaderSecurity["ConfigLoaderSecurity"]
        ConfigLoaderSession["ConfigLoaderSession"]
    end
    
    subgraph "Entities"
        User["User Entity"]
        LockedResource["LockedResource Entity"]
    end
    
    LoginFormAuthenticator --> User
    OnKernelRequestListener --> ExpirableSessionsService
    OnKernelRequestListener --> ConfigLoaderSecurity
    LockedResourceController --> LockedResource
    ExpirableSessionsService --> ConfigLoaderSession
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:32-120]()
- [src/Security/LoginFormAuthenticator.php:1-10]()
- [src/Services/Session/ExpirableSessionsService.php:1-40]()
- [src/Services/ConfigLoaders/ConfigLoaderSecurity.php:1-10]()
- [src/Services/ConfigLoaders/ConfigLoaderSession.php:1-10]()

## Data Flow

The following diagram illustrates the general data flow within the Personal Management System:

```mermaid
flowchart LR
    User["User"] --> Browser["Web Browser"]
    
    Browser --> Request["HTTP Request"]
    Request --> OnKernelRequestListener["OnKernelRequestListener"]
    
    OnKernelRequestListener --> Security["Security Checks"]
    Security --> Controller["Controller"]
    
    Controller --> Service["Service Layer"]
    Service --> Repository["Repository Layer"]
    Repository --> EntityManager["Entity Manager"]
    EntityManager --> Database["MariaDB Database"]
    
    Database --> EntityManager
    EntityManager --> Repository
    Repository --> Service
    Service --> Controller
    Controller --> Response["HTTP Response"]
    Response --> Browser
    Browser --> User
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:100-120]()
- [src/Controller/Core/Repositories.php:100-200]()
- [src/Controller/Modules/Issues/MyIssuesController.php:20-50]()

## Docker Environment

The system is containerized using Docker, with separate containers for the web server (Nginx), PHP-FPM, database (MariaDB), and database administration (Adminer).

```mermaid
flowchart LR
    User["User"] --> Nginx["Nginx Container (Port 8001)"]
    Nginx --> PhpFpm["PHP-FPM Container"]
    PhpFpm --> Mariadb["MariaDB Container"]
    User --> Adminer["Adminer Container (Port 8081)"]
    Adminer --> Mariadb
```

Sources:
- [docker-compose.yml:1-35]()
- [docker/php-fpm/Dockerfile:1-35]()
- [docker/php-fpm/php.ini:1-6]()

## Integration with External Services

The system includes integration with external services like NotifierProxyLogger (NPL) for notifications and PMS-IO for data synchronization.

```mermaid
flowchart TD
    PMS["Personal Management System"] --> NPL["NotifierProxyLogger"]
    PMS --> PmsIo["PMS-IO Service"]
    
    NPL --> Email["Email Notifications"]
    NPL --> Discord["Discord Notifications"]
    
    PmsIo --> ExternalStorage["External Data Storage"]
```

Sources:
- [src/Services/External/NotifierProxyLoggerService.php:1-50]()
- [config/services.yaml:73-92]()

## Configuration System

The configuration system uses environment variables and Symfony's configuration system to manage application settings.

```mermaid
flowchart TD
    DotEnv[".env File"] --> EnvClass["Env Class"]
    EnvClass --> ConfigLoaders["ConfigLoaders"]
    
    ConfigLoaders --> ConfigLoaderSecurity["ConfigLoaderSecurity"]
    ConfigLoaders --> ConfigLoaderSession["ConfigLoaderSession"]
    ConfigLoaders --> ConfigLoaderSystem["ConfigLoaderSystem"]
    
    ConfigLoaderSecurity --> SecuritySettings["Security Settings"]
    ConfigLoaderSession --> SessionSettings["Session Settings"]
    ConfigLoaderSystem --> SystemSettings["System Settings"]
```

Sources:
- [src/Controller/Core/Env.php:1-173]()
- [.env:1-40]()
- [config/services.yaml:6-13]()
- [src/Services/ConfigLoaders/ConfigLoaderSession.php:1-10]()
- [src/Services/ConfigLoaders/ConfigLoaderSecurity.php:1-10]()
- [src/Services/ConfigLoaders/ConfigLoaderSystem.php:1-10]()

## Conclusion

The Personal Management System follows a modular, layered architecture based on the Symfony framework. Its core components are designed to work together to provide a comprehensive system for managing personal data while ensuring security and flexibility. The Docker-based deployment makes it portable and easy to set up in different environments.

For more details about specific aspects of the system, see the following wiki pages:
- [Frontend Architecture](#2.1)
- [Backend Architecture](#2.2)
- [Navigation System](#2.3)
- [File Management System](#3)
- [Calendar and Scheduling](#4)
- [Modules](#5)
- [Security and Configuration](#7)

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/packages/framework.yaml](config/packages/framework.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/assets/app.css](public/assets/app.css)
- [public/assets/app.js](public/assets/app.js)
- [public/assets/manifest.json](public/assets/manifest.json)
- [public/assets/service-worker.js](public/assets/service-worker.js)
- [src/Form/Modules/Passwords/MyPasswordsType.php](src/Form/Modules/Passwords/MyPasswordsType.php)
- [src/Form/Type/PasswordpreviewType.php](src/Form/Type/PasswordpreviewType.php)
- [src/Kernel.php](src/Kernel.php)
- [src/assets/scripts/Initializer.ts](src/assets/scripts/Initializer.ts)
- [src/assets/scripts/core/SystemInformationReader.ts](src/assets/scripts/core/SystemInformationReader.ts)
- [src/assets/scripts/core/ajax/Ajax.ts](src/assets/scripts/core/ajax/Ajax.ts)
- [src/assets/scripts/core/ajax/AjaxEvents.ts](src/assets/scripts/core/ajax/AjaxEvents.ts)
- [src/assets/scripts/core/ui/Actions/CreateAction.ts](src/assets/scripts/core/ui/Actions/CreateAction.ts)
- [src/assets/scripts/core/ui/Actions/RemoveAction.ts](src/assets/scripts/core/ui/Actions/RemoveAction.ts)
- [src/assets/scripts/core/ui/Actions/UpdateAction.ts](src/assets/scripts/core/ui/Actions/UpdateAction.ts)
- [src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts](src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts)
- [src/assets/scripts/core/ui/Ui.ts](src/assets/scripts/core/ui/Ui.ts)
- [src/assets/scripts/core/ui/list.js](src/assets/scripts/core/ui/list.js)
- [src/assets/scripts/index.js](src/assets/scripts/index.js)
- [src/assets/scripts/libs/datatable/DataTable.ts](src/assets/scripts/libs/datatable/DataTable.ts)
- [src/assets/scripts/libs/generate-password/GeneratePassword.ts](src/assets/scripts/libs/generate-password/GeneratePassword.ts)
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts](src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts)
- [src/assets/scss/index.scss](src/assets/scss/index.scss)
- [src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss](src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss)
- [templates/blank.html.twig](templates/blank.html.twig)
- [templates/core/form-types/passwordpreview/passwordpreview.html.twig](templates/core/form-types/passwordpreview/passwordpreview.html.twig)
- [templates/modules/my-notes/components/note-edit-modal.html.twig](templates/modules/my-notes/components/note-edit-modal.html.twig)
- [templates/modules/my-schedules/my-schedules.twig](templates/modules/my-schedules/my-schedules.twig)
- [templates/page-elements/components/dialogs/bodies/preview-issue-details.twig](templates/page-elements/components/dialogs/bodies/preview-issue-details.twig)
- [templates/page-elements/components/forms/preview-password.twig](templates/page-elements/components/forms/preview-password.twig)
- [templates/page-elements/components/messages/messages.twig](templates/page-elements/components/messages/messages.twig)
- [templates/page-elements/components/system-information.twig](templates/page-elements/components/system-information.twig)

</details>



This document provides a technical overview of the Personal Management System's frontend architecture, focusing on how the JavaScript codebase is organized, initialized, and how components interact. For information about the backend structure, see [Backend Architecture](#2.2).

## Core Architecture Overview

The frontend of the Personal Management System is built on a modular architecture that leverages several key technologies including jQuery, Bootstrap, and custom TypeScript/JavaScript components. The system uses modern JavaScript features while maintaining compatibility through webpack bundling.

```mermaid
graph TD
    A["Frontend Architecture"] --> B["Initialization Process"]
    A --> C["Core JavaScript Components"]
    A --> D["Module-specific Components"]
    A --> E["UI Components & Libraries"]
    A --> F["Data Transfer/Processing"]
    
    B --> B1["Initializer"]
    B --> B2["One-time Initialization"]
    B --> B3["On-demand Reinitialization"]
    
    C --> C1["Ajax Handlers"]
    C --> C2["UI Events"]
    C --> C3["Action Handlers"]
    C --> C4["Utility Services"]
    
    D --> D1["Files Management"]
    D --> D2["Notes"]
    D --> D3["Todo"]
    D --> D4["Schedule"]
    
    E --> E1["Dialogs"]
    E --> E2["DataTables"]
    E --> E3["TinyMCE"]
    E --> E4["Calendars"]
    
    F --> F1["Data Processors"]
    F --> F2["DTOs"]
    F --> F3["Ajax Events"]
```

Sources: [src/assets/scripts/Initializer.ts:56-245](), [src/assets/scripts/index.js:1-5](), [package.json:64-133]()

## Initialization Process

The frontend initialization begins with the document ready event, which triggers the `Initializer` class. This class serves as the entry point for all frontend functionality.

```mermaid
sequenceDiagram
    participant DOM as "Document"
    participant Init as "Initializer"
    participant Core as "Core Components"
    participant Libs as "Libraries"
    participant Modules as "Module Components"
    
    DOM->>Init: document.ready()
    activate Init
    Init->>Init: fullInitialization()
    Init->>Init: initializeLogic()
    
    Init->>Libs: Initialize Libraries
    Note over Libs: ApexCharts, TinyMCE, DataTable, etc.
    
    Init->>Core: Initialize Core Components
    Note over Core: Dialogs, Search, Ajax Events
    
    Init->>Modules: Initialize Module Components
    Note over Modules: Files, Notes, Payments, etc.
    
    Init->>Init: oneTimeInit()
    Init->>DOM: Attach Window Events
    Init->>DOM: Attach Document Events
    Init->>DOM: Initialize SearchBar
    Init->>DOM: Initialize Scrollbar
    Init->>DOM: Handle First-time Login
    deactivate Init
```

The initialization process consists of two main phases:

1. **Main Logic Initialization** (`initializeLogic()`)
   - Initializes all library components (ApexCharts, TinyMCE, DataTable, etc.)
   - Initializes UI components (Dialogs, Sidebars, etc.)
   - Initializes module-specific components (Files, Notes, Payments, etc.)
   - Sets up Ajax events and data processors

2. **One-time Initialization** (`oneTimeInit()`)
   - Initializes components that should only be initialized once
   - Attaches window and document event handlers
   - Sets up persistent UI elements like the search bar and scrollbar
   - Handles first-time login scenarios

Sources: [src/assets/scripts/Initializer.ts:62-189]()

## Core Components

### Initializer

The `Initializer` class is the central hub for the frontend. It:

1. Initializes all necessary components
2. Provides methods for reinitializing components after Ajax calls
3. Orchestrates the entire frontend lifecycle

```typescript
public fullInitialization(): void {
    this.initializeLogic();
    this.oneTimeInit();
}

public reinitializeLogic(): void {
    this.initializeLogic();
}
```

Sources: [src/assets/scripts/Initializer.ts:162-166](), [src/assets/scripts/Initializer.ts:154-157]()

### Ajax System

The Ajax system consists of two main classes:

1. **Ajax**: Core class that provides methods for making Ajax requests
2. **AjaxEvents**: Handles UI events that trigger Ajax calls

A key feature is the module content loading system, which loads page content dynamically without full page reloads:

```typescript
public loadModuleContentByUrl(url:string, callbackAfterInsertingTemplate:Function = undefined, showMessages:boolean = false, callbackAfterReinitialize:Function = undefined): void {
    // Load content via Ajax and update the main content area
    // Reinitialize necessary components
    // Update browser history
}
```

Sources: [src/assets/scripts/core/ajax/AjaxEvents.ts:94-159]()

### Action Handlers

The system uses a set of specialized action handlers to manage different types of user interactions:

1. **CreateAction**: Handles creation of new records
2. **UpdateAction**: Handles updating existing records
3. **RemoveAction**: Handles removing records
4. **EditViaTinyMceAction**: Specialized action for editing via TinyMCE
5. **CopyToClipboardAction**: Utility action for copying to clipboard

Each action handler follows a similar pattern of attaching event listeners and processing data through a consistent pipeline.

Sources: [src/assets/scripts/core/ui/Actions/CreateAction.ts:13-109](), [src/assets/scripts/core/ui/Actions/UpdateAction.ts:12-168](), [src/assets/scripts/core/ui/Actions/RemoveAction.ts:14-127]()

## Data Processing Architecture

The system uses a sophisticated data processing architecture that handles transforming UI interactions into backend requests and processing responses.

```mermaid
graph TD
    A["User Action"] --> B["Action Handler"]
    B --> C["Data Processor"]
    C --> D["Data Processor DTO"]
    D --> E["Ajax Request"]
    E --> F["Backend"]
    F --> G["Ajax Response"]
    G --> H["Ajax Response DTO"]
    H --> I["UI Update"]

    C -->|"Choose"| J["Entity Processor"]
    C -->|"Choose"| K["Special Action Processor"]
    
    J --> L["Entity-specific Logic"]
    K --> M["Action-specific Logic"]
    
    L --> D
    M --> D
```

### Data Processors

The `DataProcessorLoader` class dynamically selects the appropriate processor based on the entity type or action type:

```typescript
public static getCreateDataProcessorDto(processorType: string, processorName: string, $baseElement?: JQuery<HTMLElement>): DataProcessorDto|null {
    // Dynamically select and execute the appropriate processor
}
```

This approach allows for extensible, maintainable code with specialized processors for each entity or action type.

Sources: [src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts:24-130](), [src/assets/scripts/core/ui/Actions/CreateAction.ts:54-58]()

## UI Components

### Dialog System

The dialog system provides a standardized way to display modal dialogs throughout the application. It includes:

1. Dialog builders for different types of dialogs
2. Standardized dialog behavior and styling
3. Integration with data processors for dialog-based actions

### DataTables Integration

The system uses jQuery DataTables for displaying tabular data with features like:

1. Sorting and filtering
2. Pagination
3. Dynamic row addition/removal
4. AJAX data loading

```typescript
public init() {
    let allTables = $('table.data-table');
    allTables.each((index, table) => {
        this.initDataTable(table);
    });
}
```

Sources: [src/assets/scripts/libs/datatable/DataTable.ts:1-19]()

### Password Management UI

The system includes specialized UI components for password management, including:

1. Password preview functionality
2. Password strength indicators
3. Password generation capabilities

```html
<div class="input-group-append">
    <span class="input-group-text input-group-appended-element"
          data-toggle="password"
          data-generate-password-on-click
          data-target-input-selector=".password-input">
        <i class="fas fa-key"></i>
    </span>
</div>
```

Sources: [templates/page-elements/components/forms/preview-password.twig:22-36](), [src/Form/Type/PasswordpreviewType.php:11-37](), [src/assets/scripts/libs/generate-password/GeneratePassword.ts:1-14]()

## Module-Specific Components

### Calendar and Scheduling

The system uses TUI Calendar for scheduling functionality, with custom integration:

```typescript
public init(){
    let $allElementsToHandle = $("[" + this.DATA_ATTRIBUTE_IS_TUI_CALENDAR + "]");
    if(!DomElements.doElementsExists($allElementsToHandle)){
        return;
    }
    this.handleAllCalendarDomElements($allElementsToHandle);
    this.handleCalendarSettingsModal();
}
```

The calendar integration includes:
- Event creation/editing/deletion
- Calendar views (day, week, month)
- Color-coding and categorization
- Reminder functionality

Sources: [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:35-112](), [templates/modules/my-schedules/my-schedules.twig:1-21](), [src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss:1-61]()

## Styling Architecture

The styling system uses SCSS with a modular approach:

```scss
// Core styles
@import 'libs/mdb/scss/mdb.lite.scss';
@import 'ui/buttons.scss';

// Library customizations
@import 'libs/customization-for-liblaries/tinymce';
@import 'libs/customization-for-liblaries/bootstrap-notification';
@import 'libs/customization-for-liblaries/bootstrap-select';

// Module-specific styles
@import 'ui/pages/my-notes.scss';
@import 'ui/pages/my-payments.scss';
@import 'ui/pages/my-schedule.scss';

// Themes
@import "themes/dark";
```

The SCSS organization follows the component structure, with:
1. Core UI styles
2. Library customizations
3. Module-specific styles
4. Theme variations

Sources: [src/assets/scss/index.scss:1-85]()

## Frontend-Backend Communication

The communication between frontend and backend is primarily handled through AJAX requests using standardized patterns:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Ajax
    participant Backend
    participant DB as "Database"
    
    User->>Frontend: User Action (e.g., click button)
    Frontend->>Ajax: Create Ajax Request
    Ajax->>Backend: Send POST/GET Request
    Backend->>DB: Process Request
    DB->>Backend: Return Data
    Backend->>Ajax: Return AjaxResponseDto
    Ajax->>Frontend: Process Response
    Frontend->>User: Update UI
    
    note over Ajax,Backend: Communication via AjaxResponseDto
```

### Response Structure

All AJAX responses follow a standardized format defined in `AjaxResponseDto`:

1. Success/failure indicator
2. Message for user feedback
3. Optional template for replacing content
4. Optional data bag for structured data
5. Optional redirect information

This standardized response format enables consistent handling of different response types throughout the application.

### Page Loading Mechanism

The system uses a specialized page loading mechanism that:

1. Loads content via AJAX
2. Updates browser history
3. Reinitializes necessary components
4. Maintains sidebar state

```typescript
public loadModuleContentByUrl(url:string, callbackAfterInsertingTemplate:Function = undefined, showMessages:boolean = false, callbackAfterReinitialize:Function = undefined): void {
    // ... loading logic
    
    // After loading content
    _this.initializer.reinitializeLogic();
    Loader.hideMainLoader();
    clearTimeout(showLoaderTimeout);
    history.pushState({}, null, url);
    Sidebars.markCurrentMenuElementAsActive();
    _this.uiUtils.keepUploadBasedMenuOpen();
    MasonryGallery.init();
}
```

Sources: [src/assets/scripts/core/ajax/AjaxEvents.ts:94-159]()

## Build System

The frontend build system uses webpack with Encore to compile, bundle, and optimize assets:

1. TypeScript compilation
2. SCSS processing
3. Asset bundling
4. Service worker generation
5. Asset fingerprinting for cache busting

The compiled assets are stored in the `public/assets` directory with a manifest file for reference.

Sources: [package.json:6-16](), [public/assets/manifest.json:1-38](), [public/assets/service-worker.js:1]()

## Conclusion

The frontend architecture of the Personal Management System is built on a modular, component-based approach that allows for flexibility and maintainability. The Initializer class serves as the central hub, orchestrating the initialization and reinitialization of various components. The data processing architecture provides a consistent pattern for handling user interactions and communicating with the backend. The UI components and libraries are integrated to provide a rich user experience while maintaining consistency throughout the application.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/bundles.php](config/bundles.php)
- [config/packages/doctrine_migrations.yaml](config/packages/doctrine_migrations.yaml)
- [src/Action/Modules/Issues/MyIssuesAction.php](src/Action/Modules/Issues/MyIssuesAction.php)
- [src/Command/Crons/CronTransferDataToPmsIoCommand.php](src/Command/Crons/CronTransferDataToPmsIoCommand.php)
- [src/Controller/Core/Repositories.php](src/Controller/Core/Repositories.php)
- [src/Controller/Modules/Issues/MyIssuesController.php](src/Controller/Modules/Issues/MyIssuesController.php)
- [src/DTO/Modules/Issues/IssueCardDTO.php](src/DTO/Modules/Issues/IssueCardDTO.php)
- [src/Entity/Modules/Issues/MyIssue.php](src/Entity/Modules/Issues/MyIssue.php)
- [src/Entity/Modules/Issues/MyIssueProgress.php](src/Entity/Modules/Issues/MyIssueProgress.php)
- [src/Migrations/Version20190717144649.php](src/Migrations/Version20190717144649.php)
- [src/Migrations/Version20190824131917.php](src/Migrations/Version20190824131917.php)
- [src/Migrations/Version20191016201101.php](src/Migrations/Version20191016201101.php)
- [src/Migrations/Version20191102073301.php](src/Migrations/Version20191102073301.php)
- [src/Migrations/Version20191108195910.php](src/Migrations/Version20191108195910.php)
- [src/Migrations/Version20191110042650.php](src/Migrations/Version20191110042650.php)
- [src/Migrations/Version20200425125908.php](src/Migrations/Version20200425125908.php)
- [src/Migrations/Version20200912025220.php](src/Migrations/Version20200912025220.php)
- [src/Migrations/Version20201018124944.php](src/Migrations/Version20201018124944.php)
- [src/Migrations/Version20210206111443.php](src/Migrations/Version20210206111443.php)
- [src/Migrations/Version20210220131953.php](src/Migrations/Version20210220131953.php)
- [src/Migrations/Version20210325042731.php](src/Migrations/Version20210325042731.php)
- [src/Services/External/PmsIoService.php](src/Services/External/PmsIoService.php)
- [symfony.lock](symfony.lock)
- [templates/modules/my-issues/components/my-issue-card.twig](templates/modules/my-issues/components/my-issue-card.twig)

</details>



This page documents the backend architecture of the Personal Management System (PMS), explaining the core components, patterns, and flow of data within the server-side codebase. For information about the frontend architecture, see [Frontend Architecture](#2.1).

## Overview

The Personal Management System backend is built on the Symfony framework (v5.0+) using a modular architecture that follows standard Symfony patterns with some custom extensions. The system uses Doctrine ORM for database interaction, implements a repository pattern for data access, and provides various services to handle specific functionality.

```mermaid
graph TD
    subgraph "Request Handling"
        A["HTTP Request"] --> B["Symfony Kernel"]
        B --> C["Controllers"]
    end
    
    subgraph "Business Logic"
        C --> D["Services"]
        D --> E["Repositories"]
    end
    
    subgraph "Data Access"
        E --> F["Doctrine ORM"]
        F --> G["MariaDB Database"]
    end
    
    subgraph "External Integration"
        D --> H["PmsIoBridge"]
        H --> I["External PMS-IO Service"]
    end
```

Sources: [composer.json:20-66](), [symfony.lock:1-694](), [config/bundles.php:1-18]()

## Core Components

### Symfony Framework Integration

The system is built on Symfony 5.0+, utilizing its core components including:

- Routing
- Security
- Forms
- Doctrine ORM
- Twig templating
- Translation
- Console commands

The application follows standard Symfony practices, with controllers handling HTTP requests, services encapsulating business logic, and repositories managing data access.

Sources: [composer.json:20-66](), [symfony.lock:1-694]()

### Database Management

The system uses Doctrine ORM with MariaDB as the database engine. Database schema is managed through Doctrine migrations, with the migration files stored in the `src/Migrations` directory.

```mermaid
graph LR
    A["Doctrine Migrations"] --> B["Schema Management"]
    B --> C["Database Schema"]
    C --> D["Entity Mapping"]
    D --> E["Doctrine ORM"]
    E --> F["Database Queries"]
```

Sources: [config/packages/doctrine_migrations.yaml:1-3](), [src/Migrations/Version20190717144649.php:1-56](), [src/Migrations/Version20210220131953.php:1-139]()

### Repository Pattern

The system implements a repository pattern for data access, with a centralized `Repositories` class that provides access to all repositories. This class serves as a facade for accessing entity repositories throughout the application.

```mermaid
graph TD
    A["Controllers"] --> B["Repositories Class"]
    B --> C1["MyNotesRepository"]
    B --> C2["MyIssueRepository"]
    B --> C3["MyContactRepository"]
    B --> C4["...Other Repositories"]
    C1 --> D["EntityManager"]
    C2 --> D
    C3 --> D
    C4 --> D
    D --> E["Database"]
```

The `Repositories` class provides common methods for all repositories:
- `deleteById()`: Soft-deletes entities by ID
- `update()`: Updates entities based on request parameters
- `createAndSaveEntityForEntityClassAndArrayOfParameters()`: Creates new entities

Sources: [src/Controller/Core/Repositories.php:1-446](), [src/Controller/Core/Repositories.php:447-739]()

## Entity Architecture

### Entity Hierarchy

Entities in the system follow a consistent pattern, implementing various interfaces based on their functionality:

- `EntityInterface`: Base interface for all entities
- `SoftDeletableEntityInterface`: Interface for entities that support soft deletion
- `ModuleMainEntityInterface`: Interface for main module entities
- Specialized interfaces for specific relationships (e.g., `RelatesToMyTodoInterface`)

```mermaid
classDiagram
    class EntityInterface {
        +getId() int
    }
    class SoftDeletableEntityInterface {
        +isDeleted() bool
        +setDeleted(bool) void
    }
    class ModuleMainEntityInterface {
        +getRelatedModuleName() string
    }
    
    EntityInterface <|-- MyIssue
    SoftDeletableEntityInterface <|-- MyIssue
    ModuleMainEntityInterface <|-- MyIssue
    
    class MyIssue {
        -id int
        -name string
        -information string
        -deleted bool
        -resolved bool
        -showOnDashboard bool
        -issueContact Collection
        -issueProgress Collection
        -todo MyTodo
        +getId() int
        +getName() string
        +setName(string) void
        +isDeleted() bool
        +setDeleted(bool) void
        +getIssueContact() Collection
        +getIssueProgress() Collection
        +getTodo() MyTodo
    }
```

Sources: [src/Entity/Modules/Issues/MyIssue.php:1-268](), [src/Entity/Modules/Issues/MyIssueProgress.php:1-112]()

### Entity Relationships

The system uses standard Doctrine relationship mappings:

- `@ORM\OneToMany`
- `@ORM\ManyToOne`
- `@ORM\OneToOne`
- `@ORM\ManyToMany`

For example, the `MyIssue` entity has relationships with `MyIssueContact`, `MyIssueProgress`, and `MyTodo`.

Sources: [src/Entity/Modules/Issues/MyIssue.php:58-78]()

## Data Flow

### Request Handling Flow

Here's the typical flow for handling a request in the system:

```mermaid
sequenceDiagram
    participant Client
    participant Controller
    participant Service
    participant Repository
    participant EntityManager
    participant Database
    
    Client->>Controller: HTTP Request
    Controller->>Service: Call service method
    Service->>Repository: Request data
    Repository->>EntityManager: Create query
    EntityManager->>Database: Execute query
    Database-->>EntityManager: Return results
    EntityManager-->>Repository: Hydrate entities
    Repository-->>Service: Return entities
    Service-->>Controller: Process data
    Controller-->>Client: Return response
```

A concrete example is the Issues module request flow:

```mermaid
graph TD
    A["HTTP Request: /my-issues/pending"] --> B["MyIssuesAction::displayPendingIssues()"]
    B --> C["MyIssuesController::findAllNotDeletedAndNotResolved()"]
    C --> D["MyIssueRepository::findAllNotDeletedAndNotResolved()"]
    D --> E["Doctrine ORM Query"]
    E --> F["Database Query"]
    F --> G["Entity Objects"]
    G --> H["Build IssueCardDTOs"]
    H --> I["Render Twig Template"]
    I --> J["HTTP Response"]
```

Sources: [src/Action/Modules/Issues/MyIssuesAction.php:52-68](), [src/Controller/Modules/Issues/MyIssuesController.php:44-120]()

### Data Transfer Objects (DTOs)

The system uses DTOs to transfer data between layers. For example, the `IssueCardDTO` encapsulates issue-related data for rendering in templates.

```mermaid
classDiagram
    class IssueCardDTO {
        -issue MyIssue
        -issueContactsByIcon array
        -issueContactsCount int
        -issueProgressCount int
        -issueLastContact DateTime
        -issueLastProgress DateTime
        -waitingTodo array
        +getIssue() MyIssue
        +setIssue(MyIssue) void
        +getIssueContactsByIcon() array
        +setIssueContactsByIcon(array) void
        +getIssueContactsCount() int
        +setIssueContactsCount(int) void
        +getIssueProgressCount() int
        +setIssueProgressCount(int) void
        +getIssueLastContact() DateTime
        +setIssueLastContact(DateTime) void
        +getIssueLastProgress() DateTime
        +setIssueLastProgress(DateTime) void
    }
```

Sources: [src/DTO/Modules/Issues/IssueCardDTO.php:1-143]()

## External Integration

### PMS-IO Integration

The system can synchronize data with an external service called PMS-IO using the `PmsIoService` and `PmsIoBridge`.

```mermaid
graph TD
    A["CronTransferDataToPmsIoCommand"] --> B["PmsIoService"]
    B --> C["PmsIoBridge"]
    C --> D["External PMS-IO Service"]
    
    E["Entities (Notes, Passwords)"] --> A
```

The `CronTransferDataToPmsIoCommand` orchestrates the data transfer process, checking if transfer is allowed, sending the data, and marking the transfer as complete.

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:1-146](), [src/Services/External/PmsIoService.php:1-257]()

## Database Schema Evolution

The system uses Doctrine Migrations to manage database schema changes. Key migrations include:

| Migration | Purpose |
|-----------|---------|
| Version20190717144649 | Initial schema setup with core tables |
| Version20190824131917 | Date format standardization |
| Version20191108195910 | Schedule type system implementation |
| Version20191110042650 | Contacts system restructuring |
| Version20200425125908 | Issues tracking system implementation |
| Version20200912025220 | Todo system implementation |
| Version20210220131953 | Calendar system revamp |

Each migration includes both the schema changes and data migration logic when necessary.

Sources: [src/Migrations/Version20190717144649.php:1-56](), [src/Migrations/Version20190824131917.php:1-49](), [src/Migrations/Version20191108195910.php:1-64](), [src/Migrations/Version20191110042650.php:1-75](), [src/Migrations/Version20200425125908.php:1-37](), [src/Migrations/Version20200912025220.php:1-92](), [src/Migrations/Version20210220131953.php:1-139]()

## Security Management

The system implements security at various levels:

1. **Authentication**: Symfony Security Bundle for user authentication
2. **Resource Locking**: Custom implementation for restricting access to specific resources
3. **Data Encryption**: Uses SpecShaper's EncryptBundle for sensitive data

The security architecture allows for fine-grained control over which users can access which resources within the system.

Sources: [symfony.lock:517-545](), [composer.json:39]()

## Background Processing

The system uses Symfony Console Commands for background processing tasks. For example, the `CronTransferDataToPmsIoCommand` handles data synchronization with PMS-IO.

```mermaid
graph TD
    A["Cron Job"] --> B["CronTransferDataToPmsIoCommand"]
    B --> C1["insertNotesData()"]
    B --> C2["insertPasswordsData()"]
    B --> C3["setTransferDoneState()"]
    C1 --> D["PmsIoService"]
    C2 --> D
    C3 --> D
    D --> E["External PMS-IO Service"]
```

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:1-146]()

## Conclusion

The Personal Management System backend follows a well-structured Symfony architecture with clear separation of concerns. The repository pattern provides a consistent approach to data access, while the modular structure allows for easy extension of the system. Doctrine ORM and migrations handle database interactions and schema evolution, and external integration is managed through dedicated services.

---

# Page: Navigation System

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Twig/PageElements/FoldersBasedMenuElements.php](src/Twig/PageElements/FoldersBasedMenuElements.php)
- [src/assets/translations/en/modules.en.yaml](src/assets/translations/en/modules.en.yaml)
- [templates/page-elements/components/sidebar/menu-nodes/achievements.twig](templates/page-elements/components/sidebar/menu-nodes/achievements.twig)
- [templates/page-elements/components/sidebar/menu-nodes/goals.twig](templates/page-elements/components/sidebar/menu-nodes/goals.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-contacts.twig](templates/page-elements/components/sidebar/menu-nodes/my-contacts.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-files.twig](templates/page-elements/components/sidebar/menu-nodes/my-files.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-images.twig](templates/page-elements/components/sidebar/menu-nodes/my-images.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-issues.twig](templates/page-elements/components/sidebar/menu-nodes/my-issues.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-job.twig](templates/page-elements/components/sidebar/menu-nodes/my-job.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-passwords.twig](templates/page-elements/components/sidebar/menu-nodes/my-passwords.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-payments.twig](templates/page-elements/components/sidebar/menu-nodes/my-payments.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-shopping.twig](templates/page-elements/components/sidebar/menu-nodes/my-shopping.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-travels.twig](templates/page-elements/components/sidebar/menu-nodes/my-travels.twig)
- [templates/page-elements/components/sidebar/menu-nodes/notes.twig](templates/page-elements/components/sidebar/menu-nodes/notes.twig)
- [templates/page-elements/components/sidebar/menu-nodes/upload.twig](templates/page-elements/components/sidebar/menu-nodes/upload.twig)
- [templates/page-elements/components/sidebar/menu.twig](templates/page-elements/components/sidebar/menu.twig)
- [translations/messages.en.yaml](translations/messages.en.yaml)

</details>



The Personal Management System (PMS) employs a sophisticated navigation system to enable easy access to its diverse set of modules and features. This document describes the sidebar menu structure, navigation components, and dynamic menu generation mechanisms used throughout the application.

## Overview

The navigation system in PMS is primarily implemented as a sidebar menu with hierarchical elements. The sidebar serves as the main navigation interface for all modules, providing:

1. Fixed module entries (Dashboard, Goals, Notes, etc.)
2. Dynamically generated folder-based entries for file management modules
3. Dropdowns for multi-level navigation
4. Visual cues for the current active section

The system is built using Twig templates for structure, PHP services for dynamic menu generation, and JavaScript for interactivity.

Sources: [templates/page-elements/components/sidebar/menu.twig](), [src/Twig/PageElements/FoldersBasedMenuElements.php]()

## Sidebar Menu Architecture

### Component Structure

```mermaid
flowchart TB
    subgraph "Sidebar Menu Components"
        A["menu.twig"] --> B["Menu Nodes"]
        B --> C["Static Module Nodes"]
        B --> D["Dynamic File-Based Nodes"]
        D --> E["FoldersBasedMenuElements Service"]
    end

    subgraph "Supporting Systems"
        F["Navigation CSS Helper"] --> D
        G["Locked Resource Controller"] --> D
        H["URL Generator"] --> D
        I["Translation Files"] --> B
    end

    A --> J["User Interface"]
```

The sidebar menu is composed of multiple component templates that are combined to create the complete navigation interface. The system uses a modular approach where each module has its own menu node template.

Sources: [templates/page-elements/components/sidebar/menu.twig](), [src/Twig/PageElements/FoldersBasedMenuElements.php:30-63]()

### Menu Organization

```mermaid
flowchart TB
    subgraph "Sidebar Menu Structure"
        root["Main Menu"] --> dash["Dashboard"]
        root --> modules["Module Sections"]
        root --> files["File Modules"]
        
        modules --> goals["Goals"]
        modules --> todo["Todo"]
        modules --> notes["Notes"]
        modules --> contacts["Contacts"]
        modules --> others["...Other Modules"]
        
        files --> myFiles["Files"]
        files --> myImages["Images"]
        files --> myVideo["Video"]
        files --> upload["Upload"]
        
        myFiles --> staticEntries["Static Entries (Settings, Main Folder)"]
        myFiles --> dynamicFolders["Dynamic Folder Structure"]
    end
```

The sidebar menu is organized into logical sections separated by horizontal dividers:

1. **Dashboard** - The main landing page
2. **Core Modules** - Personal data management modules (Goals, Todo, Notes, etc.)
3. **File Modules** - File management systems (Files, Images, Video, Upload)

Each module entry can expand to show submodules or related functionality.

Sources: [templates/page-elements/components/sidebar/menu.twig:1-37]()

## Menu Node Components

Each module in the system has a corresponding menu node template that defines how it appears in the sidebar. These nodes follow a consistent pattern:

```mermaid
classDiagram
    class BaseMenuNode {
        +menu_node_module_name
        +isVisible
        +nodeContent()
    }
    
    class ModuleSpecificNode {
        +icon
        +title
        +dropdown_menu
        +guide_popup
    }
    
    class FolderBasedNode {
        +folder_structure
        +buildMenuForUploadType()
    }
    
    BaseMenuNode <|-- ModuleSpecificNode
    BaseMenuNode <|-- FolderBasedNode
```

### Common Menu Node Structure

All menu nodes extend a base template and include:

1. Module identifier (`menu_node_module_name`)
2. Visibility control (`isVisible`)
3. Icon and title
4. Optional dropdown for submenus
5. Guide popup with module description

File-based modules (Files, Images, Video) additionally include dynamically generated folder structures.

Sources: [templates/page-elements/components/sidebar/menu-nodes/base-menu-node.twig](), [templates/page-elements/components/sidebar/menu-nodes/my-files.twig:1-40](), [templates/page-elements/components/sidebar/menu-nodes/my-images.twig:1-40]()

## Dynamic Folder-Based Menu Generation

The file management modules (Files, Images, Video) feature dynamic menu nodes based on the actual folder structure in the filesystem.

### Generation Process

```mermaid
sequenceDiagram
    participant Template as "Twig Template"
    participant FBME as "FoldersBasedMenuElements"
    participant DH as "DirectoriesHandler"
    participant FS as "File System"
    participant LC as "Locked Resource Controller"
    
    Template->>FBME: buildMenuForUploadType("files")
    FBME->>FBME: getUploadFolderSubdirectoriesTree("files")
    FBME->>FS: Get target directory path
    FS-->>FBME: Directory path
    FBME->>DH: buildFoldersTreeForDirectory()
    DH-->>FBME: Folders tree structure
    
    loop For each folder
        FBME->>FBME: buildList()
        FBME->>LC: isAllowedToSeeResource()
        LC-->>FBME: Permission result
    end
    
    FBME-->>Template: HTML menu structure
```

The process for generating dynamic folder-based menus involves:

1. The template calls `buildMenuForUploadType()` with the module type (files, images, video)
2. The system retrieves the folder structure from the filesystem
3. A recursive process builds the HTML menu structure
4. Permission checks filter out locked resources
5. The generated HTML is returned and rendered in the sidebar

Sources: [src/Twig/PageElements/FoldersBasedMenuElements.php:124-136](), [src/Twig/PageElements/FoldersBasedMenuElements.php:146-199]()

### Folder Structure Representation

The `FoldersBasedMenuElements` class manages the folder structure representation:

1. It maps physical directories to menu elements
2. It handles encoding/decoding of path information
3. It builds proper URLs for each folder entry
4. It maintains the hierarchical relationship between folders

Key methods include:
- `getUploadFolderSubdirectoriesTree()`: Retrieves the folder structure
- `buildList()`: Recursively constructs HTML for each folder level
- `buildPathForUploadModuleDir()`: Creates the proper URL for folder navigation

Sources: [src/Twig/PageElements/FoldersBasedMenuElements.php:91-97](), [src/Twig/PageElements/FoldersBasedMenuElements.php:146-199](), [src/Twig/PageElements/FoldersBasedMenuElements.php:207-225]()

## Menu Visibility and Permissions

The navigation system incorporates permission controls that determine which menu items and resources are visible to the user.

### Visibility Control

```mermaid
flowchart LR
    subgraph "Menu Node Visibility"
        A["Menu Node"] --> B{"isVisible Check"}
        B -- "Yes" --> C["Show Menu Item"]
        B -- "No" --> D["Hide (d-none class)"]
        
        E["Locked Resource Controller"] --> F{"Resource Access Check"}
        F -- "Allowed" --> G["Show Resource"]
        F -- "Denied" --> H["Hide Resource"]
    end
```

Menu visibility is controlled through:

1. The `isVisible` flag in menu node templates
2. The `LockedResourceController` for resource-specific permissions
3. CSS classes (`d-none`) for hiding elements

For folder-based menus, the system checks if each folder is accessible before including it in the menu.

Sources: [templates/page-elements/components/sidebar/menu-nodes/my-files.twig:6](), [src/Twig/PageElements/FoldersBasedMenuElements.php:178-180]()

## Navigation State Management

The navigation system maintains state to enhance user experience, such as keeping relevant menus expanded when navigating through the application.

### Menu State Tracking

```mermaid
flowchart TB
    subgraph "Navigation State Management"
        A["Current URL"] --> B["Navigation.keepMenuOpen()"]
        B --> C{"URL Contains Path?"}
        C -- "Yes" --> D["Return 'open' Class"]
        C -- "No" --> E["Return Empty String"]
        
        F["HTTP Referer"] --> G{"Special Case?"}
        G -- "Yes" --> A
        G -- "No" --> H["Use Request URI"]
    end
```

The system uses:

1. URL comparison to determine active sections
2. The `keepMenuOpen()` function to add 'open' class to active menu items
3. HTTP_REFERER for special cases (such as quick folder creation)

This ensures that the sidebar menu maintains appropriate state as users navigate through the application.

Sources: [src/Twig/PageElements/FoldersBasedMenuElements.php:161-169](), [templates/page-elements/components/sidebar/menu-nodes/my-files.twig:6]()

## Translation and Internationalization

The navigation system uses translation files to support multiple languages. Menu labels, descriptions, and tooltips are all defined in translation files.

### Translation Keys Structure

| Component | Translation Key Pattern | Example |
|-----------|-------------------------|---------|
| Menu Labels | sidebar.menu.[module].[element] | sidebar.menu.files.label |
| Module Descriptions | guide.modules.[module].description | guide.modules.files.description |
| Settings | sidebar.menu.[module].settings | sidebar.menu.notes.settings |
| Main Folders | sidebar.menu.[module].mainDir | sidebar.menu.files.mainDir |

The translation system allows for easy localization of the navigation interface while maintaining a clean code structure.

Sources: [translations/messages.en.yaml:9-10](), [src/assets/translations/en/modules.en.yaml:526-549]()

## Integration with File Management Systems

The navigation system has special integration with the file management modules (Files, Images, Video) to provide a browsable interface to uploaded content.

```mermaid
flowchart TD
    subgraph "File Management Navigation"
        A["User Uploads"] --> B["File System"]
        B --> C["FoldersBasedMenuElements"]
        C --> D["Dynamic Menu Entries"]
        D --> E["Folder Navigation"]
        E --> F["File Display"]
    end
```

When users upload files or create new folders, the sidebar menu dynamically updates to reflect these changes. This integration allows users to:

1. Navigate through uploaded files using the sidebar
2. Access files organized in a hierarchical folder structure
3. Quickly identify and manage content in different modules

Sources: [src/Twig/PageElements/FoldersBasedMenuElements.php:100-117](), [templates/page-elements/components/sidebar/menu-nodes/my-files.twig:37]()

## Summary

The navigation system in the Personal Management System provides a flexible and extensible interface for accessing the application's modules and features. Through a combination of static menu nodes, dynamic folder-based generation, and permission controls, it creates an intuitive navigation experience that adapts to the user's content and permissions.

The use of Twig templates for structure, PHP services for dynamic generation, and JavaScript for interactivity creates a maintainable and scalable navigation system that can accommodate new modules and features as the application evolves.

---

# Page: File Management System

# File Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controller/Core/Controllers.php](src/Controller/Core/Controllers.php)
- [src/Controller/Files/FileUploadController.php](src/Controller/Files/FileUploadController.php)
- [src/Controller/Files/FilesController.php](src/Controller/Files/FilesController.php)
- [src/Controller/Files/FilesUploadSettingsController.php](src/Controller/Files/FilesUploadSettingsController.php)
- [src/Controller/Modules/Files/MyFilesController.php](src/Controller/Modules/Files/MyFilesController.php)
- [src/Controller/Modules/Images/MyImagesController.php](src/Controller/Modules/Images/MyImagesController.php)
- [src/Controller/Utils/Utils.php](src/Controller/Utils/Utils.php)
- [src/Form/Files/ModuleAndDirectorySelectType.php](src/Form/Files/ModuleAndDirectorySelectType.php)
- [src/Form/Files/MoveSingleFileType.php](src/Form/Files/MoveSingleFileType.php)
- [src/Form/Files/UploadSubdirectoryCopyDataType.php](src/Form/Files/UploadSubdirectoryCopyDataType.php)
- [src/Form/Files/UploadSubdirectoryCreateType.php](src/Form/Files/UploadSubdirectoryCreateType.php)
- [src/Form/Files/UploadSubdirectoryRenameType.php](src/Form/Files/UploadSubdirectoryRenameType.php)
- [src/Form/UploadFormType.php](src/Form/UploadFormType.php)
- [src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts](src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts)
- [templates/modules/common/components/datatable-mass-actions.html.twig](templates/modules/common/components/datatable-mass-actions.html.twig)
- [templates/modules/common/files-upload-settings.html.twig](templates/modules/common/files-upload-settings.html.twig)
- [templates/modules/my-files/components/files-list.html.twig](templates/modules/my-files/components/files-list.html.twig)
- [templates/modules/my-files/my-files.html.twig](templates/modules/my-files/my-files.html.twig)
- [templates/modules/my-images/my-images.html.twig](templates/modules/my-images/my-images.html.twig)
- [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig](templates/page-elements/components/dialogs/bodies/files-transfer.html.twig)
- [templates/page-elements/components/dialogs/bodies/remove-files.html.twig](templates/page-elements/components/dialogs/bodies/remove-files.html.twig)

</details>



The File Management System in the Personal Management System (PMS) provides comprehensive functionality for organizing, storing, and managing various types of files. This includes regular files, images, and videos, each with their own specialized views and handling mechanisms.

For information about integrated file search capabilities, see [File Search System](#8).

## System Architecture Overview

The File Management System is designed with a modular architecture that separates concerns between file upload mechanisms, directory management, and specialized file type handling.

```mermaid
graph TD
    subgraph "File Management Controllers"
        A["FileUploadController"] --> B["FilesHandler"]
        A --> C["DirectoriesHandler"]
        D["MyFilesController"] --> B
        E["MyImagesController"] --> B
        F["MyVideoController"] --> B
    end
    
    subgraph "Storage"
        G["upload/files/"] <-- "Read/Write" --> B
        H["upload/images/"] <-- "Read/Write" --> B
        I["upload/videos/"] <-- "Read/Write" --> B
    end
    
    subgraph "UI Components"
        J["Files Table View"] <-- "Display" --> D
        K["Light Gallery"] <-- "Display" --> E
        L["Video Player"] <-- "Display" --> F
    end
    
    subgraph "Supporting Services"
        M["FileTagger"] <-- "Tags" --> B
        N["System Lock"] <-- "Access Control" --> A
    end
    
    O["User"] --> P["Upload Forms"]
    P --> A
    O --> J
    O --> K
    O --> L
```

Sources:
- [src/Controller/Files/FileUploadController.php:19-170]()
- [src/Controller/Modules/Files/MyFilesController.php:15-90]()
- [src/Controller/Modules/Images/MyImagesController.php:12-72]()

## Key Components

The File Management System consists of several key components that work together to provide a complete file management solution:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| File Upload | Handles the upload process for all file types | `FileUploadController`, `UploadFormType` |
| Directory Management | Manages folder structure and file organization | `DirectoriesHandler`, `FileUploadController` |
| File Type Handlers | Specialized controllers for each file type | `MyFilesController`, `MyImagesController`, `MyVideoController` |
| File Operations | Provides capabilities for moving, copying, and deleting files | `FilesHandler`, `Utils` |
| File Tagging | Enables organization of files with tags | `FileTagger`, `FilesTags` |
| UI Components | Specialized views for different file types | Files table, Light Gallery, Video player |

Sources:
- [src/Controller/Files/FileUploadController.php:19-170]()
- [src/Controller/Modules/Files/MyFilesController.php:15-90]()
- [src/Form/UploadFormType.php:18-97]()

## File Organization

Files in the system are organized by type and within a hierarchical directory structure:

```mermaid
graph TD
    subgraph "upload/"
        A["files/"] --- A1["Main folder"]
        A --- A2["User-created subdirectories"]
        
        B["images/"] --- B1["Main folder"]
        B --- B2["User-created subdirectories"]
        
        C["videos/"] --- C1["Main folder"]
        C --- C2["User-created subdirectories"]
    end
    
    D["FileUploadController"] --> |"Manages"| A
    D --> |"Manages"| B
    D --> |"Manages"| C
    
    E["MyFilesController"] --> |"Retrieves from"| A
    F["MyImagesController"] --> |"Retrieves from"| B
    G["MyVideoController"] --> |"Retrieves from"| C
```

Sources:
- [src/Controller/Files/FileUploadController.php:21-23]()
- [src/Controller/Files/FileUploadController.php:46-56]()
- [src/Controller/Modules/Files/MyFilesController.php:49-78]()

### Module Upload Directories

The system defines three main upload directories for different file types:

```php
const MODULE_UPLOAD_DIR_FOR_IMAGES  = 'images';
const MODULE_UPLOAD_DIR_FOR_VIDEO   = 'videos';
const MODULE_UPLOAD_DIR_FOR_FILES   = 'files';
```

Each of these directories maps to a specific module in the system:

```php
const MODULE_UPLOAD_DIR_TO_MODULE_NAME = [
   self::MODULE_UPLOAD_DIR_FOR_IMAGES => ModulesController::MODULE_NAME_IMAGES,
   self::MODULE_UPLOAD_DIR_FOR_FILES  => MyFilesController::MODULE_NAME,
   self::MODULE_UPLOAD_DIR_FOR_VIDEO  => ModulesController::MODULE_NAME_VIDEO,
];
```

Sources:
- [src/Controller/Files/FileUploadController.php:21-23]()
- [src/Controller/Files/FileUploadController.php:52-56]()

## File Upload Process

The file upload process is managed by the `FileUploadController` in conjunction with several form types that allow users to specify upload destinations.

```mermaid
sequenceDiagram
    participant User
    participant UploadForm as "UploadFormType"
    participant FileUploadController
    participant DirectoriesHandler
    participant FilesHandler
    participant FileSystem as "File System"
    
    User->>UploadForm: Select module directory
    User->>UploadForm: Select subdirectory
    User->>UploadForm: Select files
    User->>UploadForm: Submit
    
    UploadForm->>FileUploadController: Upload request
    
    FileUploadController->>FileUploadController: getTargetDirectoryForUploadModuleDir()
    
    alt uploadModuleDir is "files"
        FileUploadController-->>FileUploadController: Return files upload dir
    else uploadModuleDir is "images"
        FileUploadController-->>FileUploadController: Return images upload dir
    else uploadModuleDir is "videos"
        FileUploadController-->>FileUploadController: Return videos upload dir
    end
    
    FileUploadController->>DirectoriesHandler: Check subdirectory exists
    
    alt Subdirectory doesn't exist
        FileUploadController->>DirectoriesHandler: Create subdirectory
        DirectoriesHandler->>FileSystem: Create directory
    end
    
    FileUploadController->>FilesHandler: processUploadedFile()
    FilesHandler->>FileSystem: Save files to appropriate location
    
    FileUploadController-->>User: Success response
```

Sources:
- [src/Controller/Files/FileUploadController.php:90-109]()
- [src/Form/UploadFormType.php:39-88]()

### Upload Form

The upload form allows users to select:
1. The target module directory (files, images, or videos)
2. A subdirectory within the selected module directory
3. The files to upload

```php
$builder
    ->add(FileUploadController::KEY_UPLOAD_MODULE_DIR, ChoiceType::class,[
        'choices' => $this->controllers->getFileUploadController()->getUploadModulesDirsForNonLockedModule(),
        'attr'    => [
            'data-dependent-list-selector' => '#upload_form_subdirectory'
        ],
        'label' => $this->app->translator->translate('forms.UploadFormType.labels.uploadModuleDir')
    ])
    ->add('file', FileType::class, [
        'multiple' => true,
        'label' => $this->app->translator->translate('forms.UploadFormType.labels.file')
    ]);

$builder
    ->add('subdirectory', UploadrecursiveoptionsType::class, [
        'choices'  => [], 
        'required' => false,
        'attr' => [
            'class' => 'form-control align-self-center',
            'style' => 'height:50px;',
        ],
        'label' => $this->app->translator->translate('forms.UploadFormType.labels.subdirectory')
    ]);
```

Sources:
- [src/Form/UploadFormType.php:41-63]()

## Directory Management

The File Management System provides comprehensive directory management features, allowing users to:

1. Create new directories
2. Rename existing directories
3. Copy files between directories
4. Move files between directories
5. Remove directories and their contents

### Directory Creation

Users can create new directories using the `UploadSubdirectoryCreateType` form, which allows specifying:
1. The module upload directory (files, images, or videos)
2. The name of the new directory
3. The parent directory (where the new directory will be created)

Sources:
- [src/Form/Files/UploadSubdirectoryCreateType.php:41-78]()

### Directory Renaming

Directory renaming is handled by the `UploadSubdirectoryRenameType` form and the `FilesUploadSettingsController`:

```php
public function renameSubdirectory(?string $uploadType, ?string $currentDirectoryPathInModuleUploadDir, ?string $newName){
    $response = $this->directoriesHandler->renameSubdirectory($uploadType, $currentDirectoryPathInModuleUploadDir, $newName);
    return $response;
}
```

Sources:
- [src/Controller/Files/FilesUploadSettingsController.php:44-47]()
- [src/Form/Files/UploadSubdirectoryRenameType.php:40-78]()

### File Transfer Between Directories

Files can be transferred (copied or moved) between directories using the `UploadSubdirectoryCopyDataType` form:

```mermaid
graph TD
    A["User"] --> B["UploadSubdirectoryCopyDataType Form"]
    B --> C{{"Select Source Module"}}
    B --> D{{"Select Target Module"}}
    B --> E{{"Select Source Subdirectory"}}
    B --> F{{"Select Target Subdirectory"}}
    B --> G{{"Move Instead of Copy?"}}
    B --> H{{"Submit"}}
    
    H --> I["FilesHandler"]
    I --> J["Copy Files"]
    I --> K["Move Files"]
    
    G --> |"Yes"| K
    G --> |"No"| J
```

Sources:
- [src/Form/Files/UploadSubdirectoryCopyDataType.php:42-87]()
- [src/Controller/Utils/Utils.php:49-84]()

## File Display and Management

Each file type in the system has a specialized display mechanism:

### Files Table View

Regular files are displayed in a data table with the following columns:
- Checkbox for selection
- File icon (based on file type)
- File name
- File extension
- File size
- Tags
- Actions (edit, download, delete)

The table also supports mass actions for multiple selected files:
- Removing multiple files
- Transferring multiple files to another directory

Sources:
- [templates/modules/my-files/components/files-list.html.twig:12-84]()
- [templates/modules/common/components/datatable-mass-actions.html.twig:1-17]()

### Image Gallery

Images are displayed in a gallery view using LightGallery, allowing for a visual browsing experience with thumbnails and full-screen viewing capabilities.

Sources:
- [templates/modules/my-images/my-images.html.twig:31-31]()
- [src/Controller/Modules/Images/MyImagesController.php:40-61]()

### File Tagging System

The File Management System includes a tagging mechanism that allows users to organize files with custom tags. These tags are stored in the database and can be used for filtering and organizing files.

```php
$fileFullPath = $file->getPath() . '/' . $file->getFilename();
$fileTags     = $this->app->repositories->filesTagsRepository->getFileTagsEntityByFileFullPath($fileFullPath);
$tagsJson     = ( $fileTags instanceof FilesTags ? $fileTags->getTags() : "" );

$allFiles[$index] = [
    static::KEY_FILE_NAME           => $file->getFilenameWithoutExtension(),
    static::KEY_FILE_SIZE           => $file->getSize(),
    static::KEY_FILE_EXTENSION      => $file->getExtension(),
    static::KEY_FILE_FULL_PATH      => $fileFullPath,
    static::KEY_FILE_MODIFIED_DATE  => (new DateTime())->setTimestamp($file->getMTime())->format("Y-m-d H:i:s"),
    FileTagger::KEY_TAGS            => $tagsJson,
];
```

Sources:
- [src/Controller/Modules/Files/MyFilesController.php:63-74]()

## Security Features

The File Management System includes several security features to protect file access:

### Module Locking

The system integrates with the System Lock feature to restrict access to file modules:

```php
public function getUploadModulesDirsForNonLockedModule(): array
{
    $uploadDirsForModulesNames = [];
    foreach(self::MODULES_UPLOAD_DIRS_FOR_MODULES_NAMES as $moduleName => $uploadDir){
        if( $this->lockedResourceController->isAllowedToSeeResource("", LockedResource::TYPE_ENTITY, $moduleName, false) ){
            $uploadDirsForModulesNames[$moduleName] = $uploadDir;
        }
    }

    return $uploadDirsForModulesNames;
}
```

This ensures that when a module is locked, users cannot upload files to its directory or access files within it.

Sources:
- [src/Controller/Files/FileUploadController.php:159-169]()

## Widgets and UI Elements

The File Management System provides several widgets for common file operations:

1. Upload files widget
2. Create new folder widget
3. File settings widget (for directory management)
4. Mass action widgets for file operations

These widgets are integrated into the UI via a dialog system:

```javascript
case WidgetData.widgetsIds.myFilesNewFolderWidget:
{
    return WidgetData.myFilesNewFolder();
}

case WidgetData.widgetsIds.myImagesNewFolderWidget:
{
    return WidgetData.myImagesNewFolder();
}

case WidgetData.widgetsIds.myVideoNewFolderWidget:
{
    return WidgetData.myVideoNewFolder();
}

case WidgetData.widgetsIds.filesUploadWidget:
{
    return WidgetData.filesUpload();
}
```

Sources:
- [src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts:23-46]()
- [templates/modules/my-files/my-files.html.twig:54-72]()
- [templates/modules/my-images/my-images.html.twig:33-84]()

## Integration with Other Modules

The File Management System integrates with other modules in the Personal Management System:

```mermaid
graph TD
    A["File Management System"] --> B["Notes Module"]
    A --> C["Passwords Module"]
    A --> D["Calendar Module"]
    
    A --> E["FileTagger Service"]
    
    F["FileUploadController"] --> G["Security System"]
    F --> H["Module Data"]
    
    I["MyFilesController"] --> E
    J["MyImagesController"] --> E
    K["MyVideoController"] --> E
    
    L["LockedResourceController"] --> F
```

This integration allows files to be associated with notes, passwords, calendar events, and other system entities, providing a unified personal data management experience.

Sources:
- [src/Controller/Files/FileUploadController.php:73-76]()
- [src/Controller/Modules/Files/MyFilesController.php:63-65]()
- [src/Controller/Core/Controllers.php:706-711]()

## Conclusion

The File Management System provides a comprehensive solution for managing personal files, images, and videos. With features for organizing files in directories, tagging for better organization, and specialized views for different file types, the system offers a powerful yet user-friendly experience for managing personal digital assets.

---

# Page: File Upload System

# File Upload System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controller/Core/Controllers.php](src/Controller/Core/Controllers.php)
- [src/Controller/Files/FileUploadController.php](src/Controller/Files/FileUploadController.php)
- [src/Controller/Files/FilesController.php](src/Controller/Files/FilesController.php)
- [src/Controller/Files/FilesUploadSettingsController.php](src/Controller/Files/FilesUploadSettingsController.php)
- [src/Controller/Modules/Files/MyFilesController.php](src/Controller/Modules/Files/MyFilesController.php)
- [src/Controller/Modules/Images/MyImagesController.php](src/Controller/Modules/Images/MyImagesController.php)
- [src/Controller/Utils/Utils.php](src/Controller/Utils/Utils.php)
- [src/Form/Files/ModuleAndDirectorySelectType.php](src/Form/Files/ModuleAndDirectorySelectType.php)
- [src/Form/Files/MoveSingleFileType.php](src/Form/Files/MoveSingleFileType.php)
- [src/Form/Files/UploadSubdirectoryCopyDataType.php](src/Form/Files/UploadSubdirectoryCopyDataType.php)
- [src/Form/Files/UploadSubdirectoryCreateType.php](src/Form/Files/UploadSubdirectoryCreateType.php)
- [src/Form/Files/UploadSubdirectoryRenameType.php](src/Form/Files/UploadSubdirectoryRenameType.php)
- [src/Form/UploadFormType.php](src/Form/UploadFormType.php)
- [templates/modules/common/files-upload-settings.html.twig](templates/modules/common/files-upload-settings.html.twig)

</details>



## Purpose and Scope

This document details the File Upload System within the Personal Management System (PMS). It covers the architecture, components, and functionality responsible for handling file uploads, directory management, and file operations across different modules. The File Upload System interacts closely with Files, Images, and Videos modules, providing a unified approach to managing various file types through the application.

For information about how files are displayed and managed after upload, see [File Display and Management](#3.2).

## System Architecture

The File Upload System consists of several key components working together to manage the upload, organization, and manipulation of files.

### Key Components

```mermaid
classDiagram
    class FileUploadController {
        +getTargetDirectoryForUploadModuleDir()
        +isSubdirectoryForModuleDirExisting()
        +getSubdirectoryPath()
        +getUploadModuleNameForFilePath()
        +getUploadModulesDirsForNonLockedModule()
    }
    class FilesHandler {
        +handleFileUpload()
        +moveFile()
        +removeFile()
    }
    class DirectoriesHandler {
        +createSubdirectory()
        +renameSubdirectory()
        +removeDirectory()
        +copyDataBetweenDirectories()
    }
    class UploadFormType {
        +buildForm()
    }
    class UploadSubdirectoryCreateType {
        +buildForm()
    }
    class UploadSubdirectoryRenameType {
        +buildForm()
    }
    class UploadSubdirectoryCopyDataType {
        +buildForm()
    }
    
    FileUploadController --> FilesHandler : uses
    FileUploadController --> DirectoriesHandler : uses
    FileUploadController --> LockedResourceController : checks permissions
    UploadFormType --> FileUploadController : references
    UploadSubdirectoryCreateType --> FileUploadController : references
    UploadSubdirectoryRenameType --> FileUploadController : references
    UploadSubdirectoryCopyDataType --> FileUploadController : references
```

Sources:
- [src/Controller/Files/FileUploadController.php:19-171]()
- [src/Form/UploadFormType.php:18-97]()
- [src/Form/Files/UploadSubdirectoryCreateType.php:17-86]()
- [src/Form/Files/UploadSubdirectoryRenameType.php:17-85]()
- [src/Form/Files/UploadSubdirectoryCopyDataType.php:18-96]()

### Directory Structure

The File Upload System organizes files into three main module directories:

```mermaid
graph TD
    A["Upload Root Directory"] --> B["files"]
    A --> C["images"]
    A --> D["videos"]
    
    B --> B1["Subdirectory 1"]
    B --> B2["Subdirectory 2"]
    
    C --> C1["Subdirectory 1"]
    C --> C2["Subdirectory 2"]
    
    D --> D1["Subdirectory 1"]
    D --> D2["Subdirectory 2"]
```

These directory constants are defined in `FileUploadController`:

```
MODULE_UPLOAD_DIR_FOR_IMAGES = 'images'
MODULE_UPLOAD_DIR_FOR_VIDEO = 'videos'
MODULE_UPLOAD_DIR_FOR_FILES = 'files'
```

Each module directory corresponds to a specific module in the system:
- Files directory → My Files module
- Images directory → My Images module
- Videos directory → My Video module

Sources:
- [src/Controller/Files/FileUploadController.php:21-23]()
- [src/Controller/Files/FileUploadController.php:46-50]()
- [src/Controller/Files/FileUploadController.php:52-56]()

## File Upload Process

### Upload Flow

The file upload process involves several components working together to handle the upload request, validate files, and store them in the appropriate location.

```mermaid
sequenceDiagram
    participant Client
    participant UploadFormType
    participant FileUploadController
    participant FilesHandler
    participant DirectoriesHandler
    participant FileSystem
    
    Client->>UploadFormType: Submit file upload form
    UploadFormType->>FileUploadController: Pass upload module dir and subdirectory
    FileUploadController->>FilesHandler: Handle file upload
    FilesHandler->>FileUploadController: getTargetDirectoryForUploadModuleDir
    FileUploadController-->>FilesHandler: Return target directory
    FilesHandler->>DirectoriesHandler: Check if subdirectory exists
    DirectoriesHandler-->>FilesHandler: Confirm directory status
    FilesHandler->>FileSystem: Store file in target directory
    FileSystem-->>FilesHandler: Confirm storage
    FilesHandler-->>FileUploadController: Return upload result
    FileUploadController-->>Client: Return success/error response
```

Sources:
- [src/Form/UploadFormType.php:39-89]()
- [src/Controller/Files/FileUploadController.php:85-109]()

### Upload Form

The `UploadFormType` class creates a form with the following key fields:
- Upload module directory selector (files, images, or videos)
- File input field (allowing multiple files)
- Subdirectory selector (where to store the files)
- Submit button

This form is responsible for collecting all necessary information from the user to properly route and store uploaded files.

Sources:
- [src/Form/UploadFormType.php:39-89]()

### Security Considerations

The File Upload System includes security checks to ensure that users can only access and upload to modules they have permission to use:

1. The `getUploadModulesDirsForNonLockedModule()` method filters out locked modules, preventing unauthorized access.
2. The system integrates with the `LockedResourceController` to verify permissions before each operation.

```php
public function getUploadModulesDirsForNonLockedModule(): array
{
    $uploadDirsForModulesNames = [];
    foreach(self::MODULES_UPLOAD_DIRS_FOR_MODULES_NAMES as $moduleName => $uploadDir){
        if( $this->lockedResourceController->isAllowedToSeeResource("", LockedResource::TYPE_ENTITY, $moduleName, false) ){
            $uploadDirsForModulesNames[$moduleName] = $uploadDir;
        }
    }
    return $uploadDirsForModulesNames;
}
```

Sources:
- [src/Controller/Files/FileUploadController.php:159-169]()

## Directory Management

The File Upload System provides comprehensive directory management capabilities through several dedicated forms and controllers.

### Creating Subdirectories

The `UploadSubdirectoryCreateType` form allows users to create new subdirectories within any module directory. The form includes:
- Module directory selector
- Subdirectory name input
- Target path selector (where to create the new subdirectory)

```mermaid
graph TD
    A["DirectoriesHandler.createSubdirectory()"] --> B["Validate inputs"]
    B --> C["Get target directory path"]
    C --> D["Check if subdirectory already exists"]
    D --> E{"Directory exists?"}
    E -->|"Yes"| F["Return error response"]
    E -->|"No"| G["Create directory"]
    G --> H["Return success response"]
```

Sources:
- [src/Form/Files/UploadSubdirectoryCreateType.php:41-79]()

### Renaming Subdirectories

The `UploadSubdirectoryRenameType` form enables users to rename existing subdirectories. The form includes:
- Module directory selector
- Current subdirectory path selector
- New subdirectory name input

The `renameSubdirectory()` method in `FilesUploadSettingsController` handles the actual renaming operation using the `DirectoriesHandler` service.

Sources:
- [src/Form/Files/UploadSubdirectoryRenameType.php:40-77]()
- [src/Controller/Files/FilesUploadSettingsController.php:44-47]()

### Moving/Copying Files

The `UploadSubdirectoryCopyDataType` form provides functionality to copy or move files between directories. The form includes:
- Source module directory selector
- Target module directory selector
- Source subdirectory path selector
- Target subdirectory path selector
- Option to move files instead of copying them

```mermaid
graph TD
    A["copyDataBetweenDirectories()"] --> B["Validate inputs"]
    B --> C["Get source and target paths"]
    C --> D["Check if both paths exist"]
    D --> E{"Source exists?"}
    E -->|"No"| F["Return error response"]
    E -->|"Yes"| G{"Target exists?"}
    G -->|"No"| H["Return error response"]
    G -->|"Yes"| I["Copy files from source to target"]
    I --> J{"Move requested?"}
    J -->|"Yes"| K["Remove source directory"]
    J -->|"No"| L["Keep source directory"]
    K --> M["Return success response"]
    L --> M
```

Sources:
- [src/Form/Files/UploadSubdirectoryCopyDataType.php:42-88]()

### Moving Individual Files

The `MoveSingleFileType` form provides a specialized interface for moving a single file from one location to another. The form includes:
- Target module directory selector
- Target subdirectory path selector

Sources:
- [src/Form/Files/MoveSingleFileType.php:41-65]()

## Module-Specific Operations

Each module that interfaces with the File Upload System has its own controller and specific operations tailored to the type of files it manages.

### Files Module

The `MyFilesController` manages general files with the following key methods:
- `getFilesFromSubdirectory()`: Retrieves files from a specified subdirectory
- `getMainFolderFiles()`: Gets files from the root directory

Files are returned with metadata including:
- File name
- File size
- File extension
- Full path
- Modification date
- Tags (if available)

Sources:
- [src/Controller/Modules/Files/MyFilesController.php:49-78]()

### Images Module

The `MyImagesController` handles image files with similar methods:
- `getImagesFromCategory()`: Retrieves images from a specified category (subdirectory)
- `getMainFolderImages()`: Gets images from the root images directory

Images are returned with:
- Full path
- Filename
- Tags (if available)

Sources:
- [src/Controller/Modules/Images/MyImagesController.php:40-61]()

### Videos Module

The `MyVideoController` (referenced in the code but not provided in the files) would handle video files in a similar manner to the other module controllers.

```mermaid
graph TD
    subgraph "File Module Types"
        A["FileUploadController"] --> B["MyFilesController (files)"]
        A --> C["MyImagesController (images)"]
        A --> D["MyVideoController (videos)"]
        
        B --> E["getFilesFromSubdirectory()"]
        B --> F["getMainFolderFiles()"]
        
        C --> G["getImagesFromCategory()"]
        C --> H["getMainFolderImages()"]
        
        D --> I["Video specific methods"]
    end
```

Sources:
- [src/Controller/Files/FileUploadController.php:46-50]()
- [src/Controller/Modules/Files/MyFilesController.php:15-91]()
- [src/Controller/Modules/Images/MyImagesController.php:12-72]()

## Integration with File Tagging System

The File Upload System integrates with a file tagging mechanism that allows users to tag and categorize their files. This functionality is implemented in both the `MyFilesController` and `MyImagesController`, where files are fetched along with their associated tags.

```php
$fileFullPath = $file->getPath() . '/' . $file->getFilename();
$fileTags     = $this->app->repositories->filesTagsRepository->getFileTagsEntityByFileFullPath($fileFullPath);
$tagsJson     = ( $fileTags instanceof FilesTags ? $fileTags->getTags() : "" );
```

When copying files between directories, tags can also be preserved using the `FileTagger` service:

```php
if( !is_null($fileTagger) ){
    $fileTagger->copyTagsFromPathToNewPath($filepath, $filePathInDestinationFolder);
}
```

Sources:
- [src/Controller/Modules/Files/MyFilesController.php:63-65]()
- [src/Controller/Modules/Images/MyImagesController.php:49-51]()
- [src/Controller/Utils/Utils.php:76-78]()

## User Interface

The File Upload System's UI is implemented in Twig templates and includes:
- File upload form
- Subdirectory creation form
- Subdirectory renaming form
- File copy/move form

These forms are displayed on the files upload settings page, which can be accessed from the system's navigation menu.

```mermaid
graph TD
    A["files-upload-settings.html.twig"] --> B["rename-form.twig"]
    A --> C["create-folder-form.twig"]
    A --> D["copy-data-form.twig"]
    
    B --> E["UploadSubdirectoryRenameType"]
    C --> F["UploadSubdirectoryCreateType"]
    D --> G["UploadSubdirectoryCopyDataType"]
```

Sources:
- [templates/modules/common/files-upload-settings.html.twig:1-62]()

## Summary

The File Upload System provides a comprehensive infrastructure for managing files across different modules in the Personal Management System. It handles file uploads, directory management, and integration with module-specific controllers, ensuring secure and efficient file operations. 

Key features include:
- File upload to different module directories (files, images, videos)
- Subdirectory creation and management
- File tagging for improved organization
- File transfer between directories
- Security checks to ensure appropriate access rights

This system serves as the foundation for file-related operations across the entire Personal Management System.

---

# Page: File Display and Management

# File Display and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controller/Files/FilesController.php](src/Controller/Files/FilesController.php)
- [src/Controller/Modules/Files/MyFilesController.php](src/Controller/Modules/Files/MyFilesController.php)
- [src/Controller/Modules/Images/MyImagesController.php](src/Controller/Modules/Images/MyImagesController.php)
- [src/Controller/Utils/Utils.php](src/Controller/Utils/Utils.php)
- [src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts](src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts)
- [templates/modules/common/components/datatable-mass-actions.html.twig](templates/modules/common/components/datatable-mass-actions.html.twig)
- [templates/modules/my-files/components/files-list.html.twig](templates/modules/my-files/components/files-list.html.twig)
- [templates/modules/my-files/my-files.html.twig](templates/modules/my-files/my-files.html.twig)
- [templates/modules/my-images/my-images.html.twig](templates/modules/my-images/my-images.html.twig)
- [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig](templates/page-elements/components/dialogs/bodies/files-transfer.html.twig)
- [templates/page-elements/components/dialogs/bodies/remove-files.html.twig](templates/page-elements/components/dialogs/bodies/remove-files.html.twig)

</details>



This document describes how files are displayed, accessed, and managed within the Personal Management System (PMS). It covers the file listing interface, file operations (such as tagging, transferring, and deleting), and the underlying code architecture that enables these features. This page focuses on file display and management after uploads; for information about the upload process itself, see [File Upload System](#3.1).

## Overview

The File Management System provides a structured way to view and manipulate files within different modules of the PMS. Files are presented in tabular format with operations for file metadata management, movement between directories, and removal.

```mermaid
graph TD
    U["User"] --> FL["File Listing Interface"]
    FL --> FO["File Operations"]
    
    subgraph "File Display"
        FL --> DT["DataTable View"]
        FL --> IM["Image Gallery View"]
    end
    
    subgraph "File Operations"
        FO --> T["Tagging"]
        FO --> TR["Transfer"]
        FO --> R["Removal"]
        FO --> D["Download"]
    end
    
    DT --> MFC["MyFilesController"]
    IM --> MIC["MyImagesController"]
    
    MFC --> FH["FilesHandler"]
    MIC --> FH
    
    T --> FT["FileTagger"]
    TR --> DH["DirectoriesHandler"]
    R --> FH
```

Sources: 
- [src/Controller/Modules/Files/MyFilesController.php]()
- [src/Controller/Modules/Images/MyImagesController.php]()
- [templates/modules/my-files/components/files-list.html.twig]()

## File Display Components

The system provides two primary ways of displaying files:

1. **File List Table**: A DataTable showing file metadata and action buttons
2. **Image Gallery**: A visual grid of images using LightGallery for the Images module

### File List Table

Files are displayed in a responsive DataTable with the following columns:

| Column | Description |
|--------|-------------|
| Checkbox | For selecting multiple files for mass actions |
| Icon | Visual indicator of file type |
| Name | File name without extension |
| Extension | File extension |
| Size | File size in MB |
| Tags | Editable tags associated with the file |
| Actions | Operations buttons (edit, delete, download) |

The table implementation is in `files-list.html.twig` and populated by data from `MyFilesController::getFilesFromSubdirectory()`.

```mermaid
classDiagram
    class MyFilesController {
        +getFilesFromSubdirectory(string subdirectory): array
        +getMainFolderFiles(): array
    }
    
    class DataTableView {
        +renderTable(files)
        +enableMassActions()
    }
    
    MyFilesController --> DataTableView: provides data for
```

Sources:
- [src/Controller/Modules/Files/MyFilesController.php:49-79]()
- [templates/modules/my-files/components/files-list.html.twig:12-78]()

### File Metadata Structure

Each file in the listing is represented by an associative array with the following keys:

```
KEY_FILE_NAME          => File name without extension
KEY_FILE_SIZE          => File size in bytes
KEY_FILE_EXTENSION     => File extension
KEY_FILE_FULL_PATH     => Full path to the file
KEY_FILE_MODIFIED_DATE => Last modified date
KEY_TAGS               => Tags associated with the file (JSON string)
```

Sources:
- [src/Controller/Modules/Files/MyFilesController.php:17-23]()
- [src/Controller/Modules/Files/MyFilesController.php:67-74]()

## File Operations

The system supports several operations for managing files after they've been uploaded.

### File Tagging

Files can be tagged to facilitate organization and searching. Tags are stored as JSON strings in the database through the `FilesTags` entity.

```mermaid
sequenceDiagram
    participant U as "User"
    participant FLT as "File List Table"
    participant FTC as "MyFilesController"
    participant FT as "FileTagger"
    participant DB as "Database"
    
    U->>FLT: Edit file tags
    FLT->>FTC: Save tags
    FTC->>FT: Update tags
    FT->>DB: Store in FilesTags entity
    DB-->>FT: Confirm storage
    FT-->>FTC: Return success
    FTC-->>FLT: Update view
    FLT-->>U: Show updated tags
```

Sources:
- [src/Controller/Modules/Files/MyFilesController.php:64-65]()
- [templates/modules/my-files/components/files-list.html.twig:58-61]()

### File Transfer

Files can be moved between directories and even between different module upload areas (e.g., from Files to Images). This functionality is provided through a dialog interface.

```mermaid
graph TD
    FT["File Transfer Dialog"] --> TF["Transfer Form"]
    TF --> SM["Target Module Selection"]
    TF --> SD["Target Subdirectory Selection"]
    TF --> ST["Submit Transfer"]
    
    ST --> FH["FilesHandler"]
    FH --> CP["Copy Files"]
    CP --> FT["FileTagger"]
    FT --> TC["Tag Copying"]
```

Sources:
- [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig]()
- [src/Controller/Utils/Utils.php:49-85]()

### File Removal

Individual files can be deleted through the action buttons in the file list, or multiple files can be removed using mass actions after selection.

```mermaid
graph TD
    RD["Removal Dialog"] --> CF["Confirm Removal"]
    CF --> FH["FilesHandler"]
    FH --> DF["Delete Files"]
    DF --> DT["Delete Tags"]
```

Sources:
- [templates/page-elements/components/dialogs/bodies/remove-files.html.twig]()
- [templates/modules/common/components/datatable-mass-actions.html.twig:4-8]()

## Mass Actions

The system supports performing operations on multiple files at once through mass actions. Available mass actions include:

1. **Remove Files**: Delete multiple selected files
2. **Transfer Files**: Move multiple selected files to another directory

```mermaid
graph TD
    DT["DataTable"] --> CB["Checkboxes"]
    CB --> MA["Mass Actions"]
    
    subgraph "Mass Actions"
        MA --> RF["Remove Files"]
        MA --> TF["Transfer Files"]
    end
    
    RF --> RD["Removal Dialog"]
    TF --> TD["Transfer Dialog"]
```

Sources:
- [templates/modules/common/components/datatable-mass-actions.html.twig]()
- [templates/modules/my-files/components/files-list.html.twig:80-84]()

## Code Architecture

The file display and management functionality is implemented through a combination of controllers, services, and templates.

```mermaid
classDiagram
    class MyFilesController {
        +getFilesFromSubdirectory(string)
        +getMainFolderFiles()
    }
    
    class MyImagesController {
        +getImagesFromCategory(string)
        +getMainFolderImages()
    }
    
    class FilesHandler {
        +handleFileUpload()
        +removeFile()
        +transferFile()
    }
    
    class DirectoriesHandler {
        +createDirectory()
        +removeDirectory()
    }
    
    class FileTagger {
        +tagFile()
        +copyTagsFromPathToNewPath()
    }
    
    MyFilesController --> FilesHandler: uses
    MyImagesController --> FilesHandler: uses
    MyFilesController --> FileTagger: uses
    FilesHandler --> DirectoriesHandler: uses
    FilesHandler --> FileTagger: uses for tag management
```

Sources:
- [src/Controller/Modules/Files/MyFilesController.php]()
- [src/Controller/Modules/Images/MyImagesController.php]()
- [src/Controller/Files/FilesController.php]()

### Key Controller Methods

The primary method for retrieving files for display is `MyFilesController::getFilesFromSubdirectory()`, which:

1. Determines the directory to search based on the provided subdirectory
2. Uses Symfony's Finder component to locate files
3. Retrieves tags for each file
4. Constructs an array of file metadata for display

For images, the `MyImagesController::getImagesFromCategory()` method performs a similar function but is specialized for image display.

Sources:
- [src/Controller/Modules/Files/MyFilesController.php:49-79]()
- [src/Controller/Modules/Images/MyImagesController.php:40-61]()

## File Transfer Implementation

The file transfer functionality is implemented using the `Utils::copyFiles()` method, which:

1. Finds all files in the source directory
2. Copies each file to the destination
3. Handles filename conflicts by appending a timestamp
4. Copies file tags to maintain metadata

```php
// Example code flow for file transfer
$source = "/path/to/source";
$destination = "/path/to/destination";
Utils::copyFiles($source, $destination, $fileTagger);
```

Sources:
- [src/Controller/Utils/Utils.php:49-85]()

## User Interface Components

The file management interface includes various UI components for enhancing usability:

1. **Folder Navigation**: For moving between subdirectories
2. **Action Widgets**: Floating buttons for common actions
3. **Popover Information**: Additional file details on hover
4. **Confirmation Dialogs**: For destructive actions
5. **Mass Action Buttons**: For operations on multiple files

Sources:
- [templates/modules/my-files/my-files.html.twig:54-72]()
- [templates/modules/my-images/my-images.html.twig:33-83]()

## Summary

The File Display and Management system provides a comprehensive set of tools for working with files within the Personal Management System. It offers intuitive interfaces for viewing and organizing files, with specialized views for different file types and robust operations for file manipulation.

The implementation follows a modular architecture that separates concerns between controllers for different file types, service classes for file operations, and templates for rendering the user interface.

---

# Page: Image Gallery

# Image Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Form/Events/Utils.php](src/Form/Events/Utils.php)
- [src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts](src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts)
- [templates/core/form-types/datalist/fields.html.twig](templates/core/form-types/datalist/fields.html.twig)
- [templates/core/galleries/lightgallery.html.twig](templates/core/galleries/lightgallery.html.twig)
- [templates/modules/my-files/my-files.html.twig](templates/modules/my-files/my-files.html.twig)
- [templates/modules/my-images/my-images.html.twig](templates/modules/my-images/my-images.html.twig)
- [templates/page-elements/components/dialogs/bodies/remove-files.html.twig](templates/page-elements/components/dialogs/bodies/remove-files.html.twig)

</details>



## Purpose and Scope

This document describes the Image Gallery functionality in the Personal Management System (PMS). The Image Gallery provides a visual interface for browsing, organizing, and interacting with images stored within the system. This document covers the technical implementation, user interface components, and integration with the file management system.

For information about the general file management system, see [File Display and Management](#3.2).

## Overview

The Image Gallery is implemented using LightGallery, a feature-rich JavaScript library that provides a responsive, touch-friendly image viewer with advanced capabilities. The gallery is integrated with ShuffleJS for filtering and searching images based on tags and filenames.

```mermaid
graph TD
    A["MyImagesController"] --> B["Image Gallery View"]
    B --> C["LightGallery Component"]
    B --> D["ShuffleJS Filtering"]
    C --> E["Image Display"]
    C --> F["Image Tagging"]
    D --> G["Tag Filtering"]
    D --> H["Search Functionality"]
    I["File Upload Widget"] --> J["Image Handler"]
    J --> K["Directory Structure"]
    L["Mass Action Widgets"] --> M["File Operations"]
```

Sources: [templates/core/galleries/lightgallery.html.twig:13-131](), [templates/modules/my-images/my-images.html.twig:31-82]()

## Architecture

The Image Gallery functionality is built on the File Management System infrastructure but adds specialized features for image viewing and organization. The gallery integrates with multiple components of the PMS:

```mermaid
flowchart TD
    subgraph "Frontend Components"
        A["LightGallery View"]
        B["ShuffleJS Filtering"]
        C["Popover Details"]
        D["Mass Action Controls"]
    end
    
    subgraph "Backend Components"
        E["MyImagesController"]
        F["ImageHandler"]
        G["FileTagger"]
        H["ModuleData Entity"]
    end
    
    subgraph "File System"
        I["Image Storage"]
        J["Directory Structure"]
        K["Miniatures"]
    end
    
    A --> E
    B --> E
    E --> F
    E --> G
    F --> I
    F --> K
    G --> I
    H --> E
    D --> E
```

Sources: [templates/core/galleries/lightgallery.html.twig:1-8](), [templates/modules/my-images/my-images.html.twig:31-82]()

## User Interface Components

### Main Gallery Container

The Image Gallery is contained within a main wrapper element with the ID `lightGalleryMainWrapper`. This wrapper contains the entire gallery structure including the header, tag filtering controls, search functionality, and the image grid.

Sources: [templates/core/galleries/lightgallery.html.twig:13-131]()

### Tag Filtering System

The Image Gallery implements tag-based filtering using ShuffleJS. Users can select tags to filter the images displayed in the gallery. The tag buttons are generated dynamically via JavaScript based on the tags assigned to images.

```mermaid
sequenceDiagram
    participant User
    participant TagButtons as "Tag Filter Buttons"
    participant ShuffleJS as "ShuffleJS Engine"
    participant Gallery as "Image Gallery Grid"
    
    User->>TagButtons: Clicks tag button
    TagButtons->>ShuffleJS: Triggers filter by tag
    ShuffleJS->>Gallery: Updates visible images
    Gallery->>User: Shows filtered image set
```

Sources: [templates/core/galleries/lightgallery.html.twig:32-42]()

### Search Functionality

A search field allows users to filter images by their titles. The search functionality is implemented using ShuffleJS's search API, which filters the images in real-time as the user types.

Sources: [templates/core/galleries/lightgallery.html.twig:43-57]()

### Image Display Grid

Images are displayed in a responsive grid layout. Each image is contained within a grid item that includes:
- Checkbox for mass selection
- Thumbnail image
- Caption showing the filename (truncated if too long)
- Hidden data attributes for tags and full path

```mermaid
classDiagram
    class GalleryImage {
        +data-groups: JSON tags
        +data-title: filename
        +data-src: image path
        +data-unique-id: index
        +checkbox: selection control
        +img: thumbnail
        +caption: filename display
    }
    
    class LightGallery {
        +shuffleContainer: holds images
        +searchInput: filters images
        +tagButtons: filter by tag
        +openImage(): show lightbox
        +filterByTag(): filter images
        +search(): filter by text
    }
    
    LightGallery "1" *-- "many" GalleryImage
```

Sources: [templates/core/galleries/lightgallery.html.twig:62-125]()

## Technical Implementation

### Integration with LightGallery and ShuffleJS

The Image Gallery integrates two JavaScript libraries:
1. **LightGallery**: Provides the lightbox functionality for viewing images in full screen
2. **ShuffleJS**: Handles filtering, sorting, and searching of images

The integration is achieved by adding specific data attributes to the image containers that both libraries can interpret:
- `data-src`: Used by LightGallery to load the full-size image
- `data-groups`: Used by ShuffleJS for tag-based filtering
- `data-title`: Used by ShuffleJS for text search

Sources: [templates/core/galleries/lightgallery.html.twig:72-78]()

### Image Handling

Images are processed by the `ImageHandler` service which is responsible for:
- Generating miniature thumbnails for faster loading
- Storing the full path to the original image
- Managing the physical storage of images

Each image in the gallery can have a miniature version for display in the grid, with the full-sized image loaded only when viewing in the lightbox.

Sources: [templates/core/galleries/lightgallery.html.twig:105-110]()

### File Tagging System

The `FileTagger` service manages tags for images. Tags are stored as JSON arrays and can be used for filtering and organization. The tags are displayed as buttons above the gallery and in popovers when hovering over images.

Sources: [templates/core/galleries/lightgallery.html.twig:36-42](), [templates/core/galleries/lightgallery.html.twig:69-70]()

### Module Data Integration

The Image Gallery supports saving descriptions for directories through the `ModuleData` entity. This allows users to add contextual information about the contents of a particular image directory.

Sources: [templates/core/galleries/lightgallery.html.twig:20-26]()

## Action Widgets

The Image Gallery includes several action widgets for various operations:

### File Upload Widget

Allows users to upload new images to the current directory.

### New Folder Widget

Enables the creation of new subdirectories for organizing images.

### Mass Action Widgets

When multiple images are selected (using checkboxes), mass action widgets become available:
- Delete multiple images
- Transfer multiple images to another directory

```mermaid
flowchart TD
    A["User Selects Images"] --> B["Checkboxes Activate"]
    B --> C["Mass Action Widgets Enable"]
    C --> D["Delete Selected Images"]
    C --> E["Transfer Selected Images"]
    D --> F["Dialog Confirmation"]
    E --> G["Directory Selection Dialog"]
    F --> H["Image Removal Process"]
    G --> I["Image Transfer Process"]
```

Sources: [templates/modules/my-images/my-images.html.twig:52-82]()

## Directory Navigation

The Image Gallery supports a hierarchical directory structure. When viewing a subdirectory, a folder removal option is displayed, allowing users to delete the current directory if needed.

The system also tracks the number of files in a directory tree to prevent accidental deletion of directories containing many files.

Sources: [templates/modules/my-images/my-images.html.twig:13-27]()

## Integration with File Management System

The Image Gallery is built on top of the File Management System but provides specialized viewing capabilities for images. While the File Management System displays files in a list format, the Image Gallery provides a visual grid layout optimized for image browsing.

Both systems share common components:
- Directory structure
- File tagging
- Upload functionality
- Mass actions

The primary difference is in the presentation layer and the use of specialized libraries for image viewing.

Sources: [templates/modules/my-files/my-files.html.twig:42-47](), [templates/modules/my-images/my-images.html.twig:31]()

## Technical Details

### Image Template Structure

The main template for the Image Gallery is `lightgallery.html.twig`, which is included in the `my-images.html.twig` template. The gallery template sets up the structure for displaying images including:

1. Constants and variables needed for image handling
2. The gallery container and controls
3. The image grid with all necessary data attributes
4. Popover information for showing image details

Sources: [templates/core/galleries/lightgallery.html.twig:1-131]()

### Image Rendering Logic

Images are rendered in a loop that processes each image and adds the necessary attributes for LightGallery and ShuffleJS:

- Tags are converted from JSON to a string for display
- Image paths are properly formatted
- Miniature paths are used when available
- Filenames are truncated if they exceed a maximum length

Sources: [templates/core/galleries/lightgallery.html.twig:67-124]()

## Conclusion

The Image Gallery provides a rich visual interface for managing images within the Personal Management System. It combines powerful JavaScript libraries with Symfony backend services to deliver a responsive, feature-rich image management experience. The gallery's integration with the broader file management system ensures consistency in how files are handled while providing specialized features for image viewing and organization.

---

# Page: Calendar and Scheduling

# Calendar and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/app.css](public/assets/app.css)
- [public/assets/app.js](public/assets/app.js)
- [public/assets/manifest.json](public/assets/manifest.json)
- [public/assets/service-worker.js](public/assets/service-worker.js)
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts](src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts)
- [src/assets/scss/index.scss](src/assets/scss/index.scss)
- [src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss](src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss)
- [templates/modules/my-schedules/my-schedules.twig](templates/modules/my-schedules/my-schedules.twig)

</details>



This document provides a technical overview of the Calendar and Scheduling system in the Personal Management System. The calendar system allows users to create, manage, and visualize schedules across different calendar categories with various views and reminder functionality.

## Overview

The Calendar and Scheduling module is built on top of the TUI Calendar library, with custom frontend services to handle user interactions and backend integration. It supports multiple views (daily, weekly, and monthly), different calendar categories with color-coding, schedule creation with reminders, and searching capabilities.

```mermaid
graph TD
    subgraph "Frontend Components"
        A["TuiCalendarService"]
        B["TUI Calendar Library"]
        C["Calendar Template"]
        D["Calendar Settings Modal"]
    end
    
    subgraph "Backend Services"
        E["Schedule Controllers"]
        F["Schedule Repository"]
        G["Reminder System"]
    end
    
    subgraph "Database"
        H["Schedule Entities"]
    end
    
    A -->|"initializes"| B
    A -->|"interacts with"| C
    C -->|"includes"| D
    A -->|"AJAX calls"| E
    E -->|"uses"| F
    F -->|"persists"| H
    E -->|"triggers"| G
    G -->|"based on"| H
```

Sources: 
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:34-113]()
- [templates/modules/my-schedules/my-schedules.twig:11-201]()

## Core Components

### TuiCalendarService

The `TuiCalendarService` is the central JavaScript service that manages calendar initialization, event handling, and data communication with the backend. It's responsible for:

1. Creating and configuring the calendar instance
2. Loading schedules from the backend
3. Handling user interactions (create, update, delete schedules)
4. Managing calendar views and navigation
5. Supporting schedule search functionality

```mermaid
classDiagram
    class TuiCalendarService {
        -DATA_ATTRIBUTES
        -ACTION_CONSTANTS
        -SELECTORS
        -bootstrapNotify
        -dialog
        -lastClickedScheduleId
        -lastSearchedSchedule
        +init()
        -handleAllCalendarDomElements()
        -createCalendarInstance()
        -insertSchedulesIntoCalendarInstance()
        -applyBuiltInEventsToCalendarInstance()
        -saveSchedule()
        -deleteSchedule()
        -modifyScheduleCreationAndDetailPopup()
        -attachActionMoveNext()
        -attachActionMovePrevious()
        -attachActionToday()
        -attachActionViewMonthly()
        -attachActionViewWeekly()
        -attachActionViewToday()
    }

    class Calendar {
        +createSchedules()
        +deleteSchedule()
        +getViewName()
        +changeView()
        +on()
    }

    TuiCalendarService --> Calendar : creates and configures
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:35-165]()
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:170-214]()
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:222-330]()

### Calendar User Interface

The calendar UI is composed of two main sections:

1. **Left sidebar** - Contains controls for:
   - Adding new schedules
   - Accessing calendar settings
   - Changing calendar views
   - Navigation (previous, today, next)
   - Calendar list for filtering schedules by calendar

2. **Main calendar area** - Displays the calendar with:
   - Date range header
   - Search functionality
   - The calendar grid with schedules

```mermaid
graph TD
    subgraph "Calendar UI Structure"
        A["Calendar Page"]
        B["Left Sidebar"]
        C["Main Calendar Area"]
        
        A --> B
        A --> C
        
        B --> D["Add Schedule Button"]
        B --> E["Settings Button"]
        B --> F["View Options"]
        B --> G["Navigation Controls"]
        B --> H["Calendar List"]
        
        C --> I["Date Range Header"]
        C --> J["Search Bar"]
        C --> K["TUI Calendar Instance"]
        
        K --> L["Daily View"]
        K --> M["Weekly View"]
        K --> N["Monthly View"]
    end
```

Sources:
- [templates/modules/my-schedules/my-schedules.twig:26-189]()
- [src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss:1-296]()

## Schedule Management

### Schedule Data Structure

Each schedule in the system contains the following key information:

- ID - Unique identifier
- Title - Schedule title
- Body - Detailed description
- Start time - When the schedule begins
- End time - When the schedule ends
- Calendar ID - Which calendar it belongs to
- Color settings - Visual representation colors
- Reminders - Optional recurring reminders (stored as a comma-separated string)

```mermaid
classDiagram
    class ScheduleDto {
        +id: string
        +title: string
        +body: string
        +start: Date
        +end: Date
        +calendarId: string
        +calendarColor: string
        +category: string
        +location: string
        +remindersDatesAsString(): string
    }

    class ISchedule {
        +id: string
        +title: string
        +body: string
        +start: Date
        +end: Date
        +calendarId: string
        +color: string
        +bgColor: string
        +dragBgColor: string
        +borderColor: string
        +category: string
        +location: string
        +recurrenceRule: string
    }

    ScheduleDto --> ISchedule : converts to
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:190-210]()

### Creating and Updating Schedules

The system provides an interactive way to create and update schedules:

1. Users can add schedules by:
   - Clicking the "Add Schedule" button
   - Clicking on a specific time slot in the calendar

2. The schedule creation popup allows setting:
   - Title
   - Start/end times
   - Calendar category
   - Location
   - Description
   - Reminders

3. When a schedule is created or updated, the changes are:
   - Applied to the calendar UI immediately
   - Sent to the backend via AJAX for persistence
   - Reflected in all views automatically

```mermaid
sequenceDiagram
    participant User
    participant Calendar as "TUI Calendar"
    participant Service as "TuiCalendarService"
    participant Backend as "Schedule Controller"
    participant DB as "Database"

    User->>Calendar: Click "Add Schedule" or time slot
    Calendar->>User: Display schedule popup
    User->>Calendar: Fill schedule details
    Calendar->>Service: beforeCreateSchedule event
    Service->>Service: Collect form data
    Service->>Backend: POST /modules/schedules/save-schedule
    Backend->>DB: Store schedule
    Backend->>Service: Return success response
    Service->>Calendar: Create schedule in UI
    Calendar->>User: Display updated calendar
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:227-246]()
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:247-286]()

## Calendar Views and Navigation

### View Types

The calendar supports three main view types:

1. **Daily View** - Detailed view of a single day with hourly slots
2. **Weekly View** - Seven-day view with daily columns and hourly rows
3. **Monthly View** - Traditional month calendar with day cells

View switching is handled through the UI controls in the left sidebar, and each view provides appropriate interactions for creating and viewing schedules.

### Navigation Controls

Users can navigate through time using:

- **Previous** button - Move to previous day/week/month
- **Today** button - Jump to the current day
- **Next** button - Move to next day/week/month

The system automatically updates the date range header when navigation occurs.

```mermaid
graph LR
    A["User"] --> B["Navigation Controls"]
    
    B --> C["Previous"]
    B --> D["Today"]
    B --> E["Next"]
    
    C --> F["TuiCalendarService.attachActionMovePrevious()"]
    D --> G["TuiCalendarService.attachActionToday()"]
    E --> H["TuiCalendarService.attachActionMoveNext()"]
    
    F --> I["Calendar.prev()"]
    G --> J["Calendar.today()"]
    H --> K["Calendar.next()"]
    
    I --> L["Update Date Range Display"]
    J --> L
    K --> L
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:158-164]()
- [templates/modules/my-schedules/my-schedules.twig:60-96]()
- [templates/modules/my-schedules/my-schedules.twig:100-136]()

## Search Functionality

The calendar includes a search feature that allows users to quickly find schedules. When a schedule is found through search:

1. The matching schedule is highlighted in the calendar
2. The calendar automatically scrolls to show the schedule
3. Visual feedback is provided to help identify the found schedule

```mermaid
sequenceDiagram
    participant User
    participant SearchInput
    participant Service as "TuiCalendarService"
    participant Backend as "Backend API"
    participant Calendar as "Calendar UI"

    User->>SearchInput: Enter search term
    SearchInput->>Service: Get search term
    Service->>Backend: Get matching schedules
    Backend->>Service: Return matches
    Service->>SearchInput: Display autocomplete results
    User->>SearchInput: Select a result
    SearchInput->>Service: Set lastSearchedSchedule
    Service->>Calendar: Mark and scroll to schedule
    Calendar->>User: Display highlighted schedule
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:306-322]()
- [templates/modules/my-schedules/my-schedules.twig:177-183]()

## Calendar Categories

The system supports multiple calendar categories, each with its own color scheme. Users can:

1. Create and manage calendar categories
2. Assign schedules to specific calendars
3. Filter the view to show/hide specific calendars
4. Assign different colors to different calendars for visual organization

```mermaid
graph TD
    A["Calendar Categories"] --> B["Calendar List"]
    B --> C["View All Checkbox"]
    B --> D["Individual Calendar Items"]
    
    D --> E["Toggle Visibility"]
    D --> F["Color Indicator"]
    D --> G["Calendar Name"]
    
    H["Schedule"] --> I["Belongs to Calendar"]
    I --> D
    
    J["Calendar Settings Modal"] --> K["Create/Edit Calendars"]
    K --> D
```

Sources:
- [templates/modules/my-schedules/my-schedules.twig:141-165]()
- [templates/modules/my-schedules/my-schedules.twig:196-197]()

## Integration with Other Components

The Calendar and Scheduling module integrates with several other components of the Personal Management System:

1. **Notification System** - For displaying alerts and confirmations
2. **Dialog System** - For interactive modals and confirmations
3. **Autocomplete Service** - For search functionality
4. **Backend API** - For persistent storage of schedules and calendars

These integrations allow the calendar to function as part of the larger system while maintaining separation of concerns.

## Technical Implementation

### Initialization Process

When the calendar page loads, the following initialization sequence occurs:

1. The `TuiCalendarService.init()` method is called
2. DOM elements with the attribute `data-is-tui-calendar` are identified
3. For each matching element:
   - A calendar instance is created
   - Calendar categories are loaded and inserted
   - Schedules are fetched from the backend and rendered
   - Event handlers are attached
   - UI customizations are applied

```mermaid
flowchart TD
    A["Page Load"] --> B["TuiCalendarService.init()"]
    B --> C["Find data-is-tui-calendar elements"]
    C --> D["For each element"]
    D --> E["createCalendarInstance()"]
    E --> F["insertICalendarsIntoCalendarInstance()"]
    F --> G["updateShownDate()"]
    G --> H["insertSchedulesIntoCalendarInstance()"]
    H --> I["setLastUsedScheduleId()"]
    I --> J["applyBuiltInEventsToCalendarInstance()"]
    J --> K["Attach UI logic (search, buttons, etc.)"]
    K --> L["modifyScheduleCreationAndDetailPopup()"]
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:114-166]()

### Event Handling System

The calendar implements a comprehensive event handling system based on the TUI Calendar library's event model. Key events include:

- `beforeCreateSchedule` - Triggered when creating a new schedule
- `beforeUpdateSchedule` - Triggered when updating an existing schedule
- `beforeDeleteSchedule` - Triggered when deleting a schedule
- `clickSchedule` - Triggered when clicking on a schedule
- `afterRenderSchedule` - Triggered after a schedule is rendered

These events are used to implement the interactive behaviors of the calendar while maintaining synchronization with the backend data.

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:222-330]()

## Summary

The Calendar and Scheduling module provides a powerful and flexible system for managing personal schedules within the Personal Management System. Its key strengths include:

1. Interactive UI with multiple views (daily, weekly, monthly)
2. Support for multiple calendar categories with color coding
3. Comprehensive schedule management (create, update, delete)
4. Search functionality for quick access to schedules
5. Integration with the backend for persistent storage

The implementation leverages the TUI Calendar library while adding custom logic for backend integration and enhanced user experience.

---

# Page: Modules

# Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Action/Modules/Issues/MyIssuesAction.php](src/Action/Modules/Issues/MyIssuesAction.php)
- [src/Controller/Core/Repositories.php](src/Controller/Core/Repositories.php)
- [src/Controller/Modules/Issues/MyIssuesController.php](src/Controller/Modules/Issues/MyIssuesController.php)
- [src/DTO/Modules/Issues/IssueCardDTO.php](src/DTO/Modules/Issues/IssueCardDTO.php)
- [src/Entity/Modules/Issues/MyIssue.php](src/Entity/Modules/Issues/MyIssue.php)
- [src/Entity/Modules/Issues/MyIssueProgress.php](src/Entity/Modules/Issues/MyIssueProgress.php)
- [src/Migrations/Version20200425125908.php](src/Migrations/Version20200425125908.php)
- [src/assets/translations/en/modules.en.yaml](src/assets/translations/en/modules.en.yaml)
- [templates/modules/my-issues/components/my-issue-card.twig](templates/modules/my-issues/components/my-issue-card.twig)
- [translations/messages.en.yaml](translations/messages.en.yaml)

</details>



This page provides an overview of the modular architecture of the Personal Management System (PMS). It describes the various functional modules that make up the system, their purposes, and how they relate to each other. For information about the core system architecture, see [Core Architecture](#2).

## Module System Overview

The Personal Management System is built around a modular architecture that separates functionality into distinct, purpose-specific modules. Each module represents a specific domain of personal information management, such as notes, finances, passwords, or file storage. This modular approach allows for:

1. Clean separation of concerns
2. Independent development and testing
3. Easy extension of functionality
4. User-focused organization of data

Each module typically consists of:
- Controller classes that handle HTTP requests
- Entity classes that represent the data model
- Repository classes for database operations
- Templates for rendering the UI
- JavaScript for client-side functionality

```mermaid
flowchart TD
    subgraph "PMS Module Structure"
        M["Module"] --> C["Controllers"]
        M --> E["Entities"]
        M --> R["Repositories"]
        M --> T["Templates"]
        M --> J["JavaScript"]
    end
```

Sources: [src/Controller/Core/Repositories.php:77-114]()

## Module Organization

The modules in PMS are organized into several categories based on their primary function:

```mermaid
flowchart TD
    PMS["Personal Management System"]

    PMS --> Core["Core Modules"]
    PMS --> Productivity["Productivity Modules"]
    PMS --> Financial["Financial Modules"]
    PMS --> Storage["Storage Modules"]
    PMS --> LifeManagement["Life Management Modules"]

    Core --> Dashboard["Dashboard"]
    Core --> Settings["Settings"]

    Productivity --> Notes["Notes"]
    Productivity --> Todo["Todo/Goals"]
    Productivity --> Issues["Issues"]
    Productivity --> Contacts["Contacts"]
    Productivity --> Passwords["Passwords"]
    
    Financial --> Payments["Payments"]
    Financial --> Reports["Reports"]
    Financial --> Shopping["Shopping"]
    
    Storage --> Files["Files"]
    Storage --> Images["Images"]
    Storage --> Videos["Video"]
    Storage --> Upload["Upload Management"]
    
    LifeManagement --> Job["Job/Career"]
    LifeManagement --> Schedules["Schedules"]
    LifeManagement --> Travels["Travels"]
    LifeManagement --> Achievements["Achievements"]
```

Sources: [translations/messages.en.yaml:9-14](), [src/Controller/Core/Repositories.php:77-114]()

## Module Registry

The PMS maintains a central registry of modules through repository constants defined in the `Repositories` class. This allows the system to consistently reference and access module-specific repositories throughout the application.

| Module Name | Repository Constant | Purpose |
|-------------|---------------------|---------|
| Notes | MY_NOTES_REPOSITORY_NAME | Managing notes and categorized information |
| Passwords | MY_PASSWORDS_REPOSITORY_NAME | Storing encrypted credentials |
| Payments | MY_PAYMENTS_MONTHLY_REPOSITORY_NAME | Tracking financial transactions |
| Issues | MY_ISSUES_REPOSITORY | Managing ongoing issues and their progress |
| Todo | MY_TODO_REPOSITORY | Tracking tasks and goals |
| Contacts | MY_CONTACT_REPOSITORY | Managing personal contacts |
| Files/Images/Video | FILE_TAGS_REPOSITORY | Storing and organizing files |
| Schedules | MY_SCHEDULE_REPOSITORY | Managing calendar and recurring events |

Sources: [src/Controller/Core/Repositories.php:77-114]()

## Module Implementation Pattern

Each module in the PMS follows a consistent implementation pattern, using a combination of Controllers, Actions, Entities, and Repositories.

```mermaid
classDiagram
    class ModulesController {
        +MODULE_NAME_ISSUES
        +MODULE_NAME_TODO
        +MODULE_NAME_NOTES
        +MODULE_NAME_PASSWORDS
    }
    
    class MyIssuesController {
        -app: Application
        +findIssueById(entityId): MyIssue
        +saveIssue(issue): void
        +buildIssuesCardsDtosFromIssues(issues): IssueCardDTO[]
    }
    
    class MyIssuesAction {
        -TWIG_TEMPLATE_PENDING_ISSUES
        -app: Application
        -controllers: Controllers
        +displayPendingIssues(request): Response
        +renderTemplate(): Response
    }
    
    class MyIssue {
        -id: int
        -deleted: bool
        -resolved: bool
        -name: string
        -information: string
        -issueContact: Collection
        -issueProgress: Collection
        -showOnDashboard: bool
        -todo: MyTodo
    }
    
    class IssueCardDTO {
        -issue: MyIssue
        -issueContactsByIcon: array
        -issueContactsCount: int
        -issueProgressCount: int
        -issueLastContact: DateTime
        -issueLastProgress: DateTime
        -waitingTodo: string[]
    }
    
    ModulesController <-- MyIssuesController
    MyIssuesController <-- MyIssuesAction
    MyIssuesController --> MyIssue
    MyIssuesController --> IssueCardDTO
```

Sources: [src/Controller/Modules/Issues/MyIssuesController.php:20-170](), [src/Action/Modules/Issues/MyIssuesAction.php:26-166](), [src/Entity/Modules/Issues/MyIssue.php:18-268](), [src/DTO/Modules/Issues/IssueCardDTO.php:8-143]()

## Core Modules

### Dashboard

The Dashboard module provides an overview of key information from other modules, displaying widgets that summarize data from various parts of the system.

### Settings

The Settings module allows configuration of system parameters and module-specific settings, including appearance, behavior, and integration options.

## Productivity Modules

### Notes

The Notes module enables the creation and organization of rich text notes, with support for categories, formatting, and media embedding.

### Todo/Goals

The Todo/Goals module provides task and goal tracking functionality, allowing users to create lists of tasks with progress tracking.

### Issues

The Issues module helps track ongoing issues or cases that need resolution. It includes functionality for recording contacts, progress updates, and linking to Todo items.

```mermaid
flowchart TD
    subgraph "Issues Module Structure"
        MI["MyIssue"] --> MIC["MyIssueContact"]
        MI --> MIP["MyIssueProgress"]
        MI --> MT["MyTodo"]
        
        MI --- deleted["deleted: bool"]
        MI --- resolved["resolved: bool"]
        MI --- name["name: string"]
        MI --- info["information: string"]
        MI --- dashboard["showOnDashboard: bool"]
        
        MIC --- date1["date: DateTime"]
        MIC --- info1["information: string"]
        MIC --- icon["icon: string"]
        
        MIP --- date2["date: DateTime"]
        MIP --- info2["information: string"]
    end
```

Sources: [src/Entity/Modules/Issues/MyIssue.php:18-268](), [src/Entity/Modules/Issues/MyIssueProgress.php:13-112]()

### Contacts

The Contacts module manages personal and professional contact information, with support for grouping, categorization, and custom fields.

### Passwords

The Passwords module securely stores and organizes passwords and credentials, with encryption and clipboard integration.

## Financial Modules

### Payments

The Payments module tracks financial transactions, including monthly payments, bills, incomes, and money owed.

### Reports

The Reports module generates summaries and visualizations based on data from the financial modules, providing insights into spending patterns and savings.

### Shopping

The Shopping module helps plan future purchases and track product prices across different stores.

## Storage Modules

### Files, Images, and Videos

These modules provide functionality for uploading, organizing, and viewing different types of files, with specialized interfaces for each file type.

### Upload Management

The Upload Management module controls the organization and transfer of files between different directories in the system.

## Life Management Modules

### Job/Career

The Job module helps track afterhours work, holidays, and other job-related information.

### Schedules

The Schedules module provides calendar functionality with support for recurring events and reminders.

### Travels

The Travels module helps organize travel ideas and plans, including locations, images, and maps.

### Achievements

The Achievements module tracks personal accomplishments and milestones.

## Module Integration

Modules in PMS can interact and share data through several mechanisms:

```mermaid
flowchart TD
    subgraph "Module Integration"
        Entity["Entity Relations"] --> |"One-to-One/Many"| Cross["Cross-Module References"]
        Interface["Interfaces"] --> |"Implements"| Common["Common Behavior"]
        Controller["Controllers"] --> |"Access"| Multi["Multiple Repositories"]
        DTO["Data Transfer Objects"] --> |"Aggregate"| Data["Data from Multiple Sources"]
    end
```

One significant example is the relationship between Issues and Todo modules:

```mermaid
flowchart LR
    subgraph "Issues-Todo Integration"
        MI["MyIssue"] <--> |"RelatesToMyTodoInterface"| MT["MyTodo"]
        MI --> |"buildIssuesCardsDtosFromIssues()"| ICARDTO["IssueCardDTO"]
        ICARDTO --> |"contains"| TodoItems["waitingTodo[] list"]
    end
```

This integration allows:
1. Issues to have associated Todo lists
2. Display of uncompleted Todo items within Issue cards
3. Navigation between related Issues and Todo items

Sources: [src/Entity/Modules/Issues/MyIssue.php:253-263](), [src/Controller/Modules/Issues/MyIssuesController.php:44-120]()

## Module UI Components

Each module presents its data through specialized UI components that are rendered in the application's interface:

```mermaid
flowchart TD
    subgraph "Module UI Integration"
        Sidebar["Sidebar Menu"] --> |"Navigation"| ModulePages["Module Pages"]
        ModulePages --> |"Renders"| Components["UI Components"]
        Components --> Cards["Cards"]
        Components --> Tables["DataTables"]
        Components --> Forms["Forms"]
        Components --> Gallery["Galleries"]
        Components --> Calendar["Calendars"]
    end
```

The Issues module, for example, uses a card-based interface for displaying issue information:

```mermaid
flowchart TD
    subgraph "Issues UI Components"
        IssueCard["Issue Card"] --> Header["Header/Name"]
        IssueCard --> Contact["Contact Information"]
        IssueCard --> Progress["Progress Updates"]
        IssueCard --> Actions["Action Buttons"]
        
        Actions --> Edit["Edit Issue"]
        Actions --> Remove["Remove Issue"]
        Actions --> AddRecords["Add Records"]
        Actions --> TodoLink["Todo Integration"]
        Actions --> Preview["Preview Details"]
    end
```

Sources: [templates/modules/my-issues/components/my-issue-card.twig:1-240]()

## Security and Access Control

Modules implement security through the System Lock feature, which can restrict access to sensitive information:

```mermaid
flowchart LR
    subgraph "Module Security"
        Lock["System Lock"] --> |"Controls"| Access["Resource Access"]
        Access --> |"isAllowedToSeeResource()"| Visibility["Module Visibility"]
        Access --> |"LockedResource"| Protection["Data Protection"]
    end
```

The Issues module demonstrates this with Todo integration:

```javascript
{% if isAllowedToSeeResource(issueCardDto.issue().getId(), LOCKED_RESOURCE_TYPE_ENTITY, MODULE_NAME_TODO) %}
    // Show Todo integration UI
{% endif %}
```

Sources: [templates/modules/my-issues/components/my-issue-card.twig:194-214]()

## Module Translations

Each module has dedicated translations for UI elements, stored in translation files:

```mermaid
flowchart TD
    subgraph "Module Translations"
        TransFile["messages.en.yaml"] --> |"Contains"| ModuleSection["Module-Specific Sections"]
        ModuleSection --> Labels["UI Labels"]
        ModuleSection --> Messages["System Messages"]
        ModuleSection --> Descriptions["Module Descriptions"]
    end
```

For example, the Issues module has translations like:

```yaml
issues:
  title: Pending issues
  card:
    lastContactDate: "Last contact date: "
    lastProgressDate: "Last progress date: "
```

Sources: [translations/messages.en.yaml:638-673](), [src/assets/translations/en/modules.en.yaml:638-673]()

## Summary

The modular architecture of the Personal Management System provides a comprehensive and flexible framework for personal data management. Each module specializes in handling a specific aspect of personal information, from productivity tools like Notes and Issues to financial tracking through Payments and Reports. 

The system's strength lies in its consistent module implementation pattern and the integration capabilities between modules, allowing for a cohesive user experience while maintaining separation of concerns in the codebase.

---

# Page: Notes System

# Notes System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Action/Modules/Notes/MyNotesCategoriesAction.php](src/Action/Modules/Notes/MyNotesCategoriesAction.php)
- [src/Controller/Modules/Notes/MyNotesCategoriesController.php](src/Controller/Modules/Notes/MyNotesCategoriesController.php)
- [src/Controller/Modules/Notes/MyNotesController.php](src/Controller/Modules/Notes/MyNotesController.php)
- [src/Entity/Modules/Notes/MyNotes.php](src/Entity/Modules/Notes/MyNotes.php)
- [src/Entity/Modules/Notes/MyNotesCategories.php](src/Entity/Modules/Notes/MyNotesCategories.php)
- [src/Repository/Modules/Notes/MyNotesCategoriesRepository.php](src/Repository/Modules/Notes/MyNotesCategoriesRepository.php)
- [src/Repository/Modules/Notes/MyNotesRepository.php](src/Repository/Modules/Notes/MyNotesRepository.php)
- [src/Twig/Modules/Notes/MyNotes.php](src/Twig/Modules/Notes/MyNotes.php)
- [src/Twig/System/LockedResource.php](src/Twig/System/LockedResource.php)
- [src/assets/translations/en/modules.en.yaml](src/assets/translations/en/modules.en.yaml)
- [templates/modules/my-notes/components/note-edit-modal-body.html.twig](templates/modules/my-notes/components/note-edit-modal-body.html.twig)
- [templates/page-elements/components/sidebar/menu-nodes/notes-categories.twig](templates/page-elements/components/sidebar/menu-nodes/notes-categories.twig)
- [translations/messages.en.yaml](translations/messages.en.yaml)

</details>



The Notes System is a module in the Personal Management System that allows users to create, organize, and manage personal notes with rich text formatting capabilities. Notes are organized into categories with hierarchical parent-child relationships, and the module provides features for locking sensitive notes, customizing categories with icons and colors, and rich text editing.

## Data Model

The Notes System is built on two primary entities that form the foundation of its functionality.

```mermaid
classDiagram
    class MyNotesCategories {
        +int id
        +string name
        +string icon
        +string color
        +string parentId
        +bool deleted
        +Collection note
        +getName()
        +getIcon()
        +getColor()
        +getParentId()
        +isDeleted()
    }
    
    class MyNotes {
        +int id
        +string Title
        +string Body
        +bool deleted
        +MyNotesCategories category
        +getTitle()
        +getBody()
        +getCategory()
        +isDeleted()
    }
    
    MyNotesCategories "1" -- "0..*" MyNotes : "contains"
    MyNotesCategories "0..1" -- "0..*" MyNotesCategories : "parent-child"
```

Sources:
- [src/Entity/Modules/Notes/MyNotesCategories.php:24-176]()
- [src/Entity/Modules/Notes/MyNotes.php:13-88]()

### MyNotesCategories Entity

The `MyNotesCategories` entity represents a category that can contain notes and can have parent-child relationships with other categories. Key properties include:

- `id`: Unique identifier for the category
- `name`: Display name of the category
- `icon`: FontAwesome icon class (e.g., "fa-book")
- `color`: Hexadecimal color code stored without the # symbol
- `parentId`: Reference to parent category (if any)
- `deleted`: Flag for soft deletion (0 = active, 1 = deleted)

Categories can have a hierarchical structure, with a parent-child relationship that allows for nested categories. The `setParentId()` method includes validation to prevent a category from being its own parent.

### MyNotes Entity

The `MyNotes` entity represents an individual note that belongs to a category. Key properties include:

- `id`: Unique identifier for the note
- `Title`: Note title
- `Body`: Rich text content of the note (can include HTML formatting)
- `deleted`: Flag for soft deletion
- `category`: ManyToOne relationship to the MyNotesCategories entity

## Category Hierarchy Management

A key feature of the Notes System is its ability to manage hierarchical category structures, allowing users to organize notes in a logical tree format.

```mermaid
graph TD
    A["MyNotesCategoriesController.buildParentsChildrenCategoriesHierarchy()"] --> B["buildCategoriesDepths()"]
    B --> C["myNotesCategoriesRepository.findAllNotDeleted()"]
    A --> D["buildParentChildDtoForHierarchy()"]
    D --> E["myNotesCategoriesRepository.getChildrenCategoriesForCategoriesIds()"]
    E --> D
    D --> F["ParentChildDTO objects"]
```

Sources:
- [src/Controller/Modules/Notes/MyNotesCategoriesController.php:46-76]()
- [src/Controller/Modules/Notes/MyNotesCategoriesController.php:171-194]()
- [src/Controller/Modules/Notes/MyNotesCategoriesController.php:200-228]()

The hierarchy management process:

1. `buildCategoriesDepths()` calculates the depth level of each category in the hierarchy
2. `buildParentChildDtoForHierarchy()` recursively constructs a tree of ParentChildDTO objects
3. The resulting hierarchy is used for rendering the category selection dropdown and sidebar navigation

The depth calculation is particularly important as it determines how categories are visually nested in the UI:

```php
// From buildCategoriesDepths() method
while( $hasParent ){
    $parentId = $currentlyCheckedCategory->getParentId();
    if( empty($parentId) ){
        break;
    }
    $parentCategory = $this->app->repositories->myNotesCategoriesRepository->find($parentId);
    $currentlyCheckedCategory = $parentCategory;
    $depth++;
}
```

## Category Visibility Rules

The Notes System implements sophisticated visibility rules that determine which categories are displayed to the user:

```mermaid
graph TD
    A["getAccessibleCategories()"] --> B["lockedResourceRepository.buildIsLockForRecordTypeAndTargetStatement()"]
    A --> C["myNotesCategoriesRepository.buildHaveCategoriesNotesStatement()"]
    A --> D["myNotesCategoriesRepository.getCategories()"]
    A --> E["hasCategoryFamilyVisibleNotes()"]
    E --> F["isAllowedToSeeResource()"]
```

Sources:
- [src/Controller/Modules/Notes/MyNotesCategoriesController.php:91-150]()
- [src/Controller/Modules/Notes/MyNotesController.php:44-100]()

Categories are visible in the sidebar menu only if they meet ALL of these conditions:

1. They are not soft-deleted
2. They contain at least one non-deleted note OR have a child category with notes
3. They are not locked OR the user has provided the correct lock password
4. Their notes are not all locked OR the user has provided the correct lock password

The `hasCategoryFamilyVisibleNotes()` method is crucial for this process, as it recursively checks if a category or any of its descendants have visible notes:

```php
// Check lock and make sure that there are some notes visible
foreach( $notes as $index => $note ){
    $noteId = $note->getId();
    if( !$this->lockedResourceController->isAllowedToSeeResource($noteId, LockedResource::TYPE_ENTITY, ModulesController::MODULE_NAME_NOTES, false, $isAllowedToSeeResourceStmt) ){
        unset($notes[$index]);
    }
}
```

## Note Management

Notes are managed through a set of controllers and repositories that handle CRUD operations.

```mermaid
graph TD
    A["Client-side JavaScript"] --> B["AJAX Requests"]
    B --> C["MyNotesController methods"]
    C --> D["MyNotesRepository.getNotesByCategoriesIds()"]
    D --> E["Database"]
    C --> F["LockedResourceController.isAllowedToSeeResource()"]
```

Sources:
- [src/Controller/Modules/Notes/MyNotesController.php:14-128]()
- [src/Repository/Modules/Notes/MyNotesRepository.php:31-39]()

Key methods in the note management flow:

- `MyNotesController.getOneById()`: Retrieves a single note by ID
- `MyNotesController.getNotesByCategoriesIds()`: Gets all notes in specified categories
- `MyNotesRepository.getNotesByCategoriesIds()`: Database query to fetch notes by category IDs

## User Interface Components

The Notes System offers a rich user interface with several key components.

### TinyMCE Note Editor

```mermaid
graph TD
    A["note-edit-modal-body.html.twig"] --> B["TinyMCE editor"]
    B --> C["edit-note button"]
    B --> D["save-note button"]
    B --> E["delete-note button"]
    F["Category Selector"] --> G["buildParentsChildrenCategoriesHierarchy()"]
```

Sources:
- [templates/modules/my-notes/components/note-edit-modal-body.html.twig:1-35]()

The note editor modal includes:

1. A TinyMCE rich text editor for formatting content
2. A category selector dropdown that displays the hierarchical category structure
3. Buttons for editing, saving, and deleting notes

The editor supports rich text formatting and special functionality such as code formatting and pasting images from clipboard.

### Sidebar Navigation

```mermaid
graph TD
    A["notes-categories.twig"] --> B["getAccessibleNotesCategories() Twig function"]
    B --> C["MyNotesCategoriesController.getAccessibleCategories()"]
    A --> D["isNotesCategoryActive() Twig function"]
    D --> E["myNotesRepository.countNotesInCategoryByCategoryId()"]
    A --> F["Recursive rendering for subcategories"]
```

Sources:
- [templates/page-elements/components/sidebar/menu-nodes/notes-categories.twig:1-61]()
- [src/Twig/Modules/Notes/MyNotes.php:37-92]()

The sidebar navigation displays categories with notes in a hierarchical tree structure. Key features:

1. Only shows categories that contain notes (checked with `isNotesCategoryActive()`)
2. Visually represents the hierarchy with indentation and expand/collapse controls
3. Uses the category's custom icon and color for visual identification
4. Categories without notes are displayed as disabled links

### Category Settings Interface

```mermaid
graph TD
    A["MyNotesCategoriesAction.display()"] --> B["submitForm()"]
    B --> C["hasCategoryChildWithThisName()"]
    A --> D["renderTemplate()"]
    D --> E["noteCategoryForm()"]
    D --> F["MyNotesCategoriesController.findAllNotDeleted()"]
    D --> G["MyNotesCategoriesController.buildParentsChildrenCategoriesHierarchy()"]
```

Sources:
- [src/Action/Modules/Notes/MyNotesCategoriesAction.php:53-70]()
- [src/Action/Modules/Notes/MyNotesCategoriesAction.php:122-143]()
- [src/Action/Modules/Notes/MyNotesCategoriesAction.php:150-178]()

The category settings page allows users to:

1. Create new categories with custom names, icons, and colors
2. Establish parent-child relationships between categories
3. Edit existing categories
4. Delete categories (with validation to prevent orphaning notes)

When creating a new category, the system checks if a category with the same name already exists under the selected parent to prevent duplicates:

```php
// Validation in submitForm() method
$categoryHasChildWithThisName = $this->controllers->getMyNotesCategoriesController()->hasCategoryChildWithThisName($name, $parentId);
if ($categoryHasChildWithThisName) {
    $message = $this->app->translator->translate('notes.category.error.categoryWithThisNameAlreadyExistsInThisParent');
    return new JsonResponse($message, Response::HTTP_CONFLICT);
}
```

## System Lock Integration

The Notes System integrates with the System Lock feature to provide privacy protection for sensitive notes.

```mermaid
graph TD
    A["MyNotesController.hasCategoryFamilyVisibleNotes()"] --> B["lockedResourceController.isAllowedToSeeResource()"]
    B --> C["lockedResourceRepository.buildIsLockForRecordTypeAndTargetStatement()"]
    B --> D["lockedResourceRepository.executeIsLockForRecordTypeAndTargetStatement()"]
    E["Twig template"] --> F["isAllowedToSeeResource() Twig function"]
    F --> G["LockedResourceController.isAllowedToSeeResource()"]
```

Sources:
- [src/Controller/Modules/Notes/MyNotesController.php:44-100]()
- [src/Twig/System/LockedResource.php:98-109]()

The System Lock feature allows:

1. Locking individual notes
2. Locking entire categories (which hides all notes within)
3. A separate lock password distinct from the main login password
4. Hiding locked content from the UI unless the lock password is provided

This provides an additional layer of security for sensitive information stored in notes.

## Conclusion

The Notes System in the Personal Management System provides a comprehensive solution for organizing and managing personal notes with a focus on flexibility, rich formatting, and privacy. The hierarchical category structure allows for logical organization, while the TinyMCE editor enables rich text formatting. The integration with the System Lock feature ensures that sensitive notes can be protected with an additional password layer.

The architecture follows a clean MVC pattern with clear separation between data models (entities), business logic (controllers), and presentation (templates), making it maintainable and extensible.

---

# Page: Issues Tracking

# Issues Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Action/Modules/Issues/MyIssuesAction.php](src/Action/Modules/Issues/MyIssuesAction.php)
- [src/Controller/Core/Repositories.php](src/Controller/Core/Repositories.php)
- [src/Controller/Modules/Issues/MyIssuesController.php](src/Controller/Modules/Issues/MyIssuesController.php)
- [src/DTO/Modules/Issues/IssueCardDTO.php](src/DTO/Modules/Issues/IssueCardDTO.php)
- [src/Entity/Modules/Issues/MyIssue.php](src/Entity/Modules/Issues/MyIssue.php)
- [src/Entity/Modules/Issues/MyIssueProgress.php](src/Entity/Modules/Issues/MyIssueProgress.php)
- [src/Migrations/Version20200425125908.php](src/Migrations/Version20200425125908.php)
- [src/assets/scripts/index.js](src/assets/scripts/index.js)
- [templates/modules/my-issues/components/my-issue-card.twig](templates/modules/my-issues/components/my-issue-card.twig)
- [templates/modules/my-notes/components/note-edit-modal.html.twig](templates/modules/my-notes/components/note-edit-modal.html.twig)
- [templates/page-elements/components/dialogs/bodies/preview-issue-details.twig](templates/page-elements/components/dialogs/bodies/preview-issue-details.twig)

</details>



## Overview

The Issues Tracking module provides functionality for monitoring and managing ongoing issues or problems within the Personal Management System (PMS). This module enables users to document issue details, track communication history, record progress updates, and link related to-do items to issues. It serves as a lightweight ticketing system for personal use.

Unlike the Notes system ([Notes System](#5.1)) which focuses on information storage, the Issues Tracking module emphasizes state management, progress tracking, and issue resolution workflows.

Sources: [src/Entity/Modules/Issues/MyIssue.php:18-19](), [src/Action/Modules/Issues/MyIssuesAction.php:19-25]()

## Architecture

The Issues Tracking module follows the standard architecture of the PMS with distinct layers for entities, repositories, controllers, actions, and templates.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["Issue Cards + Preview Dialogs"]
    end
    
    subgraph "Controllers"
        MA["MyIssuesAction"]
        MC["MyIssuesController"]
    end
    
    subgraph "Data Layer"
        DTO["IssueCardDTO"]
        
        subgraph "Entities"
            MI["MyIssue"]
            MIC["MyIssueContact"]
            MIP["MyIssueProgress"]
        end
        
        subgraph "Repositories"
            MIR["MyIssueRepository"]
            MICR["MyIssueContactRepository"]
            MIPR["MyIssueProgressRepository"]
        end
    end
    
    UI --> MA
    MA --> MC
    MC --> MIR
    MC --> MICR
    MC --> MIPR
    
    MIR --> MI
    MICR --> MIC
    MIPR --> MIP
    
    MC --> DTO
    DTO --> UI
```

The module follows a typical MVC pattern with:
- Controllers handling business logic and data processing
- Entities representing the data model
- Repositories handling data persistence
- Templates for rendering the user interface

Sources: [src/Controller/Modules/Issues/MyIssuesController.php:20-31](), [src/Action/Modules/Issues/MyIssuesAction.php:26-45]()

## Data Model

The Issues Tracking module consists of three main entities that form the core data model:

```mermaid
erDiagram
    MyIssue ||--o{ MyIssueContact : "tracks communications via"
    MyIssue ||--o{ MyIssueProgress : "records progress with"
    MyIssue ||--o| MyTodo : "may link to"
    
    MyIssue {
        int id
        string name
        string information
        boolean deleted
        boolean resolved
        boolean showOnDashboard
    }
    
    MyIssueContact {
        int id
        string information
        string icon
        datetime date
        boolean deleted
    }
    
    MyIssueProgress {
        int id
        string information
        datetime date
        boolean deleted
    }
    
    MyTodo {
        int id
        string name
        collection myTodoElement
    }
```

Key characteristics:
- **MyIssue**: The central entity representing an issue with a name, detailed information, and status flags
- **MyIssueContact**: Represents communication events related to an issue (calls, emails, meetings, etc.)
- **MyIssueProgress**: Documents progress updates or developments for an issue
- **Integration with MyTodo**: Optional connection to the Todo module for tracking action items related to the issue

Sources: [src/Entity/Modules/Issues/MyIssue.php:18-268](), [src/Entity/Modules/Issues/MyIssueProgress.php:13-112](), [src/Migrations/Version20200425125908.php:25-29]()

## Issue Card System

Issues are displayed as visual cards in the interface. Each card provides a compact view of the issue with key information and available actions.

```mermaid
flowchart LR
    subgraph "Issue Card Components"
        Header["Header: Issue Name"]
        ContactInfo["Contact Information Section"]
        ProgressInfo["Progress Information Section"]
        Actions["Actions Bar"]
    end
    
    subgraph "DTO"
        IssueCardDTO["IssueCardDTO"]
    end
    
    subgraph "Entity Data"
        MI["MyIssue"]
        MIC["MyIssueContacts"]
        MIP["MyIssueProgress"]
        TodoItems["Linked Todo Items"]
    end
    
    MI --> IssueCardDTO
    MIC --> IssueCardDTO
    MIP --> IssueCardDTO
    TodoItems --> IssueCardDTO
    
    IssueCardDTO --> Header
    IssueCardDTO --> ContactInfo
    IssueCardDTO --> ProgressInfo
    IssueCardDTO --> Actions
```

The IssueCardDTO (Data Transfer Object) aggregates all necessary information for displaying an issue card, including:
- The base issue entity
- Associated contacts grouped by icon
- Latest contact and progress dates
- Pending todo items (if a todo is linked)

Sources: [src/DTO/Modules/Issues/IssueCardDTO.php:8-142](), [templates/modules/my-issues/components/my-issue-card.twig:15-239]()

## Key Features

### 1. Issue Management

Issues can be created, updated, and marked as resolved. Each issue has:
- A name (title)
- Detailed information
- A resolution status
- An option to display on the dashboard

### 2. Contact Tracking

The system records communications related to issues:
- Date of contact
- Information about the communication
- Type of contact (represented by an icon)

Each issue card displays:
- The latest contact date
- A count of contacts grouped by type/icon

### 3. Progress Tracking

Progress updates can be recorded for each issue:
- Date of progress
- Details about the progress made

The issue card shows the latest progress date and a count of progress entries.

### 4. Todo Integration

Issues can be linked to todo items:
- Create a new todo from an issue
- Link an existing todo to an issue
- View pending todo items on the issue card

### 5. Dashboard Visibility

Issues can be toggled to appear on the dashboard, providing quick access to high-priority items.

Sources: [src/Controller/Modules/Issues/MyIssuesController.php:37-169](), [templates/modules/my-issues/components/my-issue-card.twig:141-234]()

## Issue Detail View

When viewing the details of an issue, a tabbed interface is provided with contacts and progress information:

```mermaid
flowchart TD
    MainHeader["Issue Name and Description"]
    
    subgraph "Tabbed Interface"
        ContactsTab["Contacts Tab"]
        ProgressTab["Progress Tab"]
    end
    
    subgraph "Contacts Tab Content"
        ContactsTable["DataTable of Contacts"]
        ContactActions["Edit/Delete Actions"]
    end
    
    subgraph "Progress Tab Content"
        ProgressAccordion["Accordion of Progress Updates"]
        ProgressActions["Edit/Delete Actions"]
    end
    
    MainHeader --> ContactsTab
    MainHeader --> ProgressTab
    
    ContactsTab --> ContactsTable
    ContactsTable --> ContactActions
    
    ProgressTab --> ProgressAccordion
    ProgressAccordion --> ProgressActions
```

The detailed view is implemented as a dialog that allows users to:
1. View all contacts and their details in a sortable table
2. View all progress updates in an accordion interface
3. Edit or delete individual contacts and progress updates

Sources: [templates/page-elements/components/dialogs/bodies/preview-issue-details.twig:1-126]()

## Integration with Other Modules

The Issues Tracking module integrates with other modules in the PMS to provide a comprehensive issue management experience:

```mermaid
flowchart TD
    subgraph "Issues Module"
        Issues["MyIssue"]
    end
    
    subgraph "Todo Module"
        Todo["MyTodo"]
        TodoElements["MyTodoElement"]
    end
    
    subgraph "Security Module"
        LRC["LockedResourceController"]
    end
    
    Issues -- "links to" --> Todo
    Todo -- "contains" --> TodoElements
    LRC -- "controls access to" --> Todo
    Issues -- "displays waiting items from" --> TodoElements
```

### Todo Integration

Issues can be linked to todo items, creating a workflow where:
1. An issue is created to track a problem
2. A todo is created or linked to manage action items
3. Progress on the todo is visible from the issue
4. The issue can be resolved once all todo items are completed

### Security Integration

The system integrates with the Security module to control access:
- The LockedResourceController determines if a user can see todo items linked to an issue
- Resources can be locked at the module or entity level

Sources: [src/Entity/Modules/Issues/MyIssue.php:253-264](), [src/Controller/Modules/Issues/MyIssuesController.php:61-72](), [templates/modules/my-issues/components/my-issue-card.twig:194-214]()

## User Interface Components

### Issue Card Component

The issue card provides a compact view of an issue with key information and actions:

| Section | Description |
|---------|-------------|
| Header | Contains the issue name with a popover for additional details |
| Contact Info | Shows the latest contact date and contact type counts |
| Progress Info | Shows the latest progress date and progress entry count |
| Actions | Provides buttons for common operations |

The actions available on an issue card include:
- Delete issue
- Toggle dashboard visibility
- Add contacts or progress
- Add/modify todo
- View detailed information

### Compact Mode

Issue cards have a compact display mode for dashboard widgets, showing:
- Issue name
- Latest contact date
- Latest progress date
- Waiting todo items (if available)

Sources: [templates/modules/my-issues/components/my-issue-card.twig:16-239]()

## Form Handling

The module provides three main forms for data input:

1. Issue Form - For creating and editing issues
2. Issue Contact Form - For adding communication records
3. Issue Progress Form - For adding progress updates

These forms are handled by the `MyIssuesAction` class which:
1. Receives the form submission
2. Validates the data
3. Passes valid data to the controller for saving
4. Refreshes the UI to show updated data

Sources: [src/Action/Modules/Issues/MyIssuesAction.php:112-154]()

## Workflow Example

A typical workflow for using the Issues Tracking module:

1. Create a new issue with a name and detailed information
2. Record contacts as communications happen (calls, emails, etc.)
3. Update progress as developments occur
4. Optionally create or link a todo for action items
5. Complete todo items as work progresses
6. Mark the issue as resolved when completed

This workflow enables tracking problems from identification to resolution while maintaining a history of communications and progress.

---

# Page: Financial Management

# Financial Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Action/Core/DialogsAction.php](src/Action/Core/DialogsAction.php)
- [src/Action/Modules/Payments/MyPaymentsBillsAction.php](src/Action/Modules/Payments/MyPaymentsBillsAction.php)
- [src/Controller/Core/Forms.php](src/Controller/Core/Forms.php)
- [src/Controller/Modules/Reports/ReportsController.php](src/Controller/Modules/Reports/ReportsController.php)
- [src/Form/Modules/Payments/MyPaymentsBills.php](src/Form/Modules/Payments/MyPaymentsBills.php)
- [src/Repository/Modules/Reports/ReportsRepository.php](src/Repository/Modules/Reports/ReportsRepository.php)
- [src/assets/scripts/core/ui/Actions/AbstractAction.ts](src/assets/scripts/core/ui/Actions/AbstractAction.ts)
- [src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts](src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts)
- [src/assets/scripts/core/ui/DataProcessor/Entity.ts](src/assets/scripts/core/ui/DataProcessor/Entity.ts)
- [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts](src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts)
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts](src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts)
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts](src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts)
- [src/assets/translations/en/dialogs.en.yaml](src/assets/translations/en/dialogs.en.yaml)
- [src/assets/translations/en/modules.en.yaml](src/assets/translations/en/modules.en.yaml)
- [templates/modules/my-payments/bills.html.twig](templates/modules/my-payments/bills.html.twig)
- [templates/modules/my-reports/components/charts/savings-each-month.twig](templates/modules/my-reports/components/charts/savings-each-month.twig)
- [templates/modules/my-reports/payments-charts.twig](templates/modules/my-reports/payments-charts.twig)
- [templates/modules/my-reports/savings-charts.twig](templates/modules/my-reports/savings-charts.twig)
- [templates/page-elements/components/sidebar/menu-nodes/my-reports.twig](templates/page-elements/components/sidebar/menu-nodes/my-reports.twig)
- [translations/messages.en.yaml](translations/messages.en.yaml)

</details>



The Financial Management module in the Personal Management System (PMS) provides comprehensive tools for tracking personal finances, including expenses, incomes, bills, debts, and product prices. This document describes the architecture, components, and functionality of the Financial Management system.

For information about reporting capabilities that use this financial data, see [Reports](#5.0).

## 1. Module Overview

```mermaid
graph TD
    subgraph "Financial Management Module"
        A["Monthly Payments"] --> G["Reports"]
        B["Recurring Payments"] --> G
        C["Money Owed"] --> G
        D["Incomes"] --> G
        E["Bills Management"] --> G
        F["Products Prices"] --> G
    end
    
    G --> H["Payment Summaries"]
    G --> I["Payment Charts"]
    G --> J["Savings Charts"] 
    G --> K["Historical Money Owed"]
```

The Financial Management module consists of six primary components that collect different types of financial data. This data is then processed by the reporting system to provide insights into spending patterns, savings, and financial obligations.

Sources:
- [src/assets/translations/messages.en.yaml:9-241]()
- [templates/page-elements/components/sidebar/menu-nodes/my-reports.twig:1-46]()

## 2. Core Architecture

The Financial Management system follows the Model-View-Controller (MVC) pattern and is fully integrated with the Symfony framework.

```mermaid
graph TD
    subgraph "Frontend"
        A["UI Components (Twig)"] --> B["Action Handlers (TS)"]
        B --> C["Data Processors (TS)"]
        C --> D["AJAX Calls"]
    end
    
    subgraph "Backend"
        D --> E["Controllers"]
        E --> F["Services"]
        F --> G["Repositories"]
        G --> H["Entities"]
        H --> I[(Database)]
    end
    
    subgraph "Reports Generation"
        G --> J["Report Repository"]
        J --> K["Data Aggregation"]
        K --> L["Chart Generation"]
        L --> M["UI Rendering"]
    end
```

Sources:
- [src/Controller/Core/Forms.php:1-236]()
- [src/Action/Modules/Payments/MyPaymentsBillsAction.php:1-244]()
- [src/Repository/Modules/Reports/ReportsRepository.php:1-254]()
- [src/Controller/Modules/Reports/ReportsController.php:1-58]()

## 3. Payment Management Components

### 3.1 Monthly Payments

The Monthly Payments component tracks regular expenses categorized by payment types (rent, groceries, utilities, etc.).

#### Core Features:
- Recording dated payments with amounts and descriptions
- Categorizing payments by customizable types
- Monthly summaries of expenses

#### Technical Implementation:

```mermaid
classDiagram
    class MyPaymentsMonthly {
        +date: DateTime
        +money: float
        +description: string
        +type: MyPaymentsSettings
        +makeUpdateData()
        +makeRemoveData()
        +makeCreateData()
    }
    
    class MyPaymentsSettings {
        +name: string
        +value: string
    }
    
    MyPaymentsMonthly --> MyPaymentsSettings : has type
```

Monthly payments are managed through data processors that handle CRUD operations and present data in a tabular format with summaries per month and per payment type.

Sources:
- [src/assets/scripts/core/ui/DataProcessor/Entity.ts:183-254]()
- [src/assets/translations/en/modules.en.yaml:330-345]()

### 3.2 Recurring Payments

The Recurring Payments component automates the recording of regular payments that occur on specific days each month.

#### Core Features:
- Setting up payments to recur on specific days of the month
- Automated insertion via cron jobs
- Customizable payment types

#### Technical Implementation:

```mermaid
classDiagram
    class MyRecurringPaymentsMonthly {
        +dayOfMonth: int
        +money: float
        +description: string
        +type: MyPaymentsSettings
        +makeUpdateData()
        +makeRemoveData()
        +makeCreateData()
    }
    
    MyRecurringPaymentsMonthly --> MyPaymentsSettings : has type
```

This system allows for hands-off management of predictable expenses like rent, subscriptions, and utility bills.

Sources:
- [src/assets/scripts/core/ui/DataProcessor/Entity.ts:256-325]()
- [src/assets/translations/en/modules.en.yaml:374-394]()

### 3.3 Money Owed

The Money Owed component tracks financial debts, both money owed to the user and money the user owes to others.

#### Core Features:
- Separate tracking of money owed by others and to others
- Per-target (person/company) summaries
- Support for different currencies
- Historical records of settled debts

#### Technical Implementation:

```mermaid
classDiagram
    class MyPaymentsOwed {
        +target: string
        +information: string
        +date: DateTime
        +amount: float
        +owedByMe: boolean
        +currency: Currency
        +makeUpdateData()
        +makeRemoveData()
        +makeCreateData()
    }
    
    class Currency {
        +name: string
        +symbol: string
        +multiplier: float
        +isDefault: boolean
    }
    
    MyPaymentsOwed --> Currency : uses
```

The system maintains separate tables for debts in both directions and provides summary calculations by target and overall.

Sources:
- [src/assets/scripts/core/ui/DataProcessor/Entity.ts:327-394]()
- [src/assets/translations/en/modules.en.yaml:287-314]()

### 3.4 Incomes

The Income component tracks all sources of monetary income with dates and categorization.

#### Core Features:
- Recording income with date, amount, and description
- Support for different currencies
- Integration with savings calculations

#### Technical Implementation:

```mermaid
classDiagram
    class MyPaymentsIncome {
        +information: string
        +date: DateTime
        +amount: float
        +currency: Currency
        +makeUpdateData()
        +makeRemoveData()
        +makeCreateData()
    }
    
    MyPaymentsIncome --> Currency : uses
```

Income data is essential for generating savings reports and understanding financial health.

Sources:
- [src/assets/scripts/core/ui/DataProcessor/Entity.ts:396-461]()
- [src/assets/translations/en/modules.en.yaml:315-329]()

### 3.5 Bills Management

The Bills component allows tracking of bills and their individual items, with planned versus actual spending visualization.

#### Core Features:
- Bill creation with start/end dates and planned amounts
- Itemized bill entries
- Visual indication of spending status (under budget, near budget, over budget)
- Accordion-style interface for easy navigation

#### Technical Implementation:

```mermaid
classDiagram
    class MyPaymentsBills {
        +startDate: DateTime
        +endDate: DateTime
        +name: string
        +information: string
        +plannedAmount: float
    }
    
    class MyPaymentsBillsItems {
        +amount: float
        +name: string
        +bill: MyPaymentsBills
        +date: DateTime
    }
    
    MyPaymentsBillsItems --> MyPaymentsBills : belongs to
```

The bills interface is color-coded based on spending relative to the planned amount, providing visual cues for budget management.

Sources:
- [src/Action/Modules/Payments/MyPaymentsBillsAction.php:1-244]()
- [src/Form/Modules/Payments/MyPaymentsBills.php:1-87]()
- [templates/modules/my-payments/bills.html.twig:1-136]()
- [src/assets/translations/en/modules.en.yaml:345-373]()

### 3.6 Products Prices

The Products Prices component tracks the prices of products across different markets.

#### Core Features:
- Recording product details including name, price, and market
- Categorizing products as accepted or rejected
- Sorting and filtering capabilities

#### Technical Implementation:

```mermaid
classDiagram
    class MyPaymentsProduct {
        +name: string
        +price: float
        +market: string
        +products: string
        +information: string
        +rejected: boolean
        +makeUpdateData()
        +makeRemoveData()
        +makeCreateData()
    }
```

This component helps with comparison shopping and price awareness.

Sources:
- [src/assets/scripts/core/ui/DataProcessor/Entity.ts:111-181]()
- [src/assets/translations/en/modules.en.yaml:270-286]()

## 4. Reports and Analysis

The Financial Management module includes robust reporting capabilities that transform raw financial data into actionable insights.

### 4.1 Data Flow for Report Generation

```mermaid
graph TD
    A["Financial Data"] --> B["ReportsController"]
    B --> C["ReportsRepository"]
    C --> D["SQL Queries"]
    D --> E["Aggregated Data"]
    E --> F["Chart Generation"]
    F --> G["Twig Templates"]
    G --> H["Rendered Reports"]
```

The reporting system extracts data from various financial components, applies SQL aggregations, and renders the results as charts and tables.

Sources:
- [src/Controller/Modules/Reports/ReportsController.php:1-58]()
- [src/Repository/Modules/Reports/ReportsRepository.php:1-254]()

### 4.2 Monthly Payment Summaries

Provides a monthly breakdown of all expenses, combining data from both monthly payments and bills.

#### Key Features:
- Month-by-month summaries
- Totals with and without bill amounts
- Chronological organization

The backend generates these summaries through complex SQL queries that join and aggregate data across multiple tables.

Sources:
- [src/Repository/Modules/Reports/ReportsRepository.php:29-143]()
- [src/assets/translations/en/modules.en.yaml:402-412]()

### 4.3 Payment Charts

Visual representations of spending patterns across time and categories.

#### Types of Charts:
- Total payments percentage by type (pie chart)
- Payments by type for each month (bar chart)
- Total payment amount for each month (line chart)

Charts are generated using ApexCharts with data from the reporting repository.

Sources:
- [src/Repository/Modules/Reports/ReportsRepository.php:149-229]()
- [templates/modules/my-reports/payments-charts.twig:1-56]()
- [src/assets/translations/en/modules.en.yaml:413-419]()

### 4.4 Savings Charts

Visualization of monthly savings (income minus expenses) over time.

#### Key Features:
- Monthly savings amounts
- Average monthly saving calculation
- Trend analysis over time

```mermaid
graph LR
    A["Monthly Incomes"] --> C["Savings Calculation"]
    B["Monthly Expenses"] --> C
    C --> D["Savings Chart"]
    D --> E["Average Calculation"]
```

Sources:
- [templates/modules/my-reports/components/charts/savings-each-month.twig:1-20]()
- [templates/modules/my-reports/savings-charts.twig:1-37]()
- [src/assets/translations/en/modules.en.yaml:420-426]()

### 4.5 Historical Money Owed

Tracks the history of settled debts, providing a record of past financial obligations.

#### Key Features:
- Separate tabs for money owed by me and to me
- Historical record keeping
- Complete debt lifecycle tracking

Sources:
- [src/Repository/Modules/Reports/ReportsRepository.php:234-252]()
- [src/assets/translations/en/modules.en.yaml:427-435]()

## 5. Dialog System Integration

The Financial Management module leverages the application's dialog system for CRUD operations on financial entities.

```mermaid
graph TD
    A["User Action"] --> B["Dialog Trigger"]
    B --> C["Dialog Logic Loader"]
    C --> D["Dialog Construction"]
    D --> E["Form Rendering"]
    E --> F["Form Submission"]
    F --> G["AJAX Controller Action"]
    G --> H["Entity Update"]
    H --> I["UI Refresh"]
```

Dialogs are used for editing bills, updating financial records, and managing other entities with a consistent user experience.

Sources:
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts:1-289]()
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts:1-43]()
- [src/Action/Core/DialogsAction.php:1-2499]()
- [src/assets/translations/en/dialogs.en.yaml:1-36]()

## 6. Integration with Other Modules

The Financial Management module is designed to work with other modules in the PMS:

- **Dashboard Integration**: Summary widgets display financial data on the main dashboard
- **Currency System**: Shared currency system used across all financial components
- **Reports Module**: Financial data feeds into the reporting system
- **Todo/Goals**: Financial goals can be linked to todo items and tracked

These integrations ensure that financial data is available throughout the system and contributes to a comprehensive personal management experience.

Sources:
- [src/assets/translations/messages.en.yaml:152-166]()
- [src/assets/translations/en/modules.en.yaml:436-453]()

## 7. Conclusion

The Financial Management module provides comprehensive tools for tracking personal finances across multiple dimensions: regular expenses, recurring payments, bills, debts, incomes, and product prices. The integrated reporting system transforms this data into actionable insights through summaries and visualizations.

The architecture follows MVC principles with clear separation between data storage (entities), business logic (controllers/services), and presentation (Twig templates and TypeScript UI components).

---

# Page: Password Management

# Password Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/bundles.php](config/bundles.php)
- [config/packages/doctrine_migrations.yaml](config/packages/doctrine_migrations.yaml)
- [config/packages/framework.yaml](config/packages/framework.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/Command/Crons/CronTransferDataToPmsIoCommand.php](src/Command/Crons/CronTransferDataToPmsIoCommand.php)
- [src/Form/Modules/Passwords/MyPasswordsType.php](src/Form/Modules/Passwords/MyPasswordsType.php)
- [src/Form/Type/PasswordpreviewType.php](src/Form/Type/PasswordpreviewType.php)
- [src/Kernel.php](src/Kernel.php)
- [src/Services/External/PmsIoService.php](src/Services/External/PmsIoService.php)
- [src/assets/scripts/Initializer.ts](src/assets/scripts/Initializer.ts)
- [src/assets/scripts/libs/generate-password/GeneratePassword.ts](src/assets/scripts/libs/generate-password/GeneratePassword.ts)
- [src/assets/translations/en/modules.en.yaml](src/assets/translations/en/modules.en.yaml)
- [symfony.lock](symfony.lock)
- [templates/core/form-types/passwordpreview/passwordpreview.html.twig](templates/core/form-types/passwordpreview/passwordpreview.html.twig)
- [templates/page-elements/components/forms/preview-password.twig](templates/page-elements/components/forms/preview-password.twig)
- [translations/messages.en.yaml](translations/messages.en.yaml)

</details>



This document provides a technical overview of the Password Management module in the Personal Management System (PMS). The module enables users to securely store, organize, and access their personal credentials with features like password encryption, password generation, and clipboard integration.

## Overview

The Password Management module allows users to:
- Store encrypted credentials (login, password, URL, description)
- Organize passwords into custom groups
- Generate secure passwords
- Copy passwords to clipboard with one click
- Securely transfer password data to external backup systems (PMS-IO)

### Password System Architecture

```mermaid
graph TD
    subgraph "Data Layer"
        A["MyPasswords Entity"] --> B["MyPasswordsGroups Entity"]
        A --> C["SpecShaper\EncryptBundle"]
    end
    
    subgraph "Form Layer"
        D["MyPasswordsType"] --> E["PasswordpreviewType"]
        E --> F["preview-password.twig"]
    end
    
    subgraph "UI Layer"
        G["Password Listing UI"] --> H["GeneratePassword.ts"]
        G --> I["CopyToClipboardAction"]
    end
    
    subgraph "Integration Layer"
        J["PmsIoService"] --> K["CronTransferDataToPmsIoCommand"]
        K --> L["PmsIoBridge"]
    end
    
    A <--> D
    F <--> G
    A <--> J
```

Sources:
- [src/Form/Modules/Passwords/MyPasswordsType.php]()
- [src/Form/Type/PasswordpreviewType.php]()
- [src/Command/Crons/CronTransferDataToPmsIoCommand.php]()
- [src/Services/External/PmsIoService.php]()
- [src/assets/scripts/libs/generate-password/GeneratePassword.ts]()

## Password Data Model

The Password Management module uses two primary entities to store password data:

```mermaid
classDiagram
    class MyPasswords {
        +int id
        +string login
        +string password (encrypted)
        +string url (optional)
        +string description
        +MyPasswordsGroups group
        +bool deleted
        +DateTime createdAt
        +DateTime updatedAt
    }
    
    class MyPasswordsGroups {
        +int id
        +string name
        +bool deleted
        +DateTime createdAt
        +DateTime updatedAt
    }
    
    MyPasswords "many" --> "1" MyPasswordsGroups : belongs to
```

Sources:
- [src/Services/External/PmsIoService.php:72-76]()
- [src/Services/External/PmsIoService.php:114-118]()

## User Interface Components

The Password Management module provides several user interface components to interact with password data:

### Password Form

The password form allows users to add or edit credentials. It includes fields for:
- Login
- Password (with visibility toggle and password generation)
- URL (optional)
- Description
- Group selection

The form is built using Symfony's form system with custom form types:

- `MyPasswordsType`: The main form type for password entities
- `PasswordpreviewType`: Custom form type that extends Symfony's `PasswordType` to add password visibility toggling

Sources:
- [src/Form/Modules/Passwords/MyPasswordsType.php:27-61]()
- [src/Form/Type/PasswordpreviewType.php]()
- [templates/core/form-types/passwordpreview/passwordpreview.html.twig]()
- [templates/page-elements/components/forms/preview-password.twig]()

### Password Generation

The system includes a password generator that creates secure random passwords. This functionality is implemented in JavaScript:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Password Form UI"
    participant Generator as "GeneratePassword.ts"
    participant Input as "Password Input Field"
    
    User->>UI: Click generate password button
    UI->>Generator: Call generatePassword(minLength, maxLength)
    Generator->>Generator: Create random password with required characteristics
    Generator->>Input: Set generated password as input value
    Input->>UI: Display password (masked)
```

The generator creates passwords with a mix of lowercase and uppercase letters, numbers, and special symbols. Password length is randomized between a minimum and maximum value.

Sources:
- [src/assets/scripts/libs/generate-password/GeneratePassword.ts:54-65]()
- [templates/page-elements/components/forms/preview-password.twig:22-36]()

## Password Security

### Encryption System

The password management system uses the `SpecShaperEncryptBundle` for encrypting sensitive data. When passwords are stored in the database, the password value is encrypted to ensure security.

```mermaid
flowchart TD
    A["User Input"] --> B["MyPasswordsType Form"]
    B --> C["MyPasswords Entity"]
    C --> D["SpecShaper\EncryptBundle"]
    D --> E["Encrypted Data"]
    E --> F["Database Storage"]
    
    G["Database Retrieval"] --> H["Encrypted Password"]
    H --> I["Decryption"]
    I --> J["Decrypted Password"]
    J --> K["JavaScript Clipboard"]
```

When displaying passwords in the UI, they are initially shown as masked (******) and can be revealed with a toggle button.

Sources:
- [config/bundles.php:16]()
- [src/Services/External/PmsIoService.php:52-53]()
- [src/Services/External/PmsIoService.php:86]()

### Clipboard Integration

One of the unique features of the password management system is its ability to decrypt passwords and insert them directly into the clipboard, allowing users to paste credentials without revealing them in the UI.

From the translations file, we can see this described as:
> Management of personal credentials. Support project-unique logic which is fetching, decrypting the password and inserting it directly into the clipboard (just press CTRL +V).

Sources:
- [translations/messages.en.yaml:176-179]()

## External Integration

### PMS-IO Synchronization

The Password Management system can sync password data with an external service called PMS-IO, which provides backup capabilities. This synchronization is handled by a cron command:

```mermaid
flowchart TD
    A["CronTransferDataToPmsIoCommand"] --> B["Check if allowed to insert"]
    B --> C{"Allowed?"}
    C -->|Yes| D["Retrieve all passwords & groups"]
    C -->|No| E["Exit with success"]
    
    D --> F["Encrypt sensitive fields"]
    F --> G["Insert passwords groups to PMS-IO"]
    G --> H["Insert passwords to PMS-IO"]
    H --> I["Set transfer done state"]
    
    I --> J["Exit with success"]
```

When transferring password data to PMS-IO, the system:
1. Retrieves all non-deleted password groups and passwords
2. Encrypts sensitive fields (login, password, URL, description) with an additional layer of encryption
3. Sends the data to PMS-IO via the `PmsIoBridge`
4. Sets the transfer state to "done"

Sources:
- [src/Command/Crons/CronTransferDataToPmsIoCommand.php:56-78]()
- [src/Command/Crons/CronTransferDataToPmsIoCommand.php:87-109]()
- [src/Services/External/PmsIoService.php:77-107]()

## UI Components and Interactions

The Password Management UI is initialized as part of the main application's initialization process. The relevant components include:

- `PasswordPreview`: Handles toggling password visibility
- `GeneratePassword`: Manages password generation functionality
- `CopyToClipboardAction`: Enables copying passwords to clipboard

These components are initialized in the `Initializer` class's initialization process.

Sources:
- [src/assets/scripts/Initializer.ts:52-53]()
- [src/assets/scripts/Initializer.ts:85]()
- [src/assets/scripts/Initializer.ts:96]()
- [src/assets/scripts/Initializer.ts:147-148]()

## Password Management Settings

The Password Management module includes a settings section that allows users to manage password groups. The settings page is located at the route corresponding to the following translation key:

```
passwords.settings.title: Passwords settings
```

This settings page allows users to add, edit, and remove password groups, which are used to categorize passwords.

Sources:
- [translations/messages.en.yaml:181-190]()
- [src/assets/translations/en/modules.en.yaml:180-190]()

## Summary

The Password Management module provides a comprehensive solution for securely storing and managing credentials. Key features include:

1. Secure storage with encryption
2. Password grouping for organization
3. Password visibility toggle
4. Secure password generation
5. Clipboard integration for easy credential use
6. External synchronization with PMS-IO

The implementation follows a well-structured approach with clear separation of concerns between data storage, form handling, UI components, and external integration.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Action/Core/DialogsAction.php](src/Action/Core/DialogsAction.php)
- [src/Action/Modules/Payments/MyPaymentsBillsAction.php](src/Action/Modules/Payments/MyPaymentsBillsAction.php)
- [src/Controller/Core/Forms.php](src/Controller/Core/Forms.php)
- [src/Form/Modules/Payments/MyPaymentsBills.php](src/Form/Modules/Payments/MyPaymentsBills.php)
- [src/assets/scripts/core/ajax/Ajax.ts](src/assets/scripts/core/ajax/Ajax.ts)
- [src/assets/scripts/core/ajax/AjaxEvents.ts](src/assets/scripts/core/ajax/AjaxEvents.ts)
- [src/assets/scripts/core/ui/Actions/AbstractAction.ts](src/assets/scripts/core/ui/Actions/AbstractAction.ts)
- [src/assets/scripts/core/ui/Actions/CreateAction.ts](src/assets/scripts/core/ui/Actions/CreateAction.ts)
- [src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts](src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts)
- [src/assets/scripts/core/ui/Actions/RemoveAction.ts](src/assets/scripts/core/ui/Actions/RemoveAction.ts)
- [src/assets/scripts/core/ui/Actions/UpdateAction.ts](src/assets/scripts/core/ui/Actions/UpdateAction.ts)
- [src/assets/scripts/core/ui/DataProcessor/Entity.ts](src/assets/scripts/core/ui/DataProcessor/Entity.ts)
- [src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts](src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts)
- [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts](src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts)
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts](src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts)
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts](src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts)
- [src/assets/scripts/core/ui/Ui.ts](src/assets/scripts/core/ui/Ui.ts)
- [src/assets/scripts/core/ui/list.js](src/assets/scripts/core/ui/list.js)
- [src/assets/scripts/libs/datatable/DataTable.ts](src/assets/scripts/libs/datatable/DataTable.ts)
- [src/assets/translations/en/dialogs.en.yaml](src/assets/translations/en/dialogs.en.yaml)
- [templates/modules/common/components/datatable-mass-actions.html.twig](templates/modules/common/components/datatable-mass-actions.html.twig)
- [templates/modules/my-files/components/files-list.html.twig](templates/modules/my-files/components/files-list.html.twig)
- [templates/modules/my-payments/bills.html.twig](templates/modules/my-payments/bills.html.twig)
- [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig](templates/page-elements/components/dialogs/bodies/files-transfer.html.twig)

</details>



This document provides an overview of the reusable UI components in the Personal Management System, their architecture, and how they interact. The UI components system creates a consistent user experience while enabling complex interactions through dialogs, data tables, actions, and AJAX integration.

For information about the frontend architecture as a whole, see [Frontend Architecture](#2.1). For navigation system details, see [Navigation System](#2.3).

## Component Architecture Overview

```mermaid
flowchart TD
    subgraph "User Interface Components"
        A["Dialogs System"] --> B["UI Rendering"]
        C["Actions System"] --> B
        D["DataTable System"] --> B
        E["Forms System"] --> B
        F["AJAX System"] --> B
    end
    
    subgraph "Dialog Components"
        A --> A1["DialogsAction (PHP)"]
        A --> A2["DialogLogic (TypeScript)"]
        A --> A3["CallableViaDataAttrsDialogs"]
    end
    
    subgraph "Actions Components"
        C --> C1["CreateAction"]
        C --> C2["UpdateAction"]
        C --> C3["RemoveAction"]
        C --> C4["EditViaTinyMceAction"]
    end
    
    subgraph "DataProcessor Components"
        DP["DataProcessor"] --> DP1["Entity"]
        DP --> DP2["SpecialAction"]
        C1 -.-> DP
        C2 -.-> DP
        C3 -.-> DP
    end
    
    subgraph "AJAX Components"
        F --> F1["Ajax Core"]
        F --> F2["AjaxEvents"]
        F --> F3["AjaxResponseDto"]
    end
    
    B --> UI["User Interface"]
```

Sources: [src/Action/Core/DialogsAction.php]()](https://github.com/Volmarg/personal-management-system/blob/master/src/Action/Core/DialogsAction.php), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts](), [src/assets/scripts/core/ui/Actions/AbstractAction.ts](), [src/assets/scripts/core/ui/DataProcessor/Entity.ts](), [src/assets/scripts/core/ajax/AjaxEvents.ts]()

## Dialog System

The Dialog System provides a standardized way to present modal dialogs throughout the application. It handles both the backend template generation and frontend display logic.

### Components of the Dialog System

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Element with data-call-dialog-on-click"
    participant CallableDialogs as "CallableViaDataAttrsDialogs"
    participant DialogLogic as "DialogLogicLoader"
    participant Ajax as "Ajax System"
    participant Backend as "DialogsAction (PHP)"
    participant DOM as "DOM (Dialog Display)"

    User->>UI: Clicks element
    UI->>CallableDialogs: Triggers event
    CallableDialogs->>DialogLogic: Gets DialogDataDto for dialog name
    CallableDialogs->>Ajax: Makes Ajax request
    Ajax->>Backend: POST request to dialog body endpoint
    Backend->>Backend: Builds dialog content
    Backend-->>Ajax: Returns AjaxResponse with template
    Ajax-->>CallableDialogs: Returns response
    CallableDialogs->>DOM: Renders dialog using BootboxWrapper
    CallableDialogs->>DialogLogic: Executes dialog callback
    DialogLogic->>DOM: Initializes components in dialog
```

Sources: [src/Action/Core/DialogsAction.php:34-548](), [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts:10-153](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts:33-289](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts:9-43]()

### Backend Dialog Templates

The backend provides a collection of dialog templates that are loaded based on the requested dialog type. The `DialogsAction` class handles these requests and returns the appropriate template through Ajax responses.

Key dialog templates include:

| Dialog Type | Template Constant | Purpose |
|-------------|-------------------|---------|
| Files Transfer | `TWIG_TEMPLATE_DIALOG_BODY_FILES_TRANSFER` | Transfer files between modules |
| Update Tags | `TWIG_TEMPLATE_DIALOG_BODY_UPDATE_TAGS` | Update file tags |
| New Folder | `TWIG_TEMPLATE_DIALOG_BODY_NEW_FOLDER` | Create a new folder |
| Upload | `TWIG_TEMPLATE_DIALOG_BODY_FILES_UPLOAD` | Upload files |
| Create Note | `TWIG_TEMPLATE_DIALOG_BODY_CREATE_NOTE` | Create a new note |
| Contact Card | `TWIG_TEMPLATE_DIALOG_BODY_EDIT_CREATE_CONTACT_CARD` | Create or edit contact cards |
| Issue Management | Multiple templates | Create, update, and view issues |

Sources: [src/Action/Core/DialogsAction.php:36-56](), [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig:1-43]()

### Frontend Dialog Logic

On the frontend, dialogs are handled through a series of TypeScript classes:

1. `CallableViaDataAttrsDialogs`: Attaches click events to elements with the `data-call-dialog-on-click` attribute.
2. `DialogLogicLoader`: Loads the appropriate dialog logic based on the dialog name.
3. `DialogLogic`: Contains specific initialization logic for each dialog type.

Example of dialog initialization through data attributes:

```html
<button data-call-dialog-on-click="true"
        data-dialog-name="updateBill"
        data-dialog-call-request-url="/dialog/body/update-bill"
        data-dialog-call-request-method="POST"
        data-dialog-call-request-post-parameters='{"entityId": "123"}'>
    Edit Bill
</button>
```

Sources: [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts:14-154](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts:33-289](), [templates/modules/my-payments/bills.html.twig:70-86]()

## Action System

The Action System provides standardized ways to handle common user interactions like creating, updating, and removing records.

### Action Types

```mermaid
classDiagram
    AbstractAction <|-- CreateAction
    AbstractAction <|-- UpdateAction
    AbstractAction <|-- RemoveAction
    AbstractAction <|-- EditViaTinyMceAction
    AbstractAction <|-- FontawesomeAction
    
    class AbstractAction {
        #elements: Object
        #classes: Object
        #data: Object
        #methods: Object
        #toggleActionIconsVisibility()
        #toggleDisabledClassForTableRow()
        #toggleContentEditable()
        +static preventAccordionEventPropagation()
    }
    
    class CreateAction {
        +init()
        -attachRecordAddViaAjaxOnSubmit()
    }
    
    class UpdateAction {
        +init()
        -attachContentEditEventOnEditIcon()
        -attachContentSaveEventOnSaveIcon()
        -attachRecordUpdateViaAjaxOnSubmitForSingleForm()
        -ajaxUpdateDatabaseRecord()
        -makeAjaxRecordUpdateCall()
    }
    
    class RemoveAction {
        +init()
        +removeDataTableTableRow()
        -removeTableRow()
        -attachRemovingEventOnElementsViaDataProcessorEntry()
        -attachEntityRemovalEventViaHtmlDataAttrForSelector()
        -removeEntityById()
    }
    
    class EditViaTinyMceAction {
        +init()
        -attachEventOnButtonToTransformTargetSelectorToTinyMceInstance()
        -attachEventOnButtonForEditingViaTinyMce()
    }
    
    class FontawesomeAction {
        +init()
    }
```

Sources: [src/assets/scripts/core/ui/Actions/AbstractAction.ts:17-268](), [src/assets/scripts/core/ui/Actions/CreateAction.ts:11-150](), [src/assets/scripts/core/ui/Actions/UpdateAction.ts:12-205](), [src/assets/scripts/core/ui/Actions/RemoveAction.ts:14-216](), [src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts:5-80]()

The Action System works in conjunction with the DataProcessor system to handle data extraction and submission.

### Action Flow Example

For a `CreateAction`:

1. User submits a form with the `.add-record-form` class
2. The `CreateAction` intercepts the form submission event
3. It uses `DataProcessorLoader` to get the appropriate data processor
4. The data processor extracts form data
5. The data is submitted via Ajax
6. Based on the response, success/error messages are displayed
7. The page content is updated as needed

Sources: [src/assets/scripts/core/ui/Actions/CreateAction.ts:25-149](), [src/assets/scripts/core/ui/Actions/UpdateAction.ts:123-204](), [src/assets/scripts/core/ui/Actions/RemoveAction.ts:50-120]()

## DataProcessor System

The DataProcessor System is responsible for determining what data to gather from the frontend UI (forms, tables, etc.) and how to process it for Ajax requests.

### Entity vs SpecialAction

The system has two main types of data processors:

1. **Entity**: For forms/tables that operate with whole entities
2. **SpecialAction**: For special forms or single field modifications

```mermaid
flowchart TD
    subgraph "DataProcessor System"
        A["AbstractDataProcessor"] --> B["Entity"]
        A --> C["SpecialAction"]
        
        B --> B1["MySchedules"]
        B --> B2["MyPaymentsProduct"]
        B --> B3["MyPaymentsMonthly"]
        B --> B4["MyJobHolidays"]
        
        C --> C1["UserAvatar"]
        C --> C2["UserPassword"]
        C --> C3["CreateFolder"]
        C --> C4["UpdateTags"]
    end
    
    subgraph "Action System"
        D["Actions"] --> D1["CreateAction"]
        D --> D2["UpdateAction"]
        D --> D3["RemoveAction"]
    end
    
    subgraph "DataProcessorLoader"
        E["DataProcessorLoader"] --> E1["getCreateDataProcessorDto()"]
        E --> E2["getUpdateDataProcessorDto()"]
        E --> E3["getRemoveDataProcessorDto()"]
    end
    
    D1 --> E1
    D2 --> E2
    D3 --> E3
    
    E1 --> B
    E1 --> C
    E2 --> B
    E2 --> C
    E3 --> B
    E3 --> C
```

Sources: [src/assets/scripts/core/ui/DataProcessor/Entity.ts:35-598](), [src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts:24-602](), [src/assets/scripts/core/ui/Actions/CreateAction.ts:54-58](), [src/assets/scripts/core/ui/Actions/UpdateAction.ts:70-74](), [src/assets/scripts/core/ui/Actions/RemoveAction.ts:59-63]()

### DataProcessor Implementation Example

Each data processor implements the `DataProcessorInterface` with three key methods:

- `makeCreateData()`: Extracts data for creating new records
- `makeUpdateData()`: Extracts data for updating existing records
- `makeRemoveData()`: Extracts data for removing records

Example from the Entity class for MySchedules:

```typescript
public static MySchedules: DataProcessorInterface = {
    makeCreateData($baseElement?: JQuery<HTMLElement>): DataProcessorDto | null {
        let schedulesType = JSON.parse(Navigation.getCurrentGetAttrs()).schedulesType;
        let url = '/my-schedules/' + schedulesType;
        // ...
        return dataProcessorsDto;
    },
    
    makeUpdateData($baseElement?: JQuery<HTMLElement>): DataProcessorDto | null {
        let id = $($baseElement).find('.id').html();
        let name = $($baseElement).find('.name').html();
        // Extract other fields...
        let url = '/my-schedule/update/';
        let ajaxData = { /* field values */ };
        // ...
        return dataProcessorsDto;
    },
    
    makeRemoveData($baseElement?: JQuery<HTMLElement>): DataProcessorDto | null {
        let id = $($baseElement).find('.id').html();
        let url = '/my-schedule/remove/';
        // ...
        return dataProcessorsDto;
    },
    
    // Required for messages
    processorName: "Schedule"
};
```

Sources: [src/assets/scripts/core/ui/DataProcessor/Entity.ts:37-109]()

## DataTable Component

The DataTable component provides a standardized way to display and interact with tabular data.

### Features

1. **Basic Table Display**: Sorting, pagination, and searching
2. **Row Selection**: Checkbox-based row selection
3. **Mass Actions**: Operations on multiple selected rows (remove, transfer)
4. **Filtering**: Table filtering capabilities

### Integration with Other Components

```mermaid
flowchart TD
    subgraph "DataTable Component"
        A["DataTable"] --> A1["init()"]
        A --> A2["reinit()"]
        A --> A3["destroyDatatableInstanceForTableId()"]
        A --> A4["initSelectOptions()"]
    end
    
    subgraph "HTML Template"
        B["Table with data-table=true"] --> B1["Checkboxes (optional)"]
        B --> B2["Action Buttons"]
        B3["Mass Action Buttons"] 
    end
    
    subgraph "Actions"
        C["RemoveAction"] --> C1["removeDataTableTableRow()"]
    end
    
    A1 --> B
    B3 --> A4
    A4 --> B1
    A4 --> D["Files Transfer Dialog"]
    A4 --> E["Files Removal Confirmation"]
    C1 --> A2
```

Sources: [src/assets/scripts/libs/datatable/DataTable.ts:28-617](), [templates/modules/my-files/components/files-list.html.twig:12-78](), [templates/modules/common/components/datatable-mass-actions.html.twig:1-18]()

### Example Usage in Files List

The DataTable component is used to display files with options for mass selection and actions:

```html
<table id="MyFilesListTable" class="table table-striped table-bordered" 
       data-table="true" data-table-checkboxes="true" width="100%">
    <!-- Table headers and content -->
</table>

<!-- Mass actions for the table -->
<div class="datatable-mass-actions">
    <button class="datatable-remove-files" data-target-table-selector="#MyFilesListTable">
        Remove Files
    </button>
    <button class="datatable-transfer-files" data-target-table-selector="#MyFilesListTable">
        Transfer Files
    </button>
</div>
```

Sources: [templates/modules/my-files/components/files-list.html.twig:12-78](), [templates/modules/common/components/datatable-mass-actions.html.twig:1-18](), [src/assets/scripts/libs/datatable/DataTable.ts:163-302]()

## AJAX System

The AJAX System facilitates communication between the frontend and backend components.

### Core Components

1. **Ajax**: Core class with common AJAX calls
2. **AjaxEvents**: Handles events that trigger AJAX calls
3. **AjaxResponseDto**: Standardized response format

### AJAX Flow for Module Loading

```mermaid
sequenceDiagram
    participant User
    participant Element as "Element with .ajax-content-load"
    participant AjaxEvents as "AjaxEvents"
    participant Backend as "Backend Controller"
    participant UI as "UI Component"
    
    User->>Element: Clicks link
    Element->>AjaxEvents: Triggers loadModuleContentByUrl()
    AjaxEvents->>AjaxEvents: Shows loader
    AjaxEvents->>Backend: Makes AJAX request
    Backend->>Backend: Processes request
    Backend-->>AjaxEvents: Returns AjaxResponse
    AjaxEvents->>UI: Calls Ui.insertIntoMainContent()
    AjaxEvents->>AjaxEvents: reinitializeLogic()
    AjaxEvents->>AjaxEvents: Hides loader
    AjaxEvents->>UI: Updates history, title, etc.
```

Sources: [src/assets/scripts/core/ajax/AjaxEvents.ts:48-85](), [src/assets/scripts/core/ajax/AjaxEvents.ts:94-159](), [src/assets/scripts/core/ui/Ui.ts:11-15]()

### Integration with Other Components

The AJAX System is integrated with various components:

1. **Dialog System**: Loading dialog content via AJAX
2. **Action System**: Submitting form data via AJAX
3. **DataTable**: Performing mass actions via AJAX
4. **UI Components**: Loading module content via AJAX

Common response handling pattern:

```typescript
$.ajax({
    url: url,
    method: method,
    data: data
}).always((data) => {
    let ajaxResponseDto = AjaxResponseDto.fromArray(data);
    
    if (ajaxResponseDto.isSuccessCode()) {
        // Handle success case
        if (ajaxResponseDto.isTemplateSet()) {
            Ui.insertIntoMainContent(ajaxResponseDto.template);
        }
        bootstrapNotify.showGreenNotification(ajaxResponseDto.message);
    } else {
        // Handle error case
        bootstrapNotify.showRedNotification(ajaxResponseDto.message);
    }
    
    // Handle page reload if needed
    if (ajaxResponseDto.reloadPage) {
        location.reload();
    }
});
```

Sources: [src/assets/scripts/core/ajax/Ajax.ts:113-153](), [src/assets/scripts/core/ui/Actions/CreateAction.ts:61-146](), [src/assets/scripts/core/ui/Actions/UpdateAction.ts:166-204]()

## Forms System

The Forms system provides a standardized way to create, display, and process forms throughout the application.

### Backend Form Creation

The `Forms` class in the backend provides methods to create various form types:

```php
// Creating a form in a controller
$billsForm = $this->app->forms->paymentsBillsForm();
```

The form is then passed to a template for rendering:

```php
$data = [
    'bills_form' => $billsForm->createView(),
    // Other template data
];
return $this->render('modules/my-payments/bills.html.twig', $data);
```

Sources: [src/Controller/Core/Forms.php:52-235](), [src/Action/Modules/Payments/MyPaymentsBillsAction.php:210-232](), [src/Form/Modules/Payments/MyPaymentsBills.php:14-86]()

### Form Integration with UI Components

Forms are integrated with other UI components:

1. **Dialog System**: Forms are often displayed in dialogs
2. **Action System**: Forms are processed by CreateAction and UpdateAction
3. **DataProcessor**: Extracts data from forms for processing

Example form in bills.html.twig:

```html
<div class="add-record-form">
    {{ form_start(bills_form) }}
    <!-- Form fields -->
    {{ form_end(bills_form) }}
</div>
```

When this form is submitted, the CreateAction handles the submission, uses a DataProcessor to extract the data, and submits it via AJAX.

Sources: [templates/modules/my-payments/bills.html.twig:119-129](), [src/assets/scripts/core/ui/Actions/CreateAction.ts:25-149]()

## Conclusion

The UI Components in the Personal Management System create a cohesive user experience through a set of interconnected systems:

1. **Dialog System**: Standardized way to present modal dialogs
2. **Action System**: Handles common user interactions (create, update, remove)
3. **DataProcessor System**: Extracts data from UI components for processing
4. **DataTable Component**: Displays and interacts with tabular data
5. **AJAX System**: Facilitates communication between frontend and backend
6. **Forms System**: Creates, displays, and processes forms

These components work together to create a consistent, interactive user interface that allows users to manage their personal data effectively.

---

# Page: Dialog System

# Dialog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Action/Core/DialogsAction.php](src/Action/Core/DialogsAction.php)
- [src/Action/Modules/Payments/MyPaymentsBillsAction.php](src/Action/Modules/Payments/MyPaymentsBillsAction.php)
- [src/Controller/Core/Forms.php](src/Controller/Core/Forms.php)
- [src/Form/Modules/Payments/MyPaymentsBills.php](src/Form/Modules/Payments/MyPaymentsBills.php)
- [src/assets/scripts/core/ui/Actions/AbstractAction.ts](src/assets/scripts/core/ui/Actions/AbstractAction.ts)
- [src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts](src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts)
- [src/assets/scripts/core/ui/DataProcessor/Entity.ts](src/assets/scripts/core/ui/DataProcessor/Entity.ts)
- [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts](src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts)
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts](src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts)
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts](src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts)
- [src/assets/translations/en/dialogs.en.yaml](src/assets/translations/en/dialogs.en.yaml)
- [templates/modules/common/components/datatable-mass-actions.html.twig](templates/modules/common/components/datatable-mass-actions.html.twig)
- [templates/modules/my-files/components/files-list.html.twig](templates/modules/my-files/components/files-list.html.twig)
- [templates/modules/my-payments/bills.html.twig](templates/modules/my-payments/bills.html.twig)
- [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig](templates/page-elements/components/dialogs/bodies/files-transfer.html.twig)

</details>



The Dialog System in the Personal Management System (PMS) provides a framework for creating and displaying modal dialogs for user interactions. This document explains how dialogs are structured, created, and used throughout the application.

## Purpose and Scope

This document covers the client-server architecture of the Dialog System, including the backend components for generating dialog content, frontend components for displaying dialogs, and the dialog lifecycle. For information about UI components in general, see [UI Components](#6).

## Architecture Overview

The Dialog System follows a client-server architecture where the backend generates dialog templates and the frontend displays dialogs and manages user interactions.

```mermaid
graph TD
    subgraph "Frontend Components"
        A["CallableViaDataAttrsDialogs"] --> B["DialogLogicLoader"]
        B --> C["DialogLogic"]
        A --> D["BootboxWrapper"]
        D --> E["Dialog Rendering"]
    end
    
    subgraph "Backend Components"
        F["DialogsAction"] --> G["Dialog Template Rendering"]
        G --> H["AjaxResponse"]
    end
    
    I["HTML Elements with data-attributes"] --> A
    H --> A
```

Sources: [src/Action/Core/DialogsAction.php:29-512](), [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts:1-154](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts:1-289](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts:1-43]()

## Dialog Flow Process

The following diagram illustrates how a dialog is initialized, displayed, and processed:

```mermaid
sequenceDiagram
    participant U as "User"
    participant E as "HTML Element"
    participant F as "Frontend (CallableViaDataAttrsDialogs)"
    participant B as "Backend (DialogsAction)"
    participant L as "DialogLogic"
    
    U->>E: Clicks element with data-call-dialog-on-click="true"
    E->>F: Trigger click event handler
    F->>B: AJAX request to dialog endpoint
    Note over F,B: Includes parameters from data attributes
    B->>B: Process request, build form if needed
    B->>B: Render dialog template
    B->>F: Return AjaxResponse with template
    F->>L: Get dialog logic via DialogLogicLoader
    L->>F: Return DialogDataDto with callbacks
    F->>U: Display modal dialog with content
    F->>F: Execute callback functions
    Note over F: Initialize UI components in dialog
```

Sources: [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts:14-70](), [src/Action/Core/DialogsAction.php:102-196]()

## Backend Components

### DialogsAction

`DialogsAction` is the central backend controller responsible for generating dialog content. It provides a collection of methods that:

1. Receive AJAX requests with parameters
2. Validate inputs
3. Retrieve necessary data from repositories
4. Create forms when needed
5. Render Twig templates
6. Return structured responses

The class defines constants for all dialog template paths and common request parameters:

```
Method naming pattern: build{DialogType}DialogBody
Example endpoints: /dialog/body/data-transfer, /dialog/body/tags-update
```

Each method follows a similar pattern of processing request parameters, preparing data, rendering a template, and returning a response.

Sources: [src/Action/Core/DialogsAction.php:29-895]()

### Dialog Templates

The system includes numerous Twig templates for different dialog types:

| Dialog Type | Template Constant | Purpose |
|-------------|------------------|---------|
| File Transfer | `TWIG_TEMPLATE_DIALOG_BODY_FILES_TRANSFER` | Move files between modules |
| Tags Update | `TWIG_TEMPLATE_DIALOG_BODY_UPDATE_TAGS` | Update file tags |
| Create Folder | `TWIG_TEMPLATE_DIALOG_BODY_NEW_FOLDER` | Create new directory |
| Contact Card | `TWIG_TEMPLATE_DIALOG_BODY_EDIT_CREATE_CONTACT_CARD` | Create/edit contacts |
| Issue Management | `TWIG_TEMPLATE_DIALOG_BODY_PREVIEW_ISSUE_DETAILS` | View/edit issues |
| Note Management | `TWIG_TEMPLATE_DIALOG_BODY_CREATE_NOTE` | Create/edit notes |
| System Security | `TWIG_TEMPLATE_DIALOG_SYSTEM_LOCK_RESOURCES` | System locking functionality |
| Bills Management | `TWIG_TEMPLATE_DIALOG_BODY_UPDATE_BILL` | Update bills |

Sources: [src/Action/Core/DialogsAction.php:36-56](), [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig:1-43]()

## Frontend Components

### CallableViaDataAttrsDialogs

This class handles dialog creation triggered by HTML elements with specific data attributes:

```typescript
// Key method: Attaches click event handlers to elements with data-call-dialog-on-click="true"
private attachCallDialogOnClickEvent() {
    let elements = $("[" + this.data.callDialogOnClick + "=true]");
    elements.on('click', function(event) {
        // Extract dialog parameters from data attributes
        // Make AJAX request to backend
        // Show dialog with returned template
    });
}
```

Sources: [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts:14-70]()

### DialogLogicLoader and DialogLogic

`DialogLogicLoader` loads dialog-specific logic from the `DialogLogic` class based on the dialog name. `DialogLogic` contains methods that define initialization behavior for each dialog type:

```typescript
// DialogLogic example method
public static updateBill() {
    let callback = (dialogWrapper?: JQuery<HTMLElement>) => {
        let updateAction = new UpdateAction();
        updateAction.init();
    };
    
    let dialogDataDto = new DialogDataDto();
    dialogDataDto.callback = callback;
    
    return dialogDataDto;
}
```

Sources: [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts:152-163](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts:14-42]()

## Component Hierarchy

```mermaid
classDiagram
    class "AbstractDialogs" {
        +data: Object
        +dialogLogicLoader: DialogLogicLoader
        +init(): void
    }
    
    class "CallableViaDataAttrsDialogs" {
        +init(): void
        -attachCallDialogOnClickEvent(): void
        +buildDialogBody(url, method, data, callback): void
        -callDialog(template, callback): void
    }
    
    class "DialogLogicLoader" {
        +getDialogDataDto(dialogName): DialogDataDto
    }
    
    class "DialogLogic" {
        +myIssueCardAddRecords(): DialogDataDto
        +updateIssue(): DialogDataDto
        +tagsUpdate(): DialogDataDto
        +massActionDataTransferForModule(): DialogDataDto
        +updateBill(): DialogDataDto
    }
    
    class "DialogDataDto" {
        +callback: Function
        +callbackAfter: Function
        +ajaxData: Object
    }
    
    class "AbstractAction" {
        +static preventAccordionEventPropagation(event): void
        #toggleActionIconsVisibility($element): void
        #toggleContentEditable(baseElement): void
    }
    
    AbstractDialogs <|-- CallableViaDataAttrsDialogs
    CallableViaDataAttrsDialogs --> DialogLogicLoader
    DialogLogicLoader --> DialogLogic
    DialogLogic ..> DialogDataDto
    CallableViaDataAttrsDialogs ..> AbstractAction
```

Sources: [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts:10-153](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts:8-43](), [src/assets/scripts/core/ui/Actions/AbstractAction.ts:17-267]()

## Dialog Types

The system includes various dialog types for different functions:

### File Management Dialogs

- **File Transfer**: Move files between directories
- **Tags Update**: Update file metadata
- **Upload Management**: Configure and handle file uploads

### Entity Management Dialogs

- **Contact Management**: Create and edit contact information
- **Issue Management**: Create, edit, and view issue details
- **Bill Management**: Update and manage payment bills
- **Note Management**: Create and preview notes

### System Dialogs

- **System Lock**: Password protection for resources
- **Confirmation Dialogs**: Verify user intentions for actions

Sources: [src/Action/Core/DialogsAction.php:36-56]()

## Creating Custom Dialogs

To create a new dialog type, you need to:

1. **Backend**: Add a method in `DialogsAction` to render the dialog template
2. **Template**: Create a Twig template for the dialog content
3. **Frontend**: Add a method in `DialogLogic` to define initialization behavior
4. **HTML**: Add an element with appropriate data attributes to trigger the dialog

### Required Data Attributes

```html
<button 
    data-call-dialog-on-click="true"
    data-dialog-call-request-url="/dialog/body/update-bill"
    data-dialog-call-request-method="POST"
    data-dialog-call-request-post-parameters='{"entityId": "123"}'
    data-dialog-name="updateBill">
    Edit Bill
</button>
```

Sources: [templates/modules/my-payments/bills.html.twig:70-85]()

## Example: Bill Update Dialog

The bill update dialog demonstrates the complete flow:

1. **HTML Trigger**:
```html
<span class="action pointer float-right bill-edit"
      data-is-accordion-action
      data-entity-id="{{ bill.id }}"
      data-dialog-call-request-url="{{ path('dialog_body_update_bill') }}"
      data-dialog-call-request-method="POST"
      data-dialog-call-request-post-parameters='{"entityId": "{{ bill.id }}"}'
      data-call-dialog-on-click="true"
      data-dialog-name="updateBill">
    <i class="far fa-edit"></i>
</span>
```

2. **Backend Controller**:
```php
/**
 * @Route("/dialog/body/update-bill", name="dialog_body_update_bill", methods="POST")
 */
public function buildUpdateBillDataDialogBody(Request $request): JsonResponse
{
    // Validate request
    $entityId = $request->request->getInt(self::KEY_ENTITY_ID);
    $bill = $this->controllers->getMyPaymentsBillsController()->findOneById($entityId);
    
    // Prepare template data
    $templateData = [
        'bill_form' => $this->app->forms->paymentsBillsForm([], $bill)->createView(),
        'id' => $entityId,
    ];
    
    // Render template
    $template = $this->render(self::TWIG_TEMPLATE_DIALOG_BODY_UPDATE_BILL, $templateData)->getContent();
    
    // Return response
    $ajaxResponse->setTemplate($template);
    // ...
}
```

3. **Dialog Logic**:
```typescript
public static updateBill() {
    let callback = (dialogWrapper?: JQuery<HTMLElement>) => {
        let updateAction = new UpdateAction();
        updateAction.init();
    };
    
    let dialogDataDto = new DialogDataDto();
    dialogDataDto.callback = callback;
    
    return dialogDataDto;
}
```

Sources: [templates/modules/my-payments/bills.html.twig:70-85](), [src/Action/Core/DialogsAction.php:807-863](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts:152-163]()

## Mass Action Dialogs

Mass action dialogs are special dialogs that operate on multiple selected items in datatables:

```html
<div class="row w-100">
    <section class="datatable-mass-actions">
        <button class="btn btn-sm btn-primary datatable-transfer-files disabled" 
                data-target-table-selector="{{ data_target_table_selector }}">
            {{ 'files.massActions.transferFiles' | trans }}
        </button>
    </section>
</div>
```

These buttons trigger specialized dialog logic that collects checked items from the datatable and processes them as a batch.

Sources: [templates/modules/common/components/datatable-mass-actions.html.twig:1-17](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts:187-198]()

## Conclusion

The Dialog System provides a structured approach to user interactions across the PMS application. It separates concerns between backend template generation and frontend dialog management, creating a maintainable and consistent dialog experience.

The system's design makes it straightforward to add new dialog types by following established patterns for backend controllers, template creation, and frontend initialization logic.

---

# Page: DataTables

# DataTables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/assets/scripts/core/ajax/Ajax.ts](src/assets/scripts/core/ajax/Ajax.ts)
- [src/assets/scripts/core/ajax/AjaxEvents.ts](src/assets/scripts/core/ajax/AjaxEvents.ts)
- [src/assets/scripts/core/ui/Actions/CreateAction.ts](src/assets/scripts/core/ui/Actions/CreateAction.ts)
- [src/assets/scripts/core/ui/Actions/RemoveAction.ts](src/assets/scripts/core/ui/Actions/RemoveAction.ts)
- [src/assets/scripts/core/ui/Actions/UpdateAction.ts](src/assets/scripts/core/ui/Actions/UpdateAction.ts)
- [src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts](src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts)
- [src/assets/scripts/core/ui/Ui.ts](src/assets/scripts/core/ui/Ui.ts)
- [src/assets/scripts/core/ui/list.js](src/assets/scripts/core/ui/list.js)
- [src/assets/scripts/libs/datatable/DataTable.ts](src/assets/scripts/libs/datatable/DataTable.ts)
- [templates/modules/common/components/datatable-mass-actions.html.twig](templates/modules/common/components/datatable-mass-actions.html.twig)
- [templates/modules/my-files/components/files-list.html.twig](templates/modules/my-files/components/files-list.html.twig)
- [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig](templates/page-elements/components/dialogs/bodies/files-transfer.html.twig)

</details>



## Purpose and Scope

This document explains the DataTables component in the Personal Management System (PMS), which provides a standardized way to display and interact with tabular data throughout the application. DataTables enhance standard HTML tables with advanced interaction controls like searching, sorting, pagination, row selection, and mass actions. 

For information about Dialog components which often contain DataTables, see [Dialog System](#6.1).

## Overview

DataTables in PMS are built on top of the jQuery DataTables library but extend its functionality with custom features specifically designed for the system. These extensions include checkbox selection, mass actions, AJAX integration, and a standardized way to handle CRUD operations.

```mermaid
graph TD
    subgraph "DataTable Component Structure"
        A["DataTable.ts<br/>(Core Implementation)"] --> B["HTML Table with<br/>data-table=true"]
        A --> C["Initialization Logic"]
        A --> D["Selection Features"]
        A --> E["Mass Actions"]
        A --> F["AJAX Integration"]
        
        C --> C1["init()"]
        C --> C2["reinit()"]
        C --> C3["destroyDatatableInstanceForTableId()"]
        
        D --> D1["Checkbox Selection"]
        D --> D2["Row Selection Events"]
        
        E --> E1["File Removal"]
        E --> E2["File Transfer"]
        
        F --> F1["DataTable Filtering"]
        F --> F2["Row Manipulation"]
    end
```

Sources: [src/assets/scripts/libs/datatable/DataTable.ts:1-393](), [src/assets/scripts/core/ui/list.js:1-52]()

## DataTable Configuration

DataTables are configured primarily through HTML data attributes in the table element, with additional JavaScript configuration. The key data attributes include:

- `data-table="true"`: Marks a table for DataTable initialization
- `data-table-checkboxes="true"`: Enables checkbox selection for rows
- `data-target-table-selector`: Used by mass action buttons to target a specific table

```mermaid
flowchart LR
    subgraph "DataTable Configuration Flow"
        A["HTML Table<br/>with data-table=true"] --> B["DataTable.init()"]
        B --> C["jQuery DataTable<br/>Initialization"]
        C --> D["Configure Features<br/>Based on Attributes"]
        D --> E["Attach Event<br/>Handlers"]
        E --> F["Initialize<br/>Selection Options"]
        F --> G["Attach Mass<br/>Action Handlers"]
    end
```

Here's an example of a table configuration from the codebase:

```html
<table id="MyFilesListTable" class="table table-striped table-bordered" 
       cellspacing="0" data-table="true" data-table-checkboxes="true" width="100%">
    <!-- Table content -->
</table>
```

Sources: [templates/modules/my-files/components/files-list.html.twig:12-78](), [src/assets/scripts/libs/datatable/DataTable.ts:89-130]()

## DataTable Initialization

DataTables are initialized automatically when the page loads or after AJAX content is loaded into the page. The initialization process is handled by the `DataTable.init()` method, which scans the DOM for tables with the `data-table="true"` attribute.

```mermaid
sequenceDiagram
    participant UI as "UI Initialization"
    participant DT as "DataTable.ts"
    participant jQuery as "jQuery DataTable"
    participant DOM as "DOM Elements"
    
    UI->>DT: "init()"
    DT->>DOM: "Find tables with data-table=true"
    DOM-->>DT: "Return matching tables"
    
    loop For each table
        DT->>DT: "Check for data-table-checkboxes"
        DT->>jQuery: "Initialize with configuration"
        jQuery-->>DOM: "Apply DataTable to element"
        
        alt If checkboxes enabled
            DT->>DT: "initSelectOptions(table)"
            DT->>DOM: "Attach checkbox events"
            DT->>DOM: "Attach mass action buttons"
        end
        
        DT->>DT: "attachFilterDependencyForTable()"
    end
```

When tables are modified dynamically (e.g., rows added or removed), the DataTable instance can be reinitialized with the `reinit()` method:

```javascript
DataTable.destroyDatatableInstanceForTableId(tableId);
// Modify table...
this.datatable.reinit(tableId);
```

Sources: [src/assets/scripts/libs/datatable/DataTable.ts:89-147](), [src/assets/scripts/core/ui/Actions/RemoveAction.ts:32-36]()

## DataTable Integration with AJAX

DataTables in PMS are designed to work with AJAX-loaded content. When a module is loaded via AJAX, the DataTables in that module are automatically initialized by the `Initializer.reinitializeLogic()` method.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Ajax as "AjaxEvents"
    participant UI as "UI"
    participant Init as "Initializer"
    participant DT as "DataTable"
    
    User->>Ajax: "Click menu item"
    Ajax->>Ajax: "loadModuleContentByUrl()"
    Ajax->>UI: "insertIntoMainContent()"
    Ajax->>Init: "reinitializeLogic()"
    Init->>DT: "init()"
    DT->>UI: "Initialize all DataTables"
```

The `AjaxEvents` class handles loading module content and ensures DataTables are properly initialized after content is loaded.

Sources: [src/assets/scripts/core/ajax/AjaxEvents.ts:94-146](), [src/assets/scripts/core/ui/Ui.ts:1-16]()

## Row Selection and Checkbox Features

DataTables can be configured to support row selection via checkboxes by adding the `data-table-checkboxes="true"` attribute. This enables:

1. A checkbox column at the beginning of each row
2. Row selection via clicking anywhere in the row
3. Multi-row selection with mass action buttons that activate when rows are selected

```mermaid
flowchart TD
    A["DataTable with<br/>data-table-checkboxes=true"] --> B["Add checkbox column<br/>to table"]
    B --> C["Initialize selection<br/>options"]
    C --> D["Attach checkbox click<br/>events"]
    C --> E["Attach row selection<br/>events"]
    C --> F["Enable/disable mass<br/>action buttons"]
    
    F -->|"Rows selected"| G["Mass action<br/>buttons enabled"]
    F -->|"No rows selected"| H["Mass action<br/>buttons disabled"]
```

The selection state is tracked by the DataTable instance and can be accessed via:

```javascript
let dataTable = $(table).DataTable();
let selectedRows = dataTable.rows({ selected: true });
```

Sources: [src/assets/scripts/libs/datatable/DataTable.ts:33-46](), [src/assets/scripts/libs/datatable/DataTable.ts:163-347]()

## Mass Actions

DataTables support mass actions on selected rows, which are defined in the `datatable-mass-actions.html.twig` template. Common mass actions include:

- File removal: Delete multiple selected files
- File transfer: Move or copy multiple selected files to another location

```mermaid
sequenceDiagram
    participant User as "User"
    participant DT as "DataTable"
    participant MA as "Mass Action Buttons"
    participant Ajax as "Ajax"
    participant Server as "Server"
    
    User->>DT: "Select multiple rows"
    DT->>MA: "Enable mass action buttons"
    User->>MA: "Click 'Remove Files'"
    MA->>DT: "Get selected row data"
    DT-->>MA: "Return file paths"
    MA->>User: "Confirm action dialog"
    User->>MA: "Confirm"
    MA->>Ajax: "Send removal request"
    Ajax->>Server: "POST request"
    Server-->>Ajax: "Response"
    Ajax->>DT: "Remove rows from table"
    Ajax->>User: "Show notification"
```

Mass action buttons are linked to tables via the `data-target-table-selector` attribute.

Sources: [templates/modules/common/components/datatable-mass-actions.html.twig:1-18](), [src/assets/scripts/libs/datatable/DataTable.ts:191-302]()

## DataTable CRUD Integration

DataTables are integrated with the CRUD operations system of PMS through Action classes:

### Create Action

When a new record is created, the table can be reloaded to show the new record.

```mermaid
flowchart LR
    A["CreateAction"] --> B["Submit Form"]
    B --> C["Process via DataProcessor"]
    C --> D["AJAX Request"]
    D --> E["Server Response"]
    E --> F["Reload Module Content"]
    F --> G["Reinitialize DataTable"]
```

Sources: [src/assets/scripts/core/ui/Actions/CreateAction.ts:1-151]()

### Update Action

For inline editing, rows can be edited and saved directly from the DataTable.

```mermaid
flowchart LR
    A["UpdateAction"] --> B["Click Edit Icon"]
    B --> C["Toggle Content Editable"]
    C --> D["Edit Data"]
    D --> E["Click Save Icon"]
    E --> F["Process via DataProcessor"]
    F --> G["AJAX Request"]
    G --> H["Server Response"]
    H --> I["Update Row Display"]
```

Sources: [src/assets/scripts/core/ui/Actions/UpdateAction.ts:1-205]()

### Remove Action

Rows can be removed from the DataTable when records are deleted.

```mermaid
flowchart LR
    A["RemoveAction"] --> B["Click Remove Icon"]
    B --> C["Confirm Dialog"]
    C --> D["Process via DataProcessor"]
    D --> E["AJAX Request"]
    E --> F["Server Response"]
    F --> G["Remove Row from DataTable"]
    G --> H["Reinitialize DataTable"]
```

Sources: [src/assets/scripts/core/ui/Actions/RemoveAction.ts:1-216]()

## Filtering DataTables

DataTables support custom filtering through select elements with the following attributes:

- `data-is-filter-for-table="true"`: Marks the table as a filter source
- `data-filter-target-table-selector`: Specifies which table to filter
- `data-target-column`: Specifies which column to filter

```mermaid
flowchart LR
    A["Filter Select"] -->|"change event"| B["Get selected value"]
    B --> C["Get target table"]
    C --> D["Get target column"]
    D --> E["Apply search to column"]
    E --> F["Redraw table"]
```

Sources: [src/assets/scripts/libs/datatable/DataTable.ts:351-392]()

## Example Implementation

Here's an example of a DataTable implementation from the file listing feature:

```html
<table id="MyFilesListTable" class="table table-striped table-bordered" 
       cellspacing="0" data-table="true" data-table-checkboxes="true" width="100%">
    <thead>
        <tr>
            <td class="table-head-checkbox-cell"></td>
            <td class="table-head-icon-cell"></td>
            <td class="d-none"></td>
            <td class="d-none"></td>
            <td>{{ 'files.table.name' | trans }}</td>
            <td>{{ 'files.table.extension' | trans }}</td>
            <td>{{ 'files.table.size' | trans }}</td>
            <td class="table-head-tags-cell">{{ 'files.table.tags' | trans }}</td>
            <td>{{ 'datatables.table.actions' | trans }}</td>
        </tr>
    </thead>
    <tbody>
        {% for file in files %}
            <tr class="trash-parent editable-parent save-parent"
                data-type="MyFiles"
                data-toggle-popover="true"
                data-content="<div><b>{{ 'files.popover.modified' | trans }}</b>: {{ file[KEY_FILE_MODIFIED_DATE] }}</div>"
                data-placement="top">
                <!-- Row content -->
            </tr>
        {% endfor %}
    </tbody>
</table>

{% include 'modules/common/components/datatable-mass-actions.html.twig' with {
    "remove_files": true,
    "copy_files": true,
    "data_target_table_selector": "#MyFilesListTable"
}%}
```

This example shows:
- A table configured as a DataTable with checkbox selection
- Columns for file information
- Integration with popovers for additional information
- Mass action buttons for removing and copying files

Sources: [templates/modules/my-files/components/files-list.html.twig:1-85]()

## Summary

DataTables are a core UI component in the Personal Management System that provide a standardized way to display and interact with tabular data. They offer features like sorting, searching, pagination, row selection, and mass actions, making them a powerful tool for data management in the application.

The DataTable component integrates with the AJAX system, DataProcessor, and Action classes to provide a seamless user experience for CRUD operations on tabular data. By using the consistent patterns described in this document, developers can implement DataTables throughout the system with minimal effort.

---

# Page: Security and Configuration

# Security and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [config/services.yaml](config/services.yaml)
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



This page provides a comprehensive overview of the security features and configuration options in the Personal Management System (PMS). It covers authentication, session management, request validation, resource protection, and configuration settings. For specific information about the System Lock feature, see [System Lock](#7.1), and for detailed authentication processes, see [Authentication](#7.2).

## Security Architecture Overview

The PMS employs a multi-layered security approach to protect sensitive user data. Each request goes through several security checks before accessing protected resources.

```mermaid
graph TD
    A["HTTP Request"] --> B["Request Validation"]
    B --> C["IP Restriction Check"]
    C --> D["Authentication Check"]
    D --> E["Session Expiration Check"]
    E --> F["Resource Lock Check"]
    F --> G["Protected Resource Access"]
    
    subgraph "Request Validation"
        B1["Log Request Details"]
        B2["Validate HTTP Method"]
        B3["Check CSRF Token"]
    end
    
    subgraph "Session Management"
        E1["Check User Login Session"]
        E2["Check System Lock Session"]
        E3["Extend/Expire Sessions"]
    end
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:32-374]()
- [src/Security/LoginFormAuthenticator.php:28-151]()
- [src/Services/Session/ExpirableSessionsService.php:25-214]()

## Authentication System

Authentication is handled by Symfony's Guard authentication system through the `LoginFormAuthenticator` class. This system provides secure user authentication with CSRF protection and password encoding.

### Login Process

```mermaid
sequenceDiagram
    participant User
    participant LoginForm
    participant "LoginFormAuthenticator" as Auth
    participant "UserRepository" as Repo
    participant "PasswordEncoder" as Encoder
    participant "ExpirableSessionsService" as Session
    
    User->>LoginForm: Submit credentials (username/password)
    LoginForm->>Auth: getCredentials()
    Auth->>Auth: Validate CSRF token
    Auth->>Repo: findOneBy(username)
    Repo-->>Auth: User entity
    Auth->>Encoder: isPasswordValid(user, password)
    Encoder-->>Auth: Boolean result
    Auth->>Session: addSessionLifetime(USER_LOGIN_LIFETIME)
    Auth-->>User: Redirect to dashboard
```

The authentication process is handled by these key components:

| Component | Purpose |
|-----------|---------|
| `LoginFormAuthenticator` | Validates login attempts and creates user sessions |
| `UserPasswordEncoderInterface` | Securely hashes and verifies passwords |
| `ExpirableSessionsService` | Manages session lifetimes and expirations |

Sources:
- [src/Security/LoginFormAuthenticator.php:28-151]()
- [config/services.yaml:65-68]()

## Session Management

The PMS implements a custom session management system through the `ExpirableSessionsService` class. This service manages session expirations, ensuring that inactive users are automatically logged out and system unlocks are automatically revoked.

### Session Lifetimes

```mermaid
graph TD
    A["Request"] --> B["OnKernelRequestListener"]
    B --> C["handleSessionsLifetimes()"]
    C --> D["ExpirableSessionsService.handleSessionExpiration()"]
    D --> E["unsetExpiredSessionsKeysLifetimesAndRefreshRemaining()"]
    E --> F{"Session expired?"}
    F -- "Yes" --> G["Remove session data"]
    F -- "No" --> H["Extend session lifetime"]
    G --> I["removeExpiredSessionsKeysFromSession()"]
    
    B --> J["handleLogoutUserOnExpiredLoginSession()"]
    B --> K["handleTurnLockOffOnExpiredUnlockSession()"]
```

The system defines two primary session lifetimes in the `.env` file:

| Setting | Default | Purpose |
|---------|---------|---------|
| `APP_USER_LOGIN_SESSION_LIFETIME` | 1800 seconds (30 min) | Time before inactive users are logged out |
| `APP_SYSTEM_LOCK_SESSION_LIFETIME` | 900 seconds (15 min) | Time before system lock is reactivated |

Sources:
- [src/Services/Session/ExpirableSessionsService.php:25-214]()
- [src/Listeners/OnKernelRequestListener.php:216-286]()
- [.env:27-28]()

## Request Validation and Logging

Every request to the PMS is intercepted by the `OnKernelRequestListener` class, which provides several security features:

1. **Request Logging**: Every request is logged with URL, method, data, IP, and headers
2. **Method Validation**: Only GET and POST methods are allowed by default
3. **IP Restrictions**: Access can be restricted to specific IP addresses

### Request Processing Pipeline

```mermaid
graph TD
    A["HTTP Request"] --> B["onRequest()"]
    B --> C["handleSessionsLifetimes()"]
    C --> D["handleLogoutUserOnExpiredLoginSession()"]
    D --> E["handleTurnLockOffOnExpiredUnlockSession()"]
    E --> F["logRequest()"]
    F --> G["blockRequestTypes()"]
    G --> H["blockIp()"]
    H --> I["handleAnnotations()"]
```

The system records detailed information about each request for security auditing:

| Logged Information | Description |
|-------------------|-------------|
| Request URL | The full URL that was accessed |
| Request Method | HTTP method (GET, POST, etc.) |
| GET/POST Data | Data sent with the request (serialized as JSON) |
| IP Address | Client IP address |
| Request Content | Raw request body |
| Request Headers | HTTP headers (serialized as JSON) |

Sources:
- [src/Listeners/OnKernelRequestListener.php:106-209]()

## IP Access Restriction

The PMS can be configured to only allow access from specific IP addresses, providing an additional layer of security.

```mermaid
graph TD
    A["Request"] --> B["blockIp()"]
    B --> C{"IP restrictions enabled?"}
    C -- "No" --> D["Continue request"]
    C -- "Yes" --> E{"IP in allowed list?"}
    E -- "Yes" --> D
    E -- "No" --> F["Block request"]
    F --> G["Log attempt"]
    F --> H["Throw SecurityException"]
```

This feature is configured in the `.env` file:

```
APP_IPS_ACCESS_RESTRICTION="[]"  # Example: ["127.0.0.1","192.168.10.1"]
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:183-209]()
- [.env:29]()

## Resource Protection with ModuleAnnotation

The PMS uses annotations to protect entire modules or specific resources. The `ModuleAnnotation` is checked during request processing to determine if a user can access a particular resource.

```mermaid
graph TD
    A["Request"] --> B["handleAnnotations()"]
    B --> C["handleResourceLockAnnotation()"]
    C --> D["getClassForCalledUrl()"]
    D --> E["getClassAnnotation()"]
    E --> F{"Module locked?"}
    F -- "Yes" --> G["Redirect to dashboard"]
    F -- "No" --> H["Continue request"]
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:294-372]()

## Configuration System

The PMS uses a hierarchical configuration system that loads settings from various sources. This system is organized around specialized ConfigLoader classes.

### Configuration Loading Architecture

```mermaid
graph TD
    A[".env File"] --> B["Environment Variables"]
    B --> C["ConfigLoaders"]
    
    subgraph "ConfigLoaders"
        C1["ConfigLoaderSecurity"]
        C2["ConfigLoaderSession"]
        C3["ConfigLoaderSystem"]
    end
    
    C1 --> D1["Security Settings"]
    C2 --> D2["Session Settings"]
    C3 --> D3["System Settings"]
    
    D1 --> E["Application Services"]
    D2 --> E
    D3 --> E
```

The configuration system is built around these key components:

| Component | Purpose |
|-----------|---------|
| `ConfigLoaderSecurity` | Loads security settings like IP restrictions |
| `ConfigLoaderSession` | Manages session configuration like lifetime values |
| `ConfigLoaderSystem` | Handles system-wide settings |
| `Env` class | Direct access to environment variables |

Sources:
- [src/Controller/Core/ConfigLoaders.php:12-62]()
- [src/Controller/Core/Env.php:10-173]()
- [src/Services/ConfigLoaders/ConfigLoaderSession.php:5-37]()
- [src/Services/ConfigLoaders/ConfigLoaderSecurity.php]()
- [src/Services/ConfigLoaders/ConfigLoaderSystem.php:5-27]()

## Security-Related Environment Variables

The `.env` file contains several crucial security settings that can be adjusted:

| Variable | Purpose | Default |
|----------|---------|---------|
| `APP_USER_LOGIN_SESSION_LIFETIME` | User session timeout in seconds | 1800 (30 min) |
| `APP_SYSTEM_LOCK_SESSION_LIFETIME` | System lock timeout in seconds | 900 (15 min) |
| `APP_IPS_ACCESS_RESTRICTION` | List of allowed IP addresses | `[]` (no restriction) |
| `APP_SECRET` | Secret key for JWT tokens | Random string |
| `APP_DEBUG` | Enables debug information | `false` (production) |
| `APP_EMERGENCY_EMAILS_RECEIVER_EMAIL` | Email to send emergency alerts | User-defined |

Sources:
- [.env:6-39]()

## External Notification System

The PMS can send notifications about security events through the NotifierProxyLogger service, which supports both email and Discord notifications.

```mermaid
graph LR
    A["PMS"] --> B["NotifierProxyLoggerService"]
    B --> C["NotifierProxyLoggerBridge"]
    C --> D["External NPL Service"]
    
    E["Schedule Events"] --> B
    F["Security Events"] --> B
    
    subgraph "Notification Types"
        G["Email Notifications"]
        H["Discord Notifications"]
    end
    
    D --> G
    D --> H
```

Sources:
- [src/Services/External/NotifierProxyLoggerService.php:24-109]()
- [config/services.yaml:73-95]()

## Summary

The PMS implements a robust multi-layered security architecture with:

1. Form-based authentication with CSRF protection
2. Expirable session management
3. Request validation and logging
4. IP access restrictions
5. Resource protection through the System Lock feature
6. Configurable security settings
7. External notification capabilities

All these features work together to provide a secure environment for handling sensitive personal data while maintaining flexibility through configuration options.

---

# Page: System Lock

# System Lock

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [config/services.yaml](config/services.yaml)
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



The System Lock feature provides an additional layer of security beyond the standard user authentication in the Personal Management System. It allows users to protect sensitive information with a secondary password, ensuring that critical data remains hidden during normal usage and only becomes visible when explicitly unlocked. This document details the implementation, configuration, and usage of the System Lock mechanism.

## Purpose and Scope

The System Lock feature serves to:
- Provide a secondary protection layer for sensitive personal data
- Allow temporary access to confidential resources via a separate lock password
- Automatically hide protected resources after a period of inactivity
- Prevent unauthorized access to locked modules and directories

This document focuses solely on the System Lock mechanism. For information about general user authentication, see [Authentication](#7.2).

## Configuration

The System Lock timeout is configured in the `.env` file:

```
APP_SYSTEM_LOCK_SESSION_LIFETIME=900 #in seconds (15 min)
```

This setting determines how long the system remains unlocked before automatically relocking due to inactivity. The default is 15 minutes (900 seconds).

Sources: [.env:28-28](), [config/services.yaml:7-9]()

## System Lock Architecture

The System Lock feature integrates with Symfony's security framework and uses a custom session management approach to provide temporary access to protected resources.

```mermaid
flowchart TD
    A["User Interface"] --> B["LockedResourceController"]
    B --> C["UserRolesSessionService"]
    C --> D["Session Storage"]
    B --> E["ExpirableSessionsService"]
    E --> D
    F["OnKernelRequestListener"] --> E
    F --> C
    F --> B
    F --> G["Module Controllers"]
    G --> H["Protected Resources"]
```

Sources: [src/Listeners/OnKernelRequestListener.php:106-118](), [src/Services/Session/ExpirableSessionsService.php:25-214]()

### Key Components

1. **LockedResourceController**: Manages the locking and unlocking of resources
2. **UserRolesSessionService**: Handles the special permission role for accessing locked resources
3. **ExpirableSessionsService**: Controls session lifetime and automatic expiration
4. **OnKernelRequestListener**: Intercepts all requests to enforce access control

Sources: [src/Listeners/OnKernelRequestListener.php:32-373]()

## Usage Flow

The following diagram illustrates the typical usage flow of the System Lock feature:

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant LRC as "LockedResourceController"
    participant ESS as "ExpirableSessionsService"
    participant URSS as "UserRolesSessionService"
    
    User->>UI: Attempt to access locked resource
    UI->>LRC: Check if user can access
    LRC->>URSS: Check for unlock role
    URSS-->>LRC: Role not present
    LRC-->>UI: Redirect to dashboard
    UI-->>User: Show access denied message
    
    User->>UI: Click "Unlock" in user menu
    UI->>LRC: Request to unlock
    LRC->>User: Prompt for lock password
    User->>LRC: Enter lock password
    LRC->>LRC: Validate password
    LRC->>URSS: Grant ROLE_PERMISSION_SEE_LOCKED_RESOURCES
    LRC->>ESS: Set session expiration
    LRC-->>UI: Show unlocked interface
    UI-->>User: Show previously hidden resources
    
    Note over User,URSS: After period of inactivity
    ESS->>URSS: Remove unlock role
    UI->>User: "Unlock expired, reloading page"
```

Sources: [src/Listeners/OnKernelRequestListener.php:262-286](), [translations/messages.en.yaml:7-7]()

## Session Management

The System Lock uses a time-limited session to manage the unlock state:

1. When a user unlocks the system by providing the correct lock password, they are granted the `ROLE_PERMISSION_SEE_LOCKED_RESOURCES` role
2. This role is stored in the session with an expiration timestamp
3. The `ExpirableSessionsService` tracks the session lifetime
4. When the session expires due to inactivity, the role is automatically removed

### Session Expiration Handling

```mermaid
flowchart TD
    A["HTTP Request"] --> B["OnKernelRequestListener"]
    B --> C["Check if system was unlocked"]
    C -->|"Yes"| D["Call ExpirableSessionsService"]
    D --> E["Check if unlock session expired"]
    E -->|"Yes"| F["Remove unlock role"]
    E -->|"No"| G["Extend session lifetime"]
    F --> H["Check if unlock state changed"]
    H -->|"Yes"| I["Reload page with message"]
    H -->|"No"| J["Continue request"]
    G --> J
    C -->|"No"| J
```

Sources: [src/Listeners/OnKernelRequestListener.php:106-118](), [src/Services/Session/ExpirableSessionsService.php:42-47]()

## Resource Protection Mechanism

The protection mechanism for resources works as follows:

1. Controllers are marked with `ModuleAnnotation` to indicate they contain protected resources
2. The `OnKernelRequestListener` intercepts all HTTP requests
3. If the request is for a protected resource, the listener checks if the user has the unlock role
4. Unauthorized access attempts are redirected to the dashboard

### Request Interception Process

```mermaid
sequenceDiagram
    participant Request
    participant OKRL as "OnKernelRequestListener"
    participant ARS as "AnnotationReaderService"
    participant UMS as "UrlMatcherService"
    participant LRC as "LockedResourceController"
    
    Request->>OKRL: HTTP Request
    OKRL->>UMS: Get controller class for URL
    UMS-->>OKRL: Return controller class
    OKRL->>ARS: Get ModuleAnnotation for class
    ARS-->>OKRL: Return annotation if exists
    
    alt Has ModuleAnnotation
        OKRL->>LRC: isAllowedToSeeResource(moduleName)
        
        alt User has unlock role
            LRC-->>OKRL: Allow access
            OKRL-->>Request: Continue request
        else User lacks unlock role
            LRC-->>OKRL: Deny access
            OKRL->>OKRL: handleNotAllowedToSeeResource
            OKRL-->>Request: Redirect to dashboard
        end
    else No ModuleAnnotation
        OKRL-->>Request: Continue request
    end
```

Sources: [src/Listeners/OnKernelRequestListener.php:294-372]()

## Lockable Resources

The System Lock can protect several types of resources in the Personal Management System:

### File-Based Resources

The primary modules that support locking directories are:

1. **Files Module**: Document directories and file collections
2. **Images Module**: Image galleries and photo albums
3. **Video Module**: Video collections and directories

Each of these modules includes a settings page that allows administrators to configure which directories should be locked.

Sources: [src/assets/translations/en/modules.en.yaml:544-549](), [src/assets/translations/en/modules.en.yaml:562-567](), [src/assets/translations/en/modules.en.yaml:584-589]()

### Settings Configuration

Each file-based module has a settings page with a table for configuring locked resources:

| Path | Lock |
|------|------|
| /files/personal | 🔒 |
| /files/work | 🔓 |
| /images/private | 🔒 |
| /images/public | 🔓 |

The lock icon toggles the lock status for each directory. When the system is locked, these directories are hidden from the navigation menu and are not directly accessible.

Sources: [translations/messages.en.yaml:220-220]()

## User Interface

The System Lock has several UI components for user interaction:

### User Menu Options

The user menu in the top bar includes the following options related to System Lock:

- **Resources > Locked**: Indicates the system is currently locked (clicking locks the system)
- **Resources > Unlocked**: Indicates the system is currently unlocked (clicking unlocks the system)
- **Resources > Set lock password**: Allows setting or changing the lock password

Sources: [translations/messages.en.yaml:12-13]()

### Lock Password Form

When setting the lock password, users must provide a password and confirm it:

```yaml
systemLockPassword:
  labels:
    password: Lock Password
  placeholders:
    password: Enter lock password
```

Sources: [translations/messages.en.yaml:67-68]()

### Feedback Messages

The system provides feedback messages for lock-related actions:

```yaml
lock:
  resourceHasBeenLocked: Resource has been locked
  resourceHasBeenUnlocked: Resource has been unlocked
  wholeSystemWasLocked: Whole system was locked
  wholeSystemHasBeenUnlocked: Whole system has been unlocked
  unlockExpiredReloadingPage: Unlock expired, reloading page
  unauthorizedAccess: Unauthorized access!
```

Sources: [translations/messages.en.yaml:7-7]()

## Registration Process

When registering a new user, they can set their lock password during the registration process:

```yaml
UserRegisterType:
  username: Username
  email: Email
  password: Password
  passwordRepeat: Repeat password
  lockPassword: Lock password
  lockPasswordRepeat: Repeat lock password
  submit: Submit
```

This allows users to have a System Lock password ready to use as soon as they create their account.

Sources: [translations/messages.en.yaml:71-71]()

## Technical Details

### Session Lifetime Management

The System Lock uses the `ExpirableSessionsService` to manage session lifetimes. When a user unlocks the system, the service adds an expirable session with the configured lifetime:

```php
// When unlocking the system, something like this happens:
$this->expirableSessionsService->addSessionLifetime(
    ExpirableSessionsService::KEY_SESSION_SYSTEM_LOCK_LIFETIME,
    $systemLockLifetime,
    [User::ROLE_PERMISSION_SEE_LOCKED_RESOURCES]
);
```

The service regularly checks for and handles expired sessions on each request.

Sources: [src/Services/Session/ExpirableSessionsService.php:57-86]()

### OnKernelRequestListener

The `OnKernelRequestListener` is critical to the System Lock implementation. It intercepts all requests and:

1. Checks if the System Lock was previously unlocked (`isSystemLockUnlockedBeforeHandlingExpiration`)
2. Processes session expirations
3. Checks if the unlock status changed after handling expirations
4. If unlocked status changed to locked, it reloads the page with a message

Sources: [src/Listeners/OnKernelRequestListener.php:106-118](), [src/Listeners/OnKernelRequestListener.php:262-286]()

## Summary

The System Lock feature provides a robust second layer of security for protecting sensitive resources in the Personal Management System. Through a combination of session management, request interception, and role-based access control, it ensures that protected resources remain inaccessible until explicitly unlocked with the correct password. The automatic timeout feature adds an additional security measure by relocking the system after a period of inactivity.

This mechanism is particularly valuable for personal data management, where different sensitivity levels may exist within the same system, and temporary access to confidential information needs to be carefully controlled.

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/bundles.php](config/bundles.php)
- [config/packages/doctrine_migrations.yaml](config/packages/doctrine_migrations.yaml)
- [config/services.yaml](config/services.yaml)
- [src/Command/Crons/CronTransferDataToPmsIoCommand.php](src/Command/Crons/CronTransferDataToPmsIoCommand.php)
- [src/Controller/Core/ConfigLoaders.php](src/Controller/Core/ConfigLoaders.php)
- [src/Controller/Core/Env.php](src/Controller/Core/Env.php)
- [src/Listeners/OnKernelRequestListener.php](src/Listeners/OnKernelRequestListener.php)
- [src/Security/LoginFormAuthenticator.php](src/Security/LoginFormAuthenticator.php)
- [src/Services/ConfigLoaders/ConfigLoaderSession.php](src/Services/ConfigLoaders/ConfigLoaderSession.php)
- [src/Services/ConfigLoaders/ConfigLoaderSystem.php](src/Services/ConfigLoaders/ConfigLoaderSystem.php)
- [src/Services/External/NotifierProxyLoggerService.php](src/Services/External/NotifierProxyLoggerService.php)
- [src/Services/External/PmsIoService.php](src/Services/External/PmsIoService.php)
- [src/Services/Session/ExpirableSessionsService.php](src/Services/Session/ExpirableSessionsService.php)
- [symfony.lock](symfony.lock)

</details>



This document provides a technical overview of the authentication system used in Personal Management System (PMS). It details the authentication flow, session management, and security mechanisms implemented to control access to the application. For information about resource-level authorization and the System Lock feature, see [System Lock](#7.1).

## 1. Authentication Architecture

The Personal Management System implements a custom authentication mechanism built on top of Symfony's security components. The system handles user authentication, session management, automatic logout on inactivity, and IP-based access restrictions.

```mermaid
classDiagram
    class LoginFormAuthenticator {
        -entityManager
        -urlGenerator
        -csrfTokenManager
        -passwordEncoder
        -expirableSessionsService
        +supports(Request)
        +getCredentials(Request)
        +getUser(credentials, UserProvider)
        +checkCredentials(credentials, User)
        +onAuthenticationSuccess(Request, Token, providerKey)
    }
    
    class ExpirableSessionsService {
        -session
        +handleSessionExpiration(Request)
        +addSessionLifetime(sessionKey, lifetime, roles)
        +addExpirableSession(key, value, lifetime, roles)
        +hasExpirableSession(key)
        +removeExpirableSession(key)
    }
    
    class OnKernelRequestListener {
        -securityLogger
        -expirableSessionsService
        -app
        +onRequest(RequestEvent)
        -handleSessionsLifetimes(RequestEvent)
        -handleLogoutUserOnExpiredLoginSession(RequestEvent)
        -handleTurnLockOffOnExpiredUnlockSession(RequestEvent)
        -logRequest(RequestEvent)
        -blockRequestTypes(RequestEvent)
        -blockIp(RequestEvent)
    }
    
    class ConfigLoaderSession {
        -systemLockLifetime
        -userLoginLifetime
        +getSystemLockLifetime()
        +getUserLoginLifetime()
    }
    
    LoginFormAuthenticator --> ExpirableSessionsService: uses
    OnKernelRequestListener --> ExpirableSessionsService: uses
    LoginFormAuthenticator --> ConfigLoaderSession: uses
    OnKernelRequestListener --> ConfigLoaderSession: uses
```

Sources:
- [src/Security/LoginFormAuthenticator.php]()
- [src/Services/Session/ExpirableSessionsService.php]()
- [src/Listeners/OnKernelRequestListener.php]()
- [src/Services/ConfigLoaders/ConfigLoaderSession.php]()

## 2. Authentication Flow

The diagram below illustrates the authentication workflow from login to session management and automatic logout:

```mermaid
sequenceDiagram
    participant User
    participant LoginPage as "Login Page (/login)"
    participant LoginFormAuth as "LoginFormAuthenticator"
    participant UserRepo as "User Repository"
    participant ExpirableSessions as "ExpirableSessionsService"
    participant RequestListener as "OnKernelRequestListener"
    
    User->>LoginPage: Access login page
    LoginPage->>User: Display login form
    User->>LoginFormAuth: Submit credentials (POST /login_check)
    LoginFormAuth->>LoginFormAuth: Validate CSRF token
    LoginFormAuth->>UserRepo: Find user by username
    
    alt User not found
        UserRepo-->>LoginFormAuth: User not found
        LoginFormAuth-->>User: Authentication failed
    else User found
        UserRepo-->>LoginFormAuth: Return User entity
        LoginFormAuth->>LoginFormAuth: Verify password (isPasswordValid)
        
        alt Password invalid
            LoginFormAuth-->>User: Authentication failed
        else Password valid
            LoginFormAuth->>ExpirableSessions: addSessionLifetime(KEY_SESSION_USER_LOGIN_LIFETIME)
            LoginFormAuth-->>User: Redirect to dashboard
        end
    end
    
    loop For each subsequent request
        User->>RequestListener: Make request
        RequestListener->>ExpirableSessions: handleSessionExpiration()
        
        alt Session expired
            ExpirableSessions-->>RequestListener: Session expired
            RequestListener->>RequestListener: logoutCurrentlyLoggedInUser()
            RequestListener-->>User: Redirect to login with expiration message
        else Session valid
            ExpirableSessions->>ExpirableSessions: Refresh session timestamp
            RequestListener->>RequestListener: Continue request processing
            RequestListener-->>User: Return requested resource
        end
    end
```

Sources:
- [src/Security/LoginFormAuthenticator.php:70-150]()
- [src/Services/Session/ExpirableSessionsService.php:42-116]()
- [src/Listeners/OnKernelRequestListener.php:106-118]()
- [src/Listeners/OnKernelRequestListener.php:230-256]()

## 3. Key Components

### 3.1 LoginFormAuthenticator

The `LoginFormAuthenticator` is a Symfony Guard authenticator that handles the login form authentication process. It extends Symfony's `AbstractFormLoginAuthenticator` and implements `PasswordAuthenticatedInterface`.

Key responsibilities:
- Validates form submissions using CSRF tokens
- Retrieves user from the database
- Verifies password using the password encoder
- Sets up expirable sessions on successful login
- Redirects to appropriate pages based on authentication result

Notable methods:
- `supports()`: Determines when authentication is triggered (on POST to login route)
- `getCredentials()`: Extracts credentials from the request
- `getUser()`: Retrieves the user based on credentials
- `checkCredentials()`: Validates the password
- `onAuthenticationSuccess()`: Handles successful login, including setting up expirable session

Sources:
- [src/Security/LoginFormAuthenticator.php:28-151]()

### 3.2 ExpirableSessionsService

The `ExpirableSessionsService` manages session lifetimes and automatic expiration. Unlike standard Symfony sessions that expire only when the browser is closed, expirable sessions will automatically invalidate after a configurable period of inactivity.

Key features:
- Adds expiration timestamps to session data
- Checks and handles expired sessions on each request
- Refreshes the expiration time for active sessions
- Supports both user login sessions and system lock sessions

Notable methods:
- `addSessionLifetime()`: Adds expiration data for a session key
- `handleSessionExpiration()`: Validates and refreshes session lifetimes
- `hasExpirableSession()`: Checks if a session key has expiration data
- `removeExpirableSession()`: Removes both the session data and expiration information

Sources:
- [src/Services/Session/ExpirableSessionsService.php:25-214]()

### 3.3 OnKernelRequestListener

The `OnKernelRequestListener` is a global request listener that intercepts all HTTP requests to the application. It serves as a security layer by handling session validation, logging, and access restrictions.

Key responsibilities:
- Checks and refreshes session lifetimes
- Forces logout when user sessions expire
- Handles system lock expiration
- Logs all requests for security auditing
- Blocks unauthorized request types and IP addresses
- Handles resource lock annotations for page access

Notable methods:
- `onRequest()`: Main entry point for request processing
- `handleSessionsLifetimes()`: Validates session expiration
- `handleLogoutUserOnExpiredLoginSession()`: Forces logout when session has expired
- `handleTurnLockOffOnExpiredUnlockSession()`: Handles system lock expiration
- `logRequest()`: Logs request details
- `blockIp()`: Restricts access based on IP address

Sources:
- [src/Listeners/OnKernelRequestListener.php:32-373]()

## 4. Security Features

### 4.1 Session Management

The authentication system implements custom session management with automatic expiration:

1. **Session Timeouts**: 
   - User login sessions expire after a configurable period of inactivity (default: 30 minutes)
   - System lock sessions expire after their own timeout (default: 15 minutes)

2. **Forced Logout**: 
   - When a user session expires, the system automatically logs out the user
   - This applies to both regular page visits and AJAX requests

3. **Session Extension**:
   - Each user action refreshes the session timeout
   - Only inactive users are logged out

Sources:
- [src/Services/Session/ExpirableSessionsService.php:42-116]()
- [.env:27-28]()

### 4.2 IP Restrictions

The system can restrict access to specific IP addresses, enhancing security for sensitive deployments:

1. **Configuration**:
   - IP restrictions are configured in the `.env` file
   - Multiple IPs can be defined in a JSON-formatted array

2. **Enforcement**:
   - `OnKernelRequestListener` validates the client IP against allowed IPs
   - Requests from unauthorized IPs are blocked before any controller is executed

Example configuration in `.env`:
```
APP_IPS_ACCESS_RESTRICTION=["127.0.0.1","192.168.10.1"]
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:183-208]()
- [.env:29]()

### 4.3 Request Logging

All requests to the application are logged for security auditing:

1. **Logged information**:
   - Request URL
   - Request method (GET, POST)
   - Request parameters
   - Client IP address
   - Request content
   - HTTP headers

2. **Log Storage**:
   - Logs are written to the security logger 
   - Can be used for forensic analysis and security monitoring

Sources:
- [src/Listeners/OnKernelRequestListener.php:129-150]()

## 5. Configuration

The authentication system is configured through environment variables and service configuration:

### 5.1 Environment Variables

| Variable | Description | Default Value |
|----------|-------------|---------------|
| APP_USER_LOGIN_SESSION_LIFETIME | Duration in seconds before an idle user is logged out | 1800 (30 minutes) |
| APP_SYSTEM_LOCK_SESSION_LIFETIME | Duration in seconds before system lock reactivates | 900 (15 minutes) |
| APP_IPS_ACCESS_RESTRICTION | JSON array of allowed IP addresses | [] (no restriction) |

Sources:
- [.env:27-29]()

### 5.2 ConfigLoaderSession

The `ConfigLoaderSession` service loads session lifetime configurations from environment variables and makes them available to the authentication components:

```mermaid
flowchart LR
    ENV[".env File"] --> ConfigLoader["ConfigLoaderSession"]
    ConfigLoader --> LoginAuth["LoginFormAuthenticator"]
    ConfigLoader --> ExpSession["ExpirableSessionsService"]
    ConfigLoader --> RequestListener["OnKernelRequestListener"]
```

Sources:
- [src/Services/ConfigLoaders/ConfigLoaderSession.php:5-37]()
- [config/services.yaml:59-63]()

## 6. Integration with System Lock

The authentication system works together with the System Lock feature ([see System Lock page](#7.1)) to provide two levels of security:

1. **Authentication**: Controls access to the entire application
2. **System Lock**: Controls access to specific modules and resources within the application

The OnKernelRequestListener handles both features by:
- Managing user login expiration through `handleLogoutUserOnExpiredLoginSession()`
- Managing system lock expiration through `handleTurnLockOffOnExpiredUnlockSession()`
- Processing module annotations to enforce resource locking through `handleResourceLockAnnotation()`

When a user unlocks the System Lock, a separate expirable session is created with its own lifetime. If this session expires, the System Lock is automatically reactivated, requiring the user to unlock it again.

Sources:
- [src/Listeners/OnKernelRequestListener.php:262-286]()
- [src/Listeners/OnKernelRequestListener.php:308-352]()

---

# Page: Data Integration

# Data Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/bundles.php](config/bundles.php)
- [config/packages/doctrine_migrations.yaml](config/packages/doctrine_migrations.yaml)
- [src/Command/Crons/CronTransferDataToPmsIoCommand.php](src/Command/Crons/CronTransferDataToPmsIoCommand.php)
- [src/Services/External/PmsIoService.php](src/Services/External/PmsIoService.php)
- [symfony.lock](symfony.lock)

</details>



## Purpose and Overview

The Data Integration system in the Personal Management System (PMS) enables synchronization of user data with an external service called PMS-IO. This system allows for secure transfer of sensitive information such as notes and passwords to create backups or enable access from multiple locations. The integration is primarily designed to work autonomously through scheduled tasks that periodically synchronize data.

Sources: [src/Services/External/PmsIoService.php](), [src/Command/Crons/CronTransferDataToPmsIoCommand.php](), [composer.json:65-66]()

## Architecture Overview

The Data Integration system comprises several components that work together to securely transfer data from the PMS to the external PMS-IO service.

### Data Integration System Architecture

```mermaid
flowchart TB
    subgraph "PMS"
        A["CronTransferDataToPmsIoCommand"]
        B["PmsIoService"]
        C["PmsIoBridge"]
        E["EncryptorInterface"]
        F["Entity Controllers"]
    end

    subgraph "External System"
        D["PMS-IO Service"]
    end

    F -->|"Provides data"| A
    A -->|"Orchestrates transfer"| B
    B -->|"Uses"| E
    B -->|"Makes API calls via"| C
    C -->|"HTTP/HTTPS requests"| D
```

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php](), [src/Services/External/PmsIoService.php]()

### Key Components

1. **CronTransferDataToPmsIoCommand**: A Symfony command that orchestrates the entire data transfer process.
2. **PmsIoService**: The service responsible for formatting and encrypting data before sending it to PMS-IO.
3. **PmsIoBridge**: Handles the actual communication with the external PMS-IO service.
4. **Entity Controllers**: Provide access to the data that needs to be transferred.
5. **EncryptorInterface**: Encrypts sensitive data before it's sent over the network.

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:34-40](), [src/Services/External/PmsIoService.php:60-65]()

## Data Flow Process

The data integration system follows a specific process to securely transfer data to the PMS-IO service.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant Command as "CronTransferDataToPmsIoCommand"
    participant EntityControllers as "Entity Controllers"
    participant Service as "PmsIoService"
    participant Encryptor as "EncryptorInterface"
    participant Bridge as "PmsIoBridge"
    participant External as "PMS-IO Service"

    Command->>Service: isAllowedToInsert()
    Service->>Bridge: isAllowedToInsert()
    Bridge->>External: HTTP Request
    External-->>Bridge: Response
    Bridge-->>Service: IsAllowedToInsertResponse
    Service-->>Command: IsAllowedToInsertResponse
    
    alt Data insertion allowed
        Command->>EntityControllers: Get notes categories data
        EntityControllers-->>Command: Notes categories entities
        Command->>Service: insertNotesCategories(categories)
        Service->>Encryptor: encrypt(sensitive data)
        Encryptor-->>Service: Encrypted data
        Service->>Bridge: insertNotesCategories(request)
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: InsertNotesCategoriesResponse
        Service-->>Command: InsertNotesCategoriesResponse
        
        Command->>EntityControllers: Get notes data
        EntityControllers-->>Command: Notes entities
        Command->>Service: insertNotes(notes)
        Service->>Encryptor: encrypt(sensitive data)
        Encryptor-->>Service: Encrypted data
        Service->>Bridge: insertNotes(request)
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: InsertNotesResponse
        Service-->>Command: InsertNotesResponse
        
        Command->>EntityControllers: Get password groups data
        EntityControllers-->>Command: Password groups entities
        Command->>Service: insertPasswordsGroups(groups)
        Service->>Encryptor: encrypt(sensitive data)
        Encryptor-->>Service: Encrypted data
        Service->>Bridge: insertPasswordsGroups(request)
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: InsertPasswordsGroupsResponse
        Service-->>Command: InsertPasswordsGroupsResponse
        
        Command->>EntityControllers: Get passwords data
        EntityControllers-->>Command: Passwords entities
        Command->>Service: insertPasswords(passwords)
        Service->>Encryptor: encrypt(sensitive data)
        Encryptor-->>Service: Encrypted data
        Service->>Bridge: insertPasswords(request)
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: InsertPasswordsResponse
        Service-->>Command: InsertPasswordsResponse
        
        Command->>Service: setTransferDoneState()
        Service->>Bridge: setTransferDoneState()
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: SetTransferDoneStateResponse
        Service-->>Command: SetTransferDoneStateResponse
    end
```

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:56-78](), [src/Services/External/PmsIoService.php:77-255]()

## Transferred Data Types

The PMS currently transfers two main types of data to the PMS-IO service:

### Data Types Overview

```mermaid
classDiagram
    class NoteCategoryDTO {
        +id: int
        +name: string (encrypted)
        +parentId: string
        +color: string
        +icon: string
    }
    
    class NoteDTO {
        +id: int
        +categoryId: int
        +title: string (encrypted)
        +body: string (encrypted)
    }
    
    class PasswordGroupDTO {
        +id: int
        +name: string (encrypted)
    }
    
    class PasswordDTO {
        +id: int
        +groupId: int
        +login: string (encrypted)
        +password: string (encrypted)
        +url: string (encrypted)
        +description: string (encrypted)
    }
    
    NoteCategoryDTO "1" -- "many" NoteDTO: contains
    PasswordGroupDTO "1" -- "many" PasswordDTO: contains
```

Sources: [src/Services/External/PmsIoService.php:77-215]()

### Notes Data

Notes data consists of note categories and the notes themselves:

1. **Note Categories**: Organizational structures for notes, with attributes like:
   - ID, name, parent category ID, color, and icon
   - The name field is encrypted before transfer

2. **Notes**: The actual note content, with attributes like:
   - ID, category ID, title, and body
   - Both title and body are encrypted before transfer

Sources: [src/Services/External/PmsIoService.php:152-215]()

### Passwords Data

Passwords data consists of password groups and the passwords themselves:

1. **Password Groups**: Organizational structures for passwords, with attributes like:
   - ID and name
   - The name field is encrypted before transfer

2. **Passwords**: The actual password entries, with attributes like:
   - ID, group ID, login, password, URL, and description
   - All sensitive fields (login, password, URL, description) are encrypted before transfer

Sources: [src/Services/External/PmsIoService.php:77-141]()

## Security Measures

The data integration system implements several security measures to protect sensitive data:

1. **Field-Level Encryption**: Individual fields containing sensitive information are encrypted before being sent to the PMS-IO service.
2. **Transfer Validation**: Before initiating data transfer, the system checks if it's allowed to insert data.
3. **Secure Communication**: The communication between PMS and PMS-IO occurs via HTTPS.
4. **Error Handling**: All operations are wrapped in try-catch blocks to handle exceptions gracefully.

Sources: [src/Services/External/PmsIoService.php:82-87](), [src/Services/External/PmsIoService.php:124-125](), [src/Services/External/PmsIoService.php:158-159](), [src/Services/External/PmsIoService.php:195-196]()

## Integration Process

### Command Execution Flow

```mermaid
flowchart TD
    A["Start Command"] --> B["Check if allowed to insert"]
    B --> C{"Allowed?"}
    C -->|"Yes"| D["Insert Notes Data"]
    C -->|"No"| I["Exit"]
    D --> E["Insert Passwords Data"]
    E --> F["Set Transfer Done State"]
    F --> G["Log completion"]
    G --> I["Exit"]
```

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:56-78]()

### Integration Process Details

1. **Initiation**: The process starts with the execution of the `CronTransferDataToPmsIoCommand`.
2. **Validation**: The command checks if it's allowed to insert data into PMS-IO using `isAllowedToInsert()`.
3. **Data Transfer**:
   - If allowed, the command transfers notes categories and notes data
   - Then it transfers password groups and passwords data
4. **Completion**: After successful transfer, the command sets the transfer state to "done" in PMS-IO.
5. **Logging**: All steps are logged for monitoring and troubleshooting.

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:56-78](), [src/Command/Crons/CronTransferDataToPmsIoCommand.php:87-143]()

## Data Transfer Sequence

The order of data transfer is important to maintain data integrity:

1. First, the system transfers **note categories** before transferring notes because notes need to be associated with existing categories.
2. Then, it transfers the actual **notes**, which reference the previously transferred categories.
3. Similarly, it transfers **password groups** before transferring passwords.
4. Finally, it transfers the actual **passwords**, which reference the previously transferred groups.

This sequence ensures that all relationships between entities are maintained during the transfer process.

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:118-143]()

## Configuration

The PMS-IO integration is configured through dependencies specified in the `composer.json` file. The system requires the `volmarg/personal-management-system-io-bridge` package, which facilitates communication with the PMS-IO service.

### Dependencies

| Package | Purpose |
|---------|---------|
| volmarg/personal-management-system-io-bridge | Provides the bridge to communicate with the PMS-IO service |
| volmarg/notifier-proxy-logger-bridge | Handles logging and notifications for the data transfer process |
| specshaper/encrypt-bundle | Handles encryption of sensitive data |

Sources: [composer.json:65-66](), [composer.json:142-147]()

## Technical Implementation

The data integration system leverages several Symfony components:

1. **Command Pattern**: The integration is implemented as a Symfony command that can be executed via the console.
2. **Service Pattern**: The functionality is encapsulated in services that handle specific aspects of the integration.
3. **DTO Pattern**: Data Transfer Objects are used to structure the data being sent to the PMS-IO service.
4. **Repository Pattern**: Entity repositories are used to retrieve the data to be transferred.

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php](), [src/Services/External/PmsIoService.php]()

## Conclusion

The Data Integration system provides a secure and automated way to transfer sensitive data from the Personal Management System to the external PMS-IO service. By leveraging encryption and following a structured process, the system ensures data integrity and security throughout the transfer process.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-first-run.sh](docker-first-run.sh)
- [docker/nginx/nginx.conf](docker/nginx/nginx.conf)
- [docker/php-fpm/Dockerfile](docker/php-fpm/Dockerfile)
- [docker/php-fpm/php.ini](docker/php-fpm/php.ini)
- [src/.preload.php](src/.preload.php)

</details>



## Purpose and Scope

This document details the deployment process for the Personal Management System (PMS), a web application for managing personal data. It covers both standard installation and Docker-based deployment, along with the necessary configurations and requirements. The page focuses on getting the system up and running in various environments.

For information about system architecture and components, see [Core Architecture](#2).

## System Requirements

Personal Management System requires the following components to operate properly:

| Component | Version |
|-----------|---------|
| PHP       | 7.4.x   |
| MySQL/MariaDB | Any recent version |
| Node.js   | 10.22.1 |
| Web Server | Nginx/Apache |

The application has been primarily tested on Ubuntu 20.x, but can run on both Windows and Linux environments.

Sources: [README.md:120-138]()

## Deployment Options

Personal Management System can be deployed in two primary ways:

```mermaid
flowchart TD
    A["Deployment Options"] --> B["Standard Installation"]
    A --> C["Docker Deployment"]
    
    B --> D["Direct server installation"]
    B --> E["Environment setup required"]
    
    C --> F["Containerized environment"]
    C --> G["Includes all dependencies"]
```

Each approach has different prerequisites and setup processes as detailed in the following sections.

Sources: [README.md:78-89]()

## Standard Installation

The standard installation requires a manually configured environment with PHP, MySQL, and a web server.

### Prerequisites

1. PHP 7.4.x with required extensions:
   - intl
   - pdo_mysql
   - zip
   - gd

2. Composer (PHP package manager)
3. MySQL/MariaDB database
4. Web server (Nginx or Apache) configured to serve Symfony applications

### Installation Process

For standard installation, use the provided Composer script:

```
composer pms-installer
```

This script handles:
- Environment configuration
- Database setup
- Required permissions
- Initial data creation

Sources: [README.md:80-89]()

## Docker Deployment

Docker deployment encapsulates the application and all its dependencies in containers, providing an isolated environment that works consistently across different platforms.

### Docker Architecture

```mermaid
graph TD
    subgraph "Docker Environment"
        A["nginx container"] --> B["php-fpm container"]
        B --> C["mariadb container"]
        D["adminer container"] --> C
    end
    
    E["Host System (Port 8001)"] --> A
    F["Host System (Port 8081)"] --> D
```

The Docker setup consists of four main containers that work together to run the application:

| Container | Purpose | Base Image |
|-----------|---------|------------|
| nginx | Web server | nginx:alpine |
| php-fpm | PHP processing | php:7.4-fpm |
| mariadb | Database | mariadb |
| adminer | Database management UI | adminer |

Sources: [docker-compose.yml:1-35](), [docker/nginx/nginx.conf:1-26]()

### Container Details

```mermaid
graph LR
    subgraph "Docker Services"
        A["nginx:alpine"] --> B["Serves /application/public"]
        
        C["php-fpm"] --> D["PHP 7.4 with extensions"]
        D --> E["intl, pdo_mysql, zip, gd, apcu"]
        
        F["mariadb"] --> G["Stores PMS database"]
        
        H["adminer"] --> I["Database management interface"]
    end
```

#### PHP-FPM Container

The PHP-FPM container is built from a Dockerfile that:
- Uses PHP 7.4-fpm as the base image
- Installs required PHP extensions (intl, pdo_mysql, zip, gd, apcu)
- Configures PHP with a 4GB memory limit
- Installs Composer for dependency management

Sources: [docker/php-fpm/Dockerfile:1-35](), [docker/php-fpm/php.ini:1-6]()

#### Nginx Container

The Nginx container:
- Uses the nginx:alpine image
- Maps to port 8001 on the host
- Is configured to serve the application from /application/public
- Passes PHP requests to the php-fpm container

Sources: [docker-compose.yml:13-21](), [docker/nginx/nginx.conf:1-26]()

#### MariaDB Container

The MariaDB container:
- Stores the application database
- Uses a persistent volume for data storage
- Is configured with environment variables for database name and root password

Sources: [docker-compose.yml:3-12]()

#### Adminer Container

The Adminer container:
- Provides a web interface for database management
- Is accessible on port 8081 of the host

Sources: [docker-compose.yml:30-35]()

### Docker Installation Process

```mermaid
sequenceDiagram
    participant User
    participant Docker
    participant Composer
    participant PMS
    
    User->>Docker: "docker-compose up"
    Docker->>Docker: "Create containers"
    User->>Docker: "Execute docker-first-run.sh"
    Docker->>Composer: "composer install"
    Composer->>PMS: "Install dependencies"
    Docker->>PMS: "composer pms-installer-docker"
    PMS->>PMS: "Configure system"
    Docker->>PMS: "chmod 777 .env"
    PMS->>User: "System ready"
```

To deploy the system using Docker:

1. Clone the repository
   ```
   git clone https://github.com/Volmarg/personal-management-system.git
   cd personal-management-system
   ```

2. Start the Docker containers
   ```
   docker-compose up -d
   ```

3. Run the first-time setup script
   ```
   docker exec -it php-fpm bash -c "./docker-first-run.sh"
   ```

This script performs the following operations:
- Installs Composer dependencies
- Runs the Docker-specific installer
- Sets appropriate permissions for the .env file

After completion, the system should be accessible at http://localhost:8001

Sources: [docker-first-run.sh:1-3](), [docker-compose.yml:1-35]()

## Configuration Options

### Environment Variables

Key environment variables configured during deployment:

| Variable | Purpose | Default |
|----------|---------|---------|
| MYSQL_DATABASE | Database name | pms |
| MYSQL_ROOT_PASSWORD | Database root password | password |
| DATABASE_URL | Database connection string | mysql://root:password@mariadb:3306/pms |

### Persistent Data

Docker deployment uses volumes for data persistence:

- MariaDB data: `./data:/var/lib/mysql`
- Application files: `.:/application`
- Uploaded files: Stored in `/public/upload/` (excluded from Git)

Sources: [docker-compose.yml:10-11](), [docker-compose.yml:17-18](), [.gitignore:42]()

### PHP Configuration

The PHP container is configured with:

- 4GB memory limit
- APCu caching enabled
- Various PHP extensions for database, internationalization, and image processing

Sources: [docker/php-fpm/php.ini:1-6](), [docker/php-fpm/Dockerfile:3-30]()

## Post-Deployment Access

After successful deployment:

1. The application is accessible:
   - Standard installation: Depends on web server configuration
   - Docker: http://localhost:8001

2. Database management interface (Docker only):
   - http://localhost:8081

3. Default credentials from the demo:
   - Username: admin
   - Password: admin

Sources: [README.md:18-22](), [docker-compose.yml:21](), [docker-compose.yml:34]()

## Troubleshooting

### Common Issues

1. **Permissions problems**:
   - Ensure proper permissions for `var/cache/`, `var/sessions/`, and `public/upload/` directories
   - Docker: The first-run script should set these automatically

2. **Database connection issues**:
   - Check the `DATABASE_URL` in `.env`
   - For Docker: Ensure the MariaDB container is running

3. **Missing environment configuration**:
   - Verify `.env` file exists and contains necessary configurations

### Log Locations

- Application logs: `var/log/`
- Docker logs: `docker logs [container_name]`
- Nginx access logs (Docker): `/var/log/nginx/application.access.log` within the Nginx container
- PHP errors (Docker): `/var/log/nginx/application_php_errors.log` within the Nginx container

Sources: [docker/nginx/nginx.conf:6](), [docker/nginx/nginx.conf:20]()

---

# Page: Docker Setup

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-first-run.sh](docker-first-run.sh)
- [docker/nginx/nginx.conf](docker/nginx/nginx.conf)
- [docker/php-fpm/Dockerfile](docker/php-fpm/Dockerfile)
- [docker/php-fpm/php.ini](docker/php-fpm/php.ini)
- [src/.preload.php](src/.preload.php)

</details>



## Purpose

This document details the Docker configuration and deployment process for Personal Management System (PMS). It covers the Docker services, their relationships, configuration files, and instructions for deploying the application using Docker. For information about environment-specific configuration options, please refer to [Configuration Options](#9.2).

## Overview

The Personal Management System can be deployed using Docker, which provides a containerized environment with all necessary components preconfigured. The Docker setup consists of four main services: a web server (Nginx), a PHP processor (PHP-FPM), a database server (MariaDB), and a database management tool (Adminer).

```mermaid
graph TD
    subgraph "Docker Environment"
        A["nginx (Web Server)"] --> B["php-fpm (PHP Processor)"]
        B --> C["mariadb (Database)"]
        D["adminer (DB Management)"] --> C
    end
    E["Host Machine"] --> A
    E --> D

    A --> |"Port 8001:80"| E
    D --> |"Port 8081:8080"| E
```

Sources: [docker-compose.yml](), [docker/nginx/nginx.conf]()

## Docker Services

### Service Components

The Docker environment consists of the following services, defined in the docker-compose.yml file:

| Service | Image/Build | Purpose | Exposed Ports |
|---------|-------------|---------|--------------|
| mariadb | mariadb | Database server | (internal) |
| nginx | nginx:alpine | Web server | 8001:80 |
| php-fpm | Custom build | PHP processor | (internal) |
| adminer | adminer | Database management | 8081:8080 |

Sources: [docker-compose.yml]()

### Service Relationships

```mermaid
graph LR
    subgraph "External Access"
        A["Browser"] 
    end
    
    subgraph "Docker Containers"
        B["nginx"]
        C["php-fpm"]
        D["mariadb"]
        E["adminer"]
    end
    
    A -->|"http://localhost:8001"| B
    A -->|"http://localhost:8081"| E
    B -->|"fastcgi_pass"| C
    C -->|"pdo_mysql"| D
    E -->|"database connection"| D
```

Sources: [docker-compose.yml](), [docker/nginx/nginx.conf](), [docker/php-fpm/Dockerfile]()

## Configuration Files

The Docker setup relies on several configuration files that define the behavior of each service:

### docker-compose.yml

The main Docker Compose configuration file that defines all services, their images, volumes, and network settings.

Key configurations:
- MariaDB environment variables for database setup
- Volume mappings for persistent data storage
- Port mappings for external access
- Working directory settings for application code

Sources: [docker-compose.yml]()

### PHP-FPM Dockerfile

A custom Dockerfile that builds the PHP-FPM service with all required PHP extensions and configurations.

```mermaid
graph TD
    A["php:7.4-fpm (Base Image)"]
    B["Install Dependencies"]
    C["Configure PHP Extensions"]
    D["Install Composer"]
    E["Copy Custom php.ini"]
    F["Install APCu"]
    G["Final PHP-FPM Image"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

The Dockerfile installs the following extensions:
- intl (for internationalization)
- pdo and pdo_mysql (for database connections)
- zip (for archive handling)
- gd (for image processing)
- apcu (for caching)

Sources: [docker/php-fpm/Dockerfile]()

### Nginx Configuration

The nginx.conf file configures the Nginx web server to handle HTTP requests and forward PHP requests to the PHP-FPM service.

Key configurations:
- Document root set to `/application/public`
- PHP requests forwarded to php-fpm service
- URL rewriting for Symfony routing
- Maximum upload size set to 108MB

Sources: [docker/nginx/nginx.conf]()

### PHP Configuration

The php.ini file contains custom PHP settings:

- Memory limit: 4GB
- APCu extension enabled
- APC settings for CLI mode

Sources: [docker/php-fpm/php.ini]()

## Installation and Deployment

### Prerequisites

Before deploying PMS with Docker, ensure you have the following installed:
- Docker Engine
- Docker Compose

### Deployment Steps

1. Clone the repository:
   ```
   git clone https://github.com/Volmarg/personal-management-system.git
   cd personal-management-system
   ```

2. Run the Docker first-run script:
   ```
   sh docker-first-run.sh
   ```

   This script performs the following actions:
   - Installs Composer dependencies
   - Runs the PMS Docker installer
   - Sets appropriate permissions on the .env file

3. Start the Docker services:
   ```
   docker-compose up -d
   ```

4. Access the application:
   - Web application: http://localhost:8001
   - Database management (Adminer): http://localhost:8081
     - Server: mariadb
     - Username: root
     - Password: password (as defined in docker-compose.yml)
     - Database: pms

Sources: [docker-first-run.sh](), [docker-compose.yml](), [README.md:77-89]()

## Data Persistence

The Docker configuration is set up to persist data across container restarts and rebuilds:

- **Database data**: Stored in the `./data` directory on the host, mapped to `/var/lib/mysql` in the MariaDB container
- **Application files**: The entire application directory is mapped to all containers that need it

Note that the `data` directory is excluded from Git in the `.gitignore` file to prevent committing database files to the repository.

Sources: [docker-compose.yml](), [.gitignore:45-46]()

## Docker-Specific Configuration

### Preloading

The application includes a PHP preloading file at `src/.preload.php` that was provided alongside the Docker configuration. This file is related to PHP 7.4's preloading feature but is only used if a specific cache file exists.

Sources: [src/.preload.php]()

## Common Operations

### Accessing Container Shells

To access a shell in any of the containers:

```
docker-compose exec [service-name] bash
```

For example, to access the PHP-FPM container:
```
docker-compose exec php-fpm bash
```

### Viewing Logs

To view logs from the containers:

```
docker-compose logs [service-name]
```

### Rebuilding Services

If you make changes to Dockerfiles or configuration files, rebuild the services:

```
docker-compose build
docker-compose up -d
```

## Troubleshooting

### Permission Issues

If you encounter permission issues with file access:

1. Ensure the `docker-first-run.sh` script has been executed
2. Verify that the permissions on the `.env` file are correct (should be writable)
3. Check if the data directory has appropriate permissions

Sources: [docker-first-run.sh]()

### Database Connection Issues

If the application cannot connect to the database:

1. Verify the MariaDB container is running: `docker-compose ps`
2. Check the database credentials in the `.env` file 
3. Ensure the application is configured to use the database host as `mariadb` instead of `localhost`

Sources: [docker-compose.yml:3-12]()

### Web Server Issues

If the web server is not responding:

1. Verify the Nginx container is running: `docker-compose ps`
2. Check the Nginx logs: `docker-compose logs nginx`
3. Ensure port 8001 is not being used by another application

Sources: [docker-compose.yml:13-21]()

---

# Page: Configuration Options

# Configuration Options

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

</details>



This page documents the various configuration options available in the Personal Management System (PMS). It covers environment variables, configuration loaders, and Docker configuration settings that can be customized to modify the system's behavior, security settings, and integration with external services.

## Overview of Configuration Mechanisms

The Personal Management System uses a multi-layered configuration approach:

```mermaid
flowchart TD
    A[".env File"] --> B["Environment Variables"]
    B --> C["Env Class"]
    B --> D["Config Loaders"]
    C --> E["Application Code"]
    D --> E
    
    subgraph "Config Loaders"
        D1["ConfigLoaderSession"] 
        D2["ConfigLoaderSecurity"]
        D3["ConfigLoaderSystem"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    
    F["services.yaml"] --> D
```

The configuration flow starts with the `.env` file, which defines environment variables. These variables are accessed either directly through the `Env` class or via specialized configuration loaders that provide structured access to related settings. The configuration is then used throughout the application code.

Sources: [.env](), [src/Controller/Core/Env.php](), [src/Controller/Core/ConfigLoaders.php](), [config/services.yaml]()

## Environment Variables

The `.env` file is the primary configuration file for PMS and contains various settings organized into categories:

### Project Behavior Variables

| Variable | Description | Default | Options |
|----------|-------------|---------|---------|
| APP_ENV | Current environment | prod | prod, dev, test |
| APP_DEBUG | Collect/show additional debugging data | false | true, false |
| APP_GUIDE | Turn on/off popups with usage information | true | true, false |
| APP_DEMO | Disable certain functionality for demo version | false | true, false |
| APP_MAINTENANCE | Show information about maintenance | false | true, false |
| APP_SHOW_INFO_BLOCKS | Show/hide information blocks | true | true, false |

### Services Variables

| Variable | Description | Example |
|----------|-------------|---------|
| MAILER_URL | Mailing settings | null://localhost |
| DATABASE_URL | Database connection settings | mysql://root:password@mariadb/pms |

### Modules Based Variables

| Variable | Description | Default |
|----------|-------------|---------|
| UPLOAD_DIR | Name of the upload directory | upload |
| IMAGES_UPLOAD_DIR | Directory for MyImages module | upload/images |
| FILES_UPLOAD_DIR | Directory for MyFiles module | upload/files |
| VIDEOS_UPLOAD_DIR | Directory for MyVideo module | upload/videos |
| MINIATURES_UPLOAD_DIR | Directory for image miniatures | upload/miniatures |
| PUBLIC_ROOT_DIR | Public directory name | public |

### Security Based Variables

| Variable | Description | Default |
|----------|-------------|---------|
| APP_USER_LOGIN_SESSION_LIFETIME | User idle timeout (seconds) | 1800 (30 min) |
| APP_SYSTEM_LOCK_SESSION_LIFETIME | System lock idle timeout (seconds) | 900 (15 min) |
| APP_IPS_ACCESS_RESTRICTION | Restrict access by IP addresses | [] |

### Monitoring and External Services

| Variable | Description | Example |
|----------|-------------|---------|
| APP_EMERGENCY_EMAILS_RECEIVER_EMAIL | Email for emergency notifications | your@email.com |
| APP_DEFAULT_NPL_RECEIVER_EMAILS | Default receiver emails for NPL | ["your@email.com"] |

Sources: [.env:1-40]()

## Configuration Loading System

The system uses specialized configuration loaders to access related groups of settings:

```mermaid
classDiagram
    class AbstractConfigLoader {
        <<abstract>>
    }
    
    class ConfigLoaderSession {
        -systemLockLifetime: string
        -userLoginLifetime: int
        +getSystemLockLifetime(): string
        +getUserLoginLifetime(): int
    }
    
    class ConfigLoaderSecurity {
        -restrictedIps: array
        +getRestrictedIps(): array
        +setRestrictedIps(restrictedIps: array): void
    }
    
    class ConfigLoaderSystem {
        -systemFromEmail: string
        +getSystemFromEmail(): string
        +setSystemFromEmail(systemFromEmail: string): void
    }
    
    class ConfigLoaders {
        -configLoaderSession: ConfigLoaderSession
        -configLoaderSecurity: ConfigLoaderSecurity
        -configLoaderSystem: ConfigLoaderSystem
        +getConfigLoaderSession(): ConfigLoaderSession
        +getConfigLoaderSecurity(): ConfigLoaderSecurity
        +getConfigLoaderSystem(): ConfigLoaderSystem
    }
    
    AbstractConfigLoader <|-- ConfigLoaderSession
    AbstractConfigLoader <|-- ConfigLoaderSecurity
    AbstractConfigLoader <|-- ConfigLoaderSystem
    ConfigLoaders o-- ConfigLoaderSession
    ConfigLoaders o-- ConfigLoaderSecurity
    ConfigLoaders o-- ConfigLoaderSystem
```

These configuration loaders are initialized with values from the `.env` file and provide a structured way to access configuration throughout the application.

Sources: [src/Controller/Core/ConfigLoaders.php:1-62](), [src/Services/ConfigLoaders/ConfigLoaderSession.php](), [src/Services/ConfigLoaders/ConfigLoaderSecurity.php](), [src/Services/ConfigLoaders/ConfigLoaderSystem.php]()

## Direct Environment Variable Access

The `Env` class provides static methods to directly access environment variables:

```php
// Examples of Env class usage
$uploadDir = Env::getUploadDir();               // Gets UPLOAD_DIR from .env
$imagesDir = Env::getImagesUploadDir();         // Gets IMAGES_UPLOAD_DIR from .env
$isGuide = Env::isGuide();                      // Gets APP_GUIDE as boolean
$isDemo = Env::isDemo();                        // Gets APP_DEMO as boolean
$isMaintenance = Env::isMaintenance();          // Gets APP_MAINTENANCE as boolean
$environment = Env::getEnvironment();           // Gets APP_ENV
```

The class includes helper methods to convert string representations of boolean values to actual boolean types and provides access to all environment variables defined in the `.env` file.

Sources: [src/Controller/Core/Env.php:1-172]()

## Session Configuration

The system uses an expirable session mechanism that automatically logs users out after periods of inactivity:

```mermaid
sequenceDiagram
    participant Request
    participant OnKernelRequestListener
    participant ExpirableSessionsService
    participant Session
    
    Request->>OnKernelRequestListener: Request arrives
    OnKernelRequestListener->>ExpirableSessionsService: handleSessionExpiration()
    ExpirableSessionsService->>ExpirableSessionsService: unsetExpiredSessionsKeysLifetimesAndRefreshRemaining()
    ExpirableSessionsService->>ExpirableSessionsService: removeExpiredSessionsKeysFromSession()
    
    alt User login timeout expired
        OnKernelRequestListener->>OnKernelRequestListener: handleLogoutUserOnExpiredLoginSession()
        OnKernelRequestListener->>Session: Logout user
    end
    
    alt System lock timeout expired
        OnKernelRequestListener->>OnKernelRequestListener: handleTurnLockOffOnExpiredUnlockSession()
        OnKernelRequestListener->>Session: Lock system
    end
```

The session configuration is controlled by two main timeout settings:

1. `APP_USER_LOGIN_SESSION_LIFETIME`: Time after which an inactive user is automatically logged out
2. `APP_SYSTEM_LOCK_SESSION_LIFETIME`: Time after which the system lock is reactivated if not used

These settings are loaded from the `.env` file and passed to the `ConfigLoaderSession` service in `services.yaml`.

Sources: [src/Listeners/OnKernelRequestListener.php:216-286](), [src/Services/Session/ExpirableSessionsService.php:1-214](), [config/services.yaml:8-9]()

## Security Configuration

The system includes several security features configured through environment variables:

### IP Access Restriction

You can restrict access to the system to specific IP addresses using the `APP_IPS_ACCESS_RESTRICTION` variable:

```
APP_IPS_ACCESS_RESTRICTION="[\"127.0.0.1\",\"192.168.10.1\"]"
```

The system checks if the client's IP address is in the allowed list before processing requests.

### Session Security

Session security is managed through the session lifetimes described above, which automatically invalidate sessions after periods of inactivity.

Sources: [src/Listeners/OnKernelRequestListener.php:183-208](), [.env:27-29]()

## Docker Environment Configuration

The Personal Management System can be deployed using Docker, which has its own configuration settings:

```mermaid
flowchart TD
    A["docker-compose.yml"] --> B[".env File"]
    A --> C["Docker Services"]
    
    subgraph "Docker Services"
        D["mariadb"]
        E["nginx"]
        F["php-fpm"]
        G["adminer"]
    end
    
    H["docker/php-fpm/Dockerfile"] --> F
    I["docker/php-fpm/php.ini"] --> F
    J["docker/nginx/nginx.conf"] --> E
```

### Docker Compose Configuration

The `docker-compose.yml` file defines four services:

1. **mariadb**: Database server with configuration for database name and root password
2. **nginx**: Web server with port mapping (8001:80) and configuration files
3. **php-fpm**: PHP processor with Dockerfile for extensions and settings
4. **adminer**: Database management interface accessible on port 8081

### PHP Configuration

The PHP configuration in Docker is customized via:

1. `docker/php-fpm/Dockerfile`: Installs PHP extensions (intl, pdo, pdo_mysql, zip, gd, apcu)
2. `docker/php-fpm/php.ini`: Sets PHP memory limit (4G) and enables APCu extension

### Nginx Configuration

The Nginx server is configured in `docker/nginx/nginx.conf` with settings for:

- Maximum upload size (108M)
- Document root (/application/public)
- PHP processing via FastCGI to php-fpm

Sources: [docker-compose.yml:1-35](), [docker/php-fpm/Dockerfile:1-35](), [docker/php-fpm/php.ini:1-6](), [docker/nginx/nginx.conf:1-26]()

## External Services Configuration

The system can integrate with external services, which requires additional configuration:

### Notifier Proxy Logger (NPL)

The Notifier Proxy Logger service is used for sending notifications via email or Discord. It's configured with:

- Default receiver emails (`APP_DEFAULT_NPL_RECEIVER_EMAILS`)
- Base URL, log file path, and logger name (in `services.yaml`)

```yaml
# NPL configuration in services.yaml
App\NotifierProxyLoggerBridge:
    public: true
    arguments:
        $logFilePath: '%kernel.logs_dir%/notifier-proxy-logger-bridge.log'
        $loggerName: 'NotifierProxyLogger'
        $baseUrl: 'http://127.0.0.1:8010/'
```

### PMS-IO Integration

The system can also integrate with an external PMS-IO service:

```yaml
# PMS-IO configuration in services.yaml
App\PmsIo\PmsIoBridge:
    public: true
    arguments:
        $logFilePath: '%kernel.logs_dir%/pms-io-bridge.log'
        $loggerName: 'PmsIoLogger'
        $baseUrl: 'http://127.0.0.1:8001/'
        $login: 'login'
        $password: 'password'
        $secret: 'add-secret-here'
```

Sources: [config/services.yaml:73-91](), [src/Services/External/NotifierProxyLoggerService.php:1-109]()

## First-Time Setup Configuration

For first-time setup, especially in a Docker environment, a script is provided to configure the system:

```bash
# docker-first-run.sh
composer install;               # install all composer packages
composer pms-installer-docker;  # preconfigure system
chmod 777 .env;                 # set .env file permission to let installer setting `done` flag
```

This script installs dependencies, runs the Docker-specific installer, and sets appropriate permissions for the `.env` file.

Sources: [docker-first-run.sh:1-3]()

## Configuration Best Practices

1. **Environment Separation**: Use different `.env` files for different environments (development, production, testing)
2. **Security**: Secure the `.env` file with appropriate permissions and never commit it to version control
3. **Docker Configuration**: For Docker deployments, adjust the Docker service settings in `docker-compose.yml` as needed
4. **Memory Limits**: Adjust PHP memory limits in `docker/php-fpm/php.ini` based on your server's resources
5. **Session Timeouts**: Set appropriate session timeout values based on your security requirements

Sources: [.gitignore:1-46](), [README.md:78-89]()
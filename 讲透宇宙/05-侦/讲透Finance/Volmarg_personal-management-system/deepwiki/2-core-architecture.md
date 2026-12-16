<!-- source: DeepWiki mcp.deepwiki.com · repo Volmarg/personal-management-system · page 2 Core Architecture · fetched 2026-11-12 -->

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


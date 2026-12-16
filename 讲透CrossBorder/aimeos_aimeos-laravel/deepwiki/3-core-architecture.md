<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 3 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [src/Base/Context.php](src/Base/Context.php)
- [src/Base/Support.php](src/Base/Support.php)
- [src/Base/View.php](src/Base/View.php)
- [src/Command/AccountCommand.php](src/Command/AccountCommand.php)
- [tests/Base/ViewTest.php](tests/Base/ViewTest.php)
- [tests/Command/AccountCommandTest.php](tests/Command/AccountCommandTest.php)

</details>



The Aimeos Laravel e-commerce framework is built on a modular, service-oriented architecture designed for flexibility, extensibility, and performance. This document provides a technical overview of the core architectural components that form the foundation of the Aimeos system, how they interact, and their roles within the larger application structure. For information on specific frontend components, see [Frontend Shop](#4), and for admin interface details, see [Admin Interface](#5).

## Core System Overview

Aimeos follows a layered architecture pattern with clear separation between infrastructure, domain, and presentation layers. The core architecture provides the foundational infrastructure that supports all other components of the system.

```mermaid
graph TD
    subgraph "Core Components"
        Context["Context System"]
        View["View System"]
        Config["Configuration System"] 
        I18n["Internationalization"]
        Support["Support Functions"]
    end
    
    subgraph "Infrastructure Layer"
        DB[(Database Manager)]
        FS[(Filesystem Manager)]
        Cache[(Cache Manager)]
        MQ[(Message Queue)]
        Session[(Session Manager)]
        Mail[(Mail Manager)]
    end
    
    subgraph "Interface Layer"
        Frontend["Frontend Shop Controllers"]
        Admin["Admin Controllers"]
        API["API Controllers"]
    end
    
    Context --> DB
    Context --> FS
    Context --> Cache
    Context --> MQ
    Context --> Session
    Context --> Mail
    
    View --> Context
    Config --> Context
    I18n --> Context
    
    Frontend --> Context
    Frontend --> View
    Admin --> Context
    Admin --> View
    API --> Context
    API --> View

    Support --> Context
```

The diagram illustrates how the Context system serves as the central component that connects all parts of the application together, providing access to infrastructure services and core components.

Sources: [src/Base/Context.php](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Context.php), [composer.json](https://github.com/aimeos/aimeos-laravel/blob/master/composer.json)

## The Context System

The Context system is the most critical component of the Aimeos architecture. It serves as a service locator that provides access to all necessary resources and services throughout the application.

```mermaid
classDiagram
    class Context {
        -context: MShopContextIface
        -config: Config
        -i18n: I18n
        -locale: Locale
        -session: Session
        +get(boolean, string): MShopContextIface
        -addDataBaseManager()
        -addFilesystemManager()
        -addCache()
        -addLogger()
        -addMailer()
        -addMessageQueueManager()
        -addSession()
        -addNonce()
        -addPassword()
        -addProcess()
        -addToken()
        -addUserGroups()
    }
    
    class MShopContextIface {
        +setConfig()
        +setLocale()
        +setI18n()
        +setSession()
        +setLogger()
        +setDatabaseManager()
        +setFilesystemManager()
        +setMailer()
        +setMessageQueueManager()
        +setCache()
        +setPassword()
        +setProcess()
        +setEditor()
        +setUser()
        +setGroups()
    }
    
    Context --> MShopContextIface : creates and configures
```

The Context system initializes and manages access to essential services:

1. **Database Manager**: Provides access to the database using DBAL for database abstraction
2. **Filesystem Manager**: Manages file operations using Laravel's filesystem
3. **Cache Manager**: Provides caching functionality
4. **Logger**: Handles logging across the application
5. **Mailer**: Integrates with Laravel's mail system
6. **Message Queue Manager**: Manages asynchronous processing
7. **Session**: Manages user session data
8. **User and Groups**: Manages user authentication and authorization

The most important method in the Context class is `get()`, which returns a fully configured context object with access to all these services. This context object is used throughout the application to maintain state and access resources.

Sources: [src/Base/Context.php:64-108](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Context.php#L64-L108)

### Key Context Components

| Component | Purpose | Laravel Integration |
|-----------|---------|---------------------|
| Database Manager | Handles database connections and queries | Uses Laravel's database connections |
| Filesystem Manager | Manages file operations | Uses Laravel's filesystem |
| Cache | Provides caching for better performance | Can use Laravel's cache drivers |
| Session | Stores user session data | Integrates with Laravel's session |
| Mail | Sends emails | Uses Laravel's mail service |
| Message Queue | Handles asynchronous tasks | Can integrate with Laravel queues |
| User Authentication | Manages user identity | Integrates with Laravel Auth |

Sources: [src/Base/Context.php:111-305](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Context.php#L111-L305)

## The View System

The View system is responsible for rendering templates and providing helper methods for generating output. It integrates with Laravel's Blade template engine but can also use other template engines.

```mermaid
graph TD
    subgraph "View System"
        View["View Service"]
        Helpers["View Helpers"]
        TemplateEngine["Template Engines"]
    end
    
    subgraph "View Helpers"
        Config["config Helper"]
        Translate["translate Helper"]
        Url["url Helper"]
        Param["param Helper"]
        Csrf["csrf Helper"]
        Access["access Helper"]
        Request["request Helper"]
        Response["response Helper"]
        Session["session Helper"]
        Number["number Helper"]
    end
    
    View --> Helpers
    View --> TemplateEngine
    
    TemplateEngine --> Blade["Blade Engine"]
    
    Context["Context System"] --> View
```

The View class provides a `create()` method that returns a configured view object with all necessary helpers. These helpers provide functionality such as:

1. **Access Control**: Controls what features users can access based on their groups
2. **Configuration**: Provides access to configuration values
3. **CSRF Protection**: Generates and validates CSRF tokens
4. **Number Formatting**: Formats numbers according to locale settings
5. **Request/Response Handling**: Provides access to HTTP request and response objects
6. **Session Management**: Provides access to the user session
7. **Translation**: Handles internationalization
8. **URL Generation**: Generates URLs for routes

The View system is designed to be template-engine agnostic, but it includes special integration with Laravel's Blade templating engine.

Sources: [src/Base/View.php:53-82](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/View.php#L53-L82), [src/Base/View.php:84-290](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/View.php#L84-L290)

## Component Interactions and Request Flow

The following diagram illustrates how components interact during a typical request:

```mermaid
sequenceDiagram
    participant User
    participant LaravelRouter as "Laravel Router"
    participant AimeosController as "Aimeos Controller"
    participant ContextService as "Context Service"
    participant ViewService as "View Service"
    participant Domain as "Domain Logic"
    participant Database as "Database"
    
    User->>LaravelRouter: HTTP Request
    LaravelRouter->>AimeosController: Route Request
    
    AimeosController->>ContextService: get Context
    ContextService->>ContextService: Initialize Services
    ContextService-->>AimeosController: Context Object
    
    AimeosController->>ViewService: create View
    ViewService->>ViewService: Add Helpers
    ViewService-->>AimeosController: View Object
    
    AimeosController->>Domain: Process Request
    Domain->>Database: Query/Update
    Database-->>Domain: Results
    Domain-->>AimeosController: Domain Data
    
    AimeosController->>ViewService: Render Response
    ViewService-->>AimeosController: HTML/JSON
    AimeosController-->>User: HTTP Response
```

This sequence illustrates the crucial role of the Context and View systems in handling requests. The Context service provides access to infrastructure resources like the database, while the View service handles rendering the response.

Sources: [src/Base/Context.php](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Context.php), [src/Base/View.php](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/View.php)

## Service Provider and Integration with Laravel

Aimeos integrates with Laravel through the `ShopServiceProvider`, which bootstraps the Aimeos services within the Laravel application:

```mermaid
flowchart TD
    LaravelBoot["Laravel Application Boot"]
    ShopServiceProvider["ShopServiceProvider Registration"]
    RegisterServices["Register Aimeos Services"]
    RegisterRoutes["Register Routes"]
    RegisterCommands["Register Commands"]
    RegisterMiddleware["Register Middleware"]
    
    subgraph "Service Registration"
        AimeosService["Aimeos Service"]
        ContextService["Context Service"]
        ViewService["View Service"]
        I18nService["I18n Service"]
        LocaleService["Locale Service"]
        SupportService["Support Service"]
    end
    
    LaravelBoot --> ShopServiceProvider
    ShopServiceProvider --> RegisterServices
    ShopServiceProvider --> RegisterRoutes
    ShopServiceProvider --> RegisterCommands
    ShopServiceProvider --> RegisterMiddleware
    
    RegisterServices --> AimeosService
    RegisterServices --> ContextService
    RegisterServices --> ViewService
    RegisterServices --> I18nService
    RegisterServices --> LocaleService
    RegisterServices --> SupportService
```

The `ShopServiceProvider` is specified in the `composer.json` file under the "laravel.providers" key, which ensures that Laravel registers it automatically.

Sources: [composer.json:53-58](https://github.com/aimeos/aimeos-laravel/blob/master/composer.json#L53-L58)

## System Startup and Bootstrapping Process

When a request comes in, Aimeos follows this bootstrapping process:

1. The Laravel framework initializes
2. The `ShopServiceProvider` is registered (specified in `composer.json`)
3. The provider registers Aimeos services, routes, and commands
4. The appropriate controller handles the request
5. The controller gets a configured Context object from the Context service
6. The controller gets a View object from the View service
7. The controller processes the request using domain logic
8. The View renders the response, which is returned to the user

This process ensures that all necessary services are available and properly configured before any business logic is executed.

Sources: [composer.json](https://github.com/aimeos/aimeos-laravel/blob/master/composer.json), [README.md:287-304](https://github.com/aimeos/aimeos-laravel/blob/master/README.md#L287-L304)

## Authentication and Authorization

Aimeos integrates with Laravel's authentication system and extends it with group-based authorization:

```mermaid
graph TD
    subgraph "Authentication"
        LaravelAuth["Laravel Auth"]
        LaravelGuards["Laravel Guards"]
        UserModel["User Model"]
    end
    
    subgraph "Authorization"
        GateDefine["Gate Definition"]
        SupportClass["Support Class"]
        UserGroups["User Groups"]
    end
    
    LaravelAuth --> LaravelGuards
    LaravelGuards --> UserModel
    
    GateDefine --> SupportClass
    SupportClass --> UserGroups
    
    ContextSystem["Context System"] --> LaravelAuth
    ContextSystem --> UserGroups
```

Authorization is handled through Laravel's Gate facade, which is configured in the `AppServiceProvider` as shown in the README. The `Support` class provides the `checkUserGroup()` method that verifies if a user belongs to specific groups.

Sources: [src/Base/Support.php:49-86](https://github.com/aimeos/aimeos-laravel/blob/master/src/Base/Support.php#L49-L86), [README.md:287-304](https://github.com/aimeos/aimeos-laravel/blob/master/README.md#L287-L304)

## Command Line Interface

Aimeos provides several Artisan commands for administrative tasks:

```mermaid
graph TD
    subgraph "Command Line Interface"
        ArtisanCLI["Artisan CLI"]
        SetupCommand["Setup Command"]
        AccountCommand["Account Command"]
        JobsCommand["Jobs Command"]
        ClearCommand["Clear Command"]
    end
    
    ArtisanCLI --> SetupCommand
    ArtisanCLI --> AccountCommand
    ArtisanCLI --> JobsCommand
    ArtisanCLI --> ClearCommand
    
    subgraph "Core Architecture"
        Context["Context System"]
    end
    
    AccountCommand --> Context
    SetupCommand --> Context
    JobsCommand --> Context
    ClearCommand --> Context
```

The `AccountCommand` allows administrators to create user accounts with different permission levels (super user, admin, editor). All commands use the Context system to access resources and services.

Sources: [src/Command/AccountCommand.php](https://github.com/aimeos/aimeos-laravel/blob/master/src/Command/AccountCommand.php), [tests/Command/AccountCommandTest.php](https://github.com/aimeos/aimeos-laravel/blob/master/tests/Command/AccountCommandTest.php)

## Summary

The Aimeos core architecture consists of several interconnected components:

1. **Context System**: Provides access to all infrastructure services
2. **View System**: Handles rendering and provides view helpers
3. **Configuration System**: Manages application settings
4. **Internationalization**: Handles translations and localization
5. **Support Functions**: Provides utility functions and services

These components form the foundation of the Aimeos Laravel e-commerce framework, providing a solid infrastructure for building flexible and powerful e-commerce applications. The modular design allows for extension and customization while maintaining a clear separation of concerns.

For more detailed information on specific components, refer to [Context System](#3.1), [View System](#3.2), [Configuration System](#3.3), and [Internationalization](#3.4).

---


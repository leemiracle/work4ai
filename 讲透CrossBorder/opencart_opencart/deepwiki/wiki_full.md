# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [upload/admin/controller/startup/error.php](upload/admin/controller/startup/error.php)
- [upload/admin/index.php](upload/admin/index.php)
- [upload/admin/view/javascript/index.js](upload/admin/view/javascript/index.js)
- [upload/assets/framework/input/switch.js](upload/assets/framework/input/switch.js)
- [upload/catalog/controller/event/debug.php](upload/catalog/controller/event/debug.php)
- [upload/catalog/controller/event/translation.php](upload/catalog/controller/event/translation.php)
- [upload/catalog/controller/startup/error.php](upload/catalog/controller/startup/error.php)
- [upload/catalog/view/javascript/account/register.js](upload/catalog/view/javascript/account/register.js)
- [upload/catalog/view/javascript/common/currency.js](upload/catalog/view/javascript/common/currency.js)
- [upload/catalog/view/javascript/common/footer.js](upload/catalog/view/javascript/common/footer.js)
- [upload/catalog/view/javascript/common/header.js](upload/catalog/view/javascript/common/header.js)
- [upload/catalog/view/javascript/common/language.js](upload/catalog/view/javascript/common/language.js)
- [upload/catalog/view/javascript/common/menu.js](upload/catalog/view/javascript/common/menu.js)
- [upload/catalog/view/javascript/common/search.js](upload/catalog/view/javascript/common/search.js)
- [upload/catalog/view/javascript/index.js](upload/catalog/view/javascript/index.js)
- [upload/index.html](upload/index.html)
- [upload/index.php](upload/index.php)
- [upload/system/config/admin.php](upload/system/config/admin.php)
- [upload/system/config/catalog.php](upload/system/config/catalog.php)
- [upload/system/config/default.php](upload/system/config/default.php)
- [upload/system/config/install.php](upload/system/config/install.php)
- [upload/system/engine/action.php](upload/system/engine/action.php)
- [upload/system/engine/controller.php](upload/system/engine/controller.php)
- [upload/system/engine/event.php](upload/system/engine/event.php)
- [upload/system/engine/factory.php](upload/system/engine/factory.php)
- [upload/system/engine/loader.php](upload/system/engine/loader.php)
- [upload/system/engine/model.php](upload/system/engine/model.php)
- [upload/system/engine/proxy.php](upload/system/engine/proxy.php)
- [upload/system/engine/registry.php](upload/system/engine/registry.php)
- [upload/system/framework.php](upload/system/framework.php)
- [upload/system/library/request.php](upload/system/library/request.php)
- [upload/system/library/session.php](upload/system/library/session.php)
- [upload/system/startup.php](upload/system/startup.php)

</details>





OpenCart is an open-source e-commerce platform written in PHP that enables merchants to set up online stores and manage products, customers, and orders. This document provides a high-level overview of the OpenCart architecture, core components, and how they work together to form a complete e-commerce system.

This page focuses on the fundamental architecture and core systems that power OpenCart. For more detailed information about specific subsystems, refer to the corresponding wiki pages such as Core Framework, Subscription System, Order Management, or Extension System.

## Architecture Overview

OpenCart follows a Model-View-Controller (MVC) architecture combined with several design patterns to create a modular, extensible system. At the core of OpenCart is the Registry pattern, implemented in `Opencart\System\Engine\Registry`, which acts as a central container that provides access to all services throughout the application.

### System Organization Diagram

```mermaid
flowchart TB
    subgraph "Core Architecture"
        Registry["Registry<br>(Opencart\System\Engine\Registry)"]
        Config["Config<br>(Opencart\System\Engine\Config)"]
        DB["DB<br>(Opencart\System\Library\DB)"]
        Event["Event<br>(Opencart\System\Engine\Event)"]
        Session["Session<br>(Opencart\System\Library\Session)"]
        Loader["Loader<br>(Opencart\System\Engine\Loader)"]
        Action["Action<br>(Opencart\System\Engine\Action)"]
    end

    Registry --> Config
    Registry --> DB
    Registry --> Event
    Registry --> Session
    Registry --> Loader
    Registry --> Action

    subgraph "Application Logic"
        Controller["Controllers<br>(Opencart\System\Engine\Controller)"]
        Model["Models<br>(Opencart\System\Engine\Model)"]
        View["Views<br>(Twig Templates)"]
        Library["Libraries<br>(Opencart\System\Library)"]
    end

    Loader --> Controller
    Loader --> Model
    Loader --> View
    Loader --> Library

    subgraph "Application Contexts"
        Catalog["Catalog Context<br>(upload/index.php)"]
        Admin["Admin Context<br>(upload/admin/index.php)"]
        Install["Install Context<br>(upload/install/index.php)"]
    end

    Catalog --> Registry
    Admin --> Registry
    Install --> Registry
```

Sources: [upload/system/framework.php:13-16](), [upload/system/engine/registry.php:15-107](), [upload/system/engine/loader.php:17-30](), [upload/index.php:18-22](), [upload/admin/index.php:16-20]()

OpenCart has three primary application contexts:
1. **Catalog**: The customer-facing storefront (entry: `upload/index.php`).
2. **Admin**: The merchant-facing management interface (entry: `upload/admin/index.php`).
3. **Install**: The setup and upgrade wizard (entry: `upload/install/index.php`).

All contexts share the same core framework logic defined in `upload/system/framework.php`.

## Core Components

### Registry

The `Registry` serves as the central container for all objects, implementing a service locator pattern. It allows components to access shared resources without tight coupling. Most classes in the system receive the `Registry` instance via their constructor.

Sources: [upload/system/engine/registry.php:15-107](), [upload/system/engine/loader.php:28-30]()

### Framework Initialization Lifecycle

When OpenCart starts, it follows a specific sequence to initialize the system, primarily driven by `upload/system/framework.php`.

```mermaid
sequenceDiagram
    participant EP as Entry Point (index.php)
    participant SF as system/framework.php
    participant Reg as Registry
    participant Conf as Config
    participant Event as Event
    participant Load as Loader
    participant Action as Action

    EP->>SF: require_once(DIR_SYSTEM . 'framework.php')
    SF->>Reg: new Registry()
    SF->>Conf: new Config()
    SF->>Reg: set('config', $config)
    SF->>Event: new Event($registry)
    SF->>Reg: set('event', $event)
    SF->>Load: new Loader($registry)
    SF->>Reg: set('load', $loader)
    SF->>SF: Load Pre-Actions (startup/*)
    SF->>Action: new Action($route)
    SF->>Action: execute($registry)
```

Sources: [upload/system/framework.php:13-80](), [upload/system/framework.php:171-191](), [upload/system/framework.php:223-245]()

### Request Processing Flow

OpenCart's request handling flow follows a front controller pattern. The `Action` class parses a route (e.g., `checkout/cart`) into a controller file path and a method name.

1.  **Bootstrap**: Entry point initializes constants and includes `startup.php` and `framework.php`.
    *   `upload/index.php:17-20` for Catalog.
    *   `upload/admin/index.php:16-20` for Admin.
2.  **Pre-Actions**: The system executes "Pre-Actions" defined in configuration (e.g., `startup/login`, `startup/permission`). If a pre-action returns an `Action` object, the main route is overridden.
    *   Pre-actions are configured in `action_pre_action` in `upload/system/config/catalog.php:24-41` and `upload/system/config/admin.php:27-41`.
    *   The execution loop is in `upload/system/framework.php:171-191`.
3.  **Routing**: The `route` parameter is retrieved from `$this->request->get['route']`. If missing, the `action_default` from config is used.
    *   Route determination is handled in `upload/system/framework.php:194-203`.
4.  **Dispatching**: The `Action::execute()` method instantiates the controller and calls the requested method.
    *   The `Action` class is defined in `upload/system/engine/action.php:19-101`.
    *   The dispatch loop is in `upload/system/framework.php:223-245`.
5.  **Output**: The controller sets the response via `$this->response->setOutput()`.

Sources: [upload/system/framework.php:171-245](), [upload/system/engine/action.php:40-52](), [upload/system/engine/action.php:71-100](), [upload/index.php:17-20](), [upload/admin/index.php:16-20](), [upload/system/config/catalog.php:24-41](), [upload/system/config/admin.php:27-41]()

## MVC Implementation

OpenCart strictly implements MVC through the `Loader` class (`$this->load`).

### Controllers
Controllers handle user input and orchestration. They extend `Opencart\System\Engine\Controller`.
- **Location**: `upload/catalog/controller/` or `upload/admin/controller/`.
- **Loading**: Use `$this->load->controller($route, $args)`. The `Loader::controller()` method handles instantiation and event triggering [upload/system/engine/loader.php:69-122]().

Sources: [upload/system/engine/controller.php:17-20](), [upload/system/engine/loader.php:69-122]()

### Models
Models encapsulate business logic and database queries. They extend `Opencart\System\Engine\Model`.
- **Location**: `upload/catalog/model/` or `upload/admin/model/`.
- **Loading**: Use `$this->load->model($route)`. This creates a proxy object accessible via `$this->model_folder_file`. The `Loader::model()` method handles the instantiation and proxy creation [upload/system/engine/loader.php:131-161]().

Sources: [upload/system/engine/model.php:15-18](), [upload/system/engine/loader.php:131-161]()

### Views
Views are rendered using the Twig template engine.
- **Loading**: Use `$this->load->view($route, $data)`. The `Loader::view()` method handles template rendering and event triggering [upload/system/engine/loader.php:174-194]().
- **Events**: The `view/*/before` event allows themes to override template paths.

Sources: [upload/system/engine/loader.php:174-194](), [upload/system/library/template.php:1-50]()

## Key Technologies and Libraries

| Component | Implementation Class | Purpose |
| :--- | :--- | :--- |
| **Database** | `Opencart\System\Library\DB` | Abstraction layer for MySQLi, PDO, or PostgreSql. Configured via `db_option` in `config.php` or `default.php`. |
| **Session** | `Opencart\System\Library\Session` | Manages session state via DB or Files. Configured via `session_engine` in `config.php` or `default.php`. |
| **Cache** | `Opencart\System\Library\Cache` | Key-value storage for performance (File, Redis, Memcached). Configured via `cache_engine` in `config.php` or `default.php`. |
| **Template** | `Opencart\System\Library\Template` | Wrapper for the Twig template engine. Configured via `template_engine` in `config.php` or `default.php`. |
| **Mail** | `Opencart\System\Library\Mail` | Adaptor-based mail sending (Mail, SMTP). Configured via `mail_engine` in `config.php` or `default.php`. |
| **Request** | `Opencart\System\Library\Request` | Sanitized access to `$_GET`, `$_POST`, `$_COOKIE`, `$_FILES`, and `$_SERVER`. |

Sources: [upload/system/library/db.php:15-20](), [upload/system/library/session.php:15-20](), [upload/system/library/cache.php:15-20](), [upload/system/library/template.php:15-20](), [upload/system/library/mail.php:17-29](), [upload/system/library/request.php:15-25](), [upload/system/config/default.php:13-22](), [upload/system/config/default.php:44-51](), [upload/system/config/default.php:39-40](), [upload/system/config/default.php:54-55](), [upload/system/config/default.php:25-26]()

## Event System

OpenCart features a powerful event system that allows developers to hook into the execution flow without modifying core files. Triggers are defined in the application configuration files.

-   **Trigger Points**: `controller/*/before`, `model/*/after`, `view/*/before`, etc.
-   **Registration**: Events can be registered in the `action_event` array within the application's configuration files (e.g., `upload/system/config/catalog.php:44-61`, `upload/system/config/admin.php:47-66`). The `Event` class (`Opencart\System\Engine\Event`) manages event registration and triggering [upload/system/engine/event.php:1-110]().

Sources: [upload/system/engine/event.php:1-110](), [upload/system/config/catalog.php:44-61](), [upload/system/config/admin.php:47-66]()

## Directory Structure

```text
upload/
├── admin/            # Admin application context (entry: upload/admin/index.php)
├── catalog/          # Storefront application context (entry: upload/index.php)
├── extension/        # Extension code (Modules, Payments, Shipping)
├── image/            # Product images and cached resized assets
├── install/          # Installation application context (entry: upload/install/index.php)
└── system/           # Core Framework
    ├── config/       # Environment and application settings (e.g., default.php, catalog.php, admin.php)
    ├── engine/       # Core MVC base classes (Registry, Loader, Action, Controller, Model, Event)
    ├── helper/       # General helper functions (oc_token, oc_strlen)
    ├── library/      # System libraries (DB, Session, Cache, Request, Response, Template, Mail)
    └── storage/      # Logs, cache, and session files (outside web root in production)
```

Sources: [upload/index.php:13-22](), [upload/system/framework.php:4-6](), [upload/system/startup.php:54-61](), [upload/admin/index.php:10-14](), [upload/system/config/default.php](), [upload/system/config/catalog.php](), [upload/system/config/admin.php](), [upload/system/engine/registry.php](), [upload/system/engine/loader.php](), [upload/system/engine/action.php](), [upload/system/engine/controller.php](), [upload/system/engine/model.php](), [upload/system/engine/event.php](), [upload/system/library/db.php](), [upload/system/library/session.php](), [upload/system/library/cache.php](), [upload/system/library/request.php](), [upload/system/library/response.php](), [upload/system/library/template.php](), [upload/system/library/mail.php]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/startup/application.php](upload/admin/controller/startup/application.php)
- [upload/admin/controller/startup/error.php](upload/admin/controller/startup/error.php)
- [upload/admin/controller/startup/language.php](upload/admin/controller/startup/language.php)
- [upload/admin/controller/startup/setting.php](upload/admin/controller/startup/setting.php)
- [upload/admin/index.php](upload/admin/index.php)
- [upload/catalog/controller/event/debug.php](upload/catalog/controller/event/debug.php)
- [upload/catalog/controller/event/translation.php](upload/catalog/controller/event/translation.php)
- [upload/catalog/controller/startup/application.php](upload/catalog/controller/startup/application.php)
- [upload/catalog/controller/startup/currency.php](upload/catalog/controller/startup/currency.php)
- [upload/catalog/controller/startup/error.php](upload/catalog/controller/startup/error.php)
- [upload/catalog/controller/startup/language.php](upload/catalog/controller/startup/language.php)
- [upload/catalog/controller/startup/setting.php](upload/catalog/controller/startup/setting.php)
- [upload/catalog/controller/startup/tax.php](upload/catalog/controller/startup/tax.php)
- [upload/index.php](upload/index.php)
- [upload/system/config/admin.php](upload/system/config/admin.php)
- [upload/system/config/catalog.php](upload/system/config/catalog.php)
- [upload/system/config/default.php](upload/system/config/default.php)
- [upload/system/config/install.php](upload/system/config/install.php)
- [upload/system/engine/action.php](upload/system/engine/action.php)
- [upload/system/engine/controller.php](upload/system/engine/controller.php)
- [upload/system/engine/event.php](upload/system/engine/event.php)
- [upload/system/engine/factory.php](upload/system/engine/factory.php)
- [upload/system/engine/loader.php](upload/system/engine/loader.php)
- [upload/system/engine/model.php](upload/system/engine/model.php)
- [upload/system/engine/proxy.php](upload/system/engine/proxy.php)
- [upload/system/engine/registry.php](upload/system/engine/registry.php)
- [upload/system/framework.php](upload/system/framework.php)
- [upload/system/library/language.php](upload/system/library/language.php)
- [upload/system/library/log.php](upload/system/library/log.php)
- [upload/system/library/request.php](upload/system/library/request.php)
- [upload/system/library/response.php](upload/system/library/response.php)
- [upload/system/library/session.php](upload/system/library/session.php)
- [upload/system/startup.php](upload/system/startup.php)

</details>



The OpenCart Core Framework is the foundation of the entire e-commerce platform, providing the underlying architecture and essential components that power all functionality in both the admin panel and storefront. It implements a modified MVC (Model-View-Controller) pattern with a centralized Registry system for dependency management and an Event system for extensibility.

This document covers the framework's architecture, core components, request processing flow, and how these elements work together.

## Architecture Overview

OpenCart's core framework uses several design patterns and architectural components working together to provide a flexible and extensible system.

Title: Core Framework Architecture
```mermaid
flowchart TD
    subgraph "Core Framework Components"
        Registry["Registry\n(Central Object Container)"]
        Loader["Loader\n(Resource Loading)"]
        Factory["Factory\n(Object Creation)"]
        Config["Config\n(Settings Management)"]
        Event["Event System\n(Extension Points)"]
        Action["Action\n(Request Routing)"]
    end

    subgraph "Base Classes"
        Controller["Controller Base Class"]
        Model["Model Base Class"]
        Proxy["Proxy\n(Model Method Wrapping)"]
    end

    subgraph "Request Processing"
        Request["Request\n(HTTP Data)"]
        Response["Response\n(Output Generation)"]
        Dispatch["Dispatch\n(Route Execution)"]
    end

    Registry --> Loader
    Registry --> Factory
    Registry --> Config
    Registry --> Event
    Registry ---> Controller
    Registry ---> Model
    
    Factory --> Controller
    Factory --> Model
    
    Loader --> Proxy
    
    Action --> Dispatch
    Dispatch --> Controller
    
    Event --> Action
    
    Request --> Dispatch
    Dispatch --> Response
```
Sources: [upload/system/framework.php:13-282](), [upload/system/engine/registry.php:1-107](), [upload/system/engine/loader.php:1-274](), [upload/system/engine/action.php:1-101](), [upload/system/engine/event.php:1-109]()

### Registry Pattern Implementation

The Registry pattern is at the heart of OpenCart's framework, serving as a central container for all service objects. It provides a convenient way to store and access shared objects throughout the application lifecycle.

Title: Registry and Base Classes
```mermaid
classDiagram
    class Registry {
        -data: array
        +get(key: string): object
        +set(key: string, value: object): void
        +has(key: string): bool
        +unset(key: string): void
    }
    
    class Controller {
        #registry: Registry
        +__construct(registry: Registry)
        +__get(key: string): object
        +__set(key: string, value: object): void
    }
    
    class Model {
        #registry: Registry
        +__construct(registry: Registry)
        +__get(key: string): object
        +__set(key: string, value: object): void
        +__isset(key: string): bool
    }
    
    Registry <-- Controller : uses
    Registry <-- Model : uses
```
Sources: [upload/system/engine/registry.php:15-106](), [upload/system/engine/controller.php:17-58](), [upload/system/engine/model.php:21-75]()

## Core Components

### Registry
The `Registry` class implements a simple key-value store to maintain references to shared objects. All major components (controllers, models, etc.) receive a `Registry` instance that allows them to access other components without tightly coupling dependencies.
Sources: [upload/system/engine/registry.php:15-106]()

### Loader
The `Loader` class is responsible for loading resources like controllers, models, views, languages, and configuration files. It uses the `Factory` to instantiate the required objects and manages their lifecycle. For details on how the loader handles requests, see [Request Processing Flow](#2.1).
Sources: [upload/system/engine/loader.php:17-274]()

### Action
The `Action` class represents a controller route that can be executed. It parses a route string into controller and method components and handles execution by fetching the controller from the `Factory` and calling the method.
Sources: [upload/system/engine/action.php:19-101]()

### Event System
The `Event` system enables extension developers to hook into various points of execution without modifying core files. It implements an observer pattern where code can register to be notified when specific events occur, such as `controller/*/before` or `model/*/after`. For details, see [Event System](#2.4).
Sources: [upload/system/engine/event.php:17-109](), [upload/system/config/catalog.php:44-61]()

### Factory
The `Factory` class is responsible for instantiating controllers, models, and libraries. It dynamically creates class names based on routes and the current application context (e.g., `Opencart\Catalog\Controller\Common\Header`).
Sources: [upload/system/engine/factory.php:15-95]()

### Proxy
The `Proxy` class creates a wrapper around model methods that injects event handling. This allows the `Loader` to wrap model objects so that every method call triggers "before" and "after" events.
Sources: [upload/system/engine/proxy.php:19-94](), [upload/system/engine/loader.php:151-161]()

## Framework Lifecycle

### Entry Points and Startup
OpenCart has separate entry points for the catalog (storefront) and admin interfaces. Both initialize the environment via `startup.php` and then boot the framework via `framework.php`.
- `upload/index.php`: Catalog entry point [upload/index.php:1-21]()
- `upload/admin/index.php`: Admin entry point [upload/admin/index.php:1-20]()
- `upload/system/startup.php`: Environment setup (error reporting, autoloader, basic helpers) [upload/system/startup.php:1-61]()

### Framework Initialization
The `framework.php` file handles the bootstrapping of the `Registry`, `Config`, `Event`, `Loader`, `Request`, `Response`, and `Session` objects. It also executes "Pre Actions" defined in the configuration before dispatching the main route. For details on session initialization, see [Session Management](#2.2).
Sources: [upload/system/framework.php:1-282]()

### Configuration
OpenCart uses a hierarchical configuration system. The `Config` object loads default settings and then application-specific settings (catalog or admin).
- `upload/system/config/catalog.php`: Defines catalog pre-actions and default events [upload/system/config/catalog.php:1-61]()
- `upload/system/config/admin.php`: Defines admin pre-actions and default events [upload/system/config/admin.php:1-66]()
- `upload/system/config/default.php`: Defines default system settings [upload/system/config/default.php:1-111]()

## Child Pages
- [Request Processing Flow](#2.1) — Detail how requests are handled from entry point through the framework bootstrap, pre-actions, controller dispatch, and response output.
- [Session Management](#2.2) — Document the session handling system with different storage methods, the Customer and User session libraries, and how sessions are initialized.
- [System Libraries and Helpers](#2.3) — Document the core system libraries (DB, Cache, Image, Template, URL) and helper functions.
- [Event System](#2.4) — Explain the publisher-subscriber event system and how extensions use events to modify core behavior.

---

# Page: Request Processing Flow

# Request Processing Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/startup/error.php](upload/admin/controller/startup/error.php)
- [upload/admin/controller/startup/session.php](upload/admin/controller/startup/session.php)
- [upload/admin/controller/startup/startup.php](upload/admin/controller/startup/startup.php)
- [upload/admin/index.php](upload/admin/index.php)
- [upload/catalog/controller/common/cookie.php](upload/catalog/controller/common/cookie.php)
- [upload/catalog/controller/common/currency.php](upload/catalog/controller/common/currency.php)
- [upload/catalog/controller/common/language.php](upload/catalog/controller/common/language.php)
- [upload/catalog/controller/event/debug.php](upload/catalog/controller/event/debug.php)
- [upload/catalog/controller/event/translation.php](upload/catalog/controller/event/translation.php)
- [upload/catalog/controller/startup/error.php](upload/catalog/controller/startup/error.php)
- [upload/catalog/controller/startup/marketing.php](upload/catalog/controller/startup/marketing.php)
- [upload/catalog/controller/startup/session.php](upload/catalog/controller/startup/session.php)
- [upload/catalog/controller/startup/startup.php](upload/catalog/controller/startup/startup.php)
- [upload/catalog/language/en-gb/common/cookie.php](upload/catalog/language/en-gb/common/cookie.php)
- [upload/index.php](upload/index.php)
- [upload/system/config/admin.php](upload/system/config/admin.php)
- [upload/system/config/catalog.php](upload/system/config/catalog.php)
- [upload/system/config/default.php](upload/system/config/default.php)
- [upload/system/config/install.php](upload/system/config/install.php)
- [upload/system/engine/action.php](upload/system/engine/action.php)
- [upload/system/engine/controller.php](upload/system/engine/controller.php)
- [upload/system/engine/event.php](upload/system/engine/event.php)
- [upload/system/engine/factory.php](upload/system/engine/factory.php)
- [upload/system/engine/loader.php](upload/system/engine/loader.php)
- [upload/system/engine/model.php](upload/system/engine/model.php)
- [upload/system/engine/proxy.php](upload/system/engine/proxy.php)
- [upload/system/engine/registry.php](upload/system/engine/registry.php)
- [upload/system/framework.php](upload/system/framework.php)
- [upload/system/library/request.php](upload/system/library/request.php)
- [upload/system/library/session.php](upload/system/library/session.php)
- [upload/system/startup.php](upload/system/startup.php)

</details>



## Purpose

This document details how HTTP requests are processed in OpenCart from the initial entry point to the final response generation. It covers the complete lifecycle of a request as it moves through the framework, including initialization, routing, controller execution, and response handling.

This page focuses specifically on the request processing mechanisms. For information about session management, see [Session Management](2.2).

## Overview

The OpenCart request processing flow follows a front controller pattern where all requests are channeled through a single entry point before being routed to the appropriate controller. This centralized approach enables consistent request handling, security enforcement, and event triggering across the application.

### High-Level Flow Diagram
```mermaid
flowchart TD
    A["HTTP Request"] --> B["Entry Point\n(index.php)"]
    B --> C["System Startup\n(startup.php)"]
    C --> D["Framework Initialization\n(framework.php)"]
    D --> E["Pre-Actions\n(action_pre_action)"]
    E --> F["Route Determination\n(action_default)"]
    F --> G["Controller Execution\n(Action::execute)"]
    G --> H["Response Generation\n(Response::output)"]
    H --> I["HTTP Response"]
```

Sources: [upload/index.php:1-22](), [upload/admin/index.php:1-21](), [upload/system/framework.php:1-282]()

## Entry Points and Framework Initialization

All requests to OpenCart are processed through one of two main entry points:
- `upload/index.php` - Handles frontend (catalog) requests. [upload/index.php:1-22]()
- `upload/admin/index.php` - Handles admin panel requests. [upload/admin/index.php:1-21]()

Both entry points follow the same initialization sequence:

1. **Define Version**: Sets the `VERSION` constant. [upload/index.php:3-3]()
2. **Load Configuration**: Requires `config.php` to define directory constants (`DIR_APPLICATION`, `DIR_SYSTEM`, etc.). [upload/index.php:6-8]()
3. **Startup**: Includes `system/startup.php` which sets up the environment, autoloader, and base helpers. [upload/index.php:17-17]()
4. **Framework**: Includes `system/framework.php` to initialize the Registry and core libraries. [upload/index.php:20-20]()

The startup script (`startup.php`) initializes the environment by setting up error reporting, PHP settings, and the OpenCart Autoloader. [upload/system/startup.php:1-61]()

### Framework Bootstrapping Logic
```mermaid
flowchart TD
    framework["framework.php"] --> autoloader["Autoloader::register"]
    framework --> registry["Registry Object"]
    registry --> config["Config::load('default')"]
    config --> logging["Log Object"]
    logging --> errorHandlers["set_error_handler"]
    errorHandlers --> events["Event Object"]
    events --> core["Core Services"]
    
    subgraph "Registry Initialization"
        core --> factory["Factory"]
        core --> loader["Loader (load)"]
        core --> request["Request"]
        core --> response["Response"]
        core --> db["DB (db_autostart)"]
        core --> session["Session (session_autostart)"]
    end
```

Sources: [upload/system/startup.php:54-61](), [upload/system/framework.php:1-159]()

## Registry Pattern

OpenCart uses a registry pattern (`Opencart\System\Engine\Registry`) to store and access shared objects throughout the application. This central object container provides access to all major components of the system.

### Key Registry Components

| Component | Description | Class |
| :--- | :--- | :--- |
| `autoloader` | Class autoloader | `Opencart\System\Engine\Autoloader` |
| `config` | Configuration settings | `Opencart\System\Engine\Config` |
| `log` | Logging utility | `Opencart\System\Library\Log` |
| `event` | Event management | `Opencart\System\Engine\Event` |
| `factory` | Object factory for controllers, models, libraries | `Opencart\System\Engine\Factory` |
| `load` | Component loader | `Opencart\System\Engine\Loader` |
| `request` | HTTP request data | `Opencart\System\Library\Request` |
| `response` | HTTP response handler | `Opencart\System\Library\Response` |
| `db` | Database abstraction | `Opencart\System\Library\DB` |
| `session` | Session management | `Opencart\System\Library\Session` |
| `cache` | Caching mechanism | `Opencart\System\Library\Cache` |
| `template` | Template engine | `Opencart\System\Library\Template` |
| `language` | Language translation | `Opencart\System\Library\Language` |
| `url` | URL generation | `Opencart\System\Library\Url` |
| `document` | Document management (title, scripts, styles) | `Opencart\System\Library\Document` |

Sources: [upload/system/framework.php:13-162]()

## Request Capture and Processing

The request processing begins by creating a `Request` object (`Opencart\System\Library\Request`) that stores sanitized HTTP request data (GET, POST, COOKIE, FILES, SERVER). [upload/system/framework.php:83-84]()

In `framework.php`, the route is normalized to replace pipe characters (`|`) with dots (`.`) for compatibility. [upload/system/framework.php:87-90]()

Sources: [upload/system/library/request.php:1-125](), [upload/system/framework.php:82-90]()

## Pre-Actions Execution

Before processing the main controller, OpenCart runs a series of "pre-action" controllers defined in the application configuration (e.g., `catalog.php` or `admin.php`). These perform tasks like loading settings, initializing sessions, and handling maintenance mode. [upload/system/framework.php:170-191]()

### Catalog Pre-Actions
The `catalog.php` configuration defines the following pre-actions for the frontend:
1. `startup/setting`
2. `startup/language`
3. `startup/seo_url`
4. `startup/session`
5. `startup/customer`
6. `startup/currency`
7. `startup/tax`
8. `startup/application`
9. `startup/extension`
10. `startup/startup` (This specific startup controller loads additional startup actions from the database [upload/catalog/controller/startup/startup.php:16-24]())
11. `startup/marketing`
12. `startup/error`
13. `startup/event`
14. `startup/api`
15. `startup/maintenance`
16. `startup/authorize`

Each pre-action is instantiated as an `Opencart\System\Engine\Action` object and executed. If a pre-action returns another `Action` object, it overrides the default route and becomes the main action to be dispatched. If it returns an `Exception`, the `action_error` is dispatched. [upload/system/framework.php:171-191]()

Sources: [upload/system/config/catalog.php:24-41](), [upload/system/framework.php:171-180](), [upload/catalog/controller/startup/startup.php:16-24]()

## Route Determination and Action Dispatch

After pre-actions, the system determines the main route. If no route is provided in `$_GET['route']`, the `action_default` from the configuration is used (e.g., `common/home` for catalog [upload/system/config/default.php:109-109]() or `common/dashboard` for admin [upload/system/config/admin.php:44-44]()). [upload/system/framework.php:194-198]()

### The Action Class
The `Opencart\System\Engine\Action` class represents a route and its corresponding controller/method. [upload/system/engine/action.php:19-101]()
- Its constructor parses routes like `account/login.index` into controller `account/login` and method `index`. [upload/system/engine/action.php:43-51]()
- The `execute()` method is responsible for instantiating the controller using the `factory` from the `Registry` and calling the specified method. [upload/system/engine/action.php:71-100]()

### The Dispatch Loop
The framework executes actions in a `while` loop. If a controller's `execute()` method returns another `Opencart\System\Engine\Action` object, the loop continues, effectively "forwarding" the request to the new action. If an `Exception` is returned, the `action_error` is dispatched. This allows for complex request flows and redirects within the application. [upload/system/framework.php:223-242]()

```mermaid
flowchart TD
    start["Start Dispatch Loop"] --> exec["Action::execute($registry)"]
    exec --> checkOutput{"Output is Action?"}
    checkOutput -- "Yes" --> loop["Set next Action"] --> exec
    checkOutput -- "No" --> checkException{"Output is Exception?"}
    checkException -- "Yes" --> errorAction["Set Error Action"] --> exec
    checkException -- "No" --> finish["Finish Dispatch"]
```

Sources: [upload/system/framework.php:223-242](), [upload/system/engine/action.php:71-100]()

## Loader System

The `Opencart\System\Engine\Loader` class is the primary interface for controllers to load resources such as other controllers, models, views, languages, and configurations. It is registered in the `Registry` as `load`. [upload/system/engine/loader.php:17-355]()

- **`controller(string $route, ...$args)`**: Executes another controller method. It sanitizes the route, determines the controller and method, and then uses the `factory` to instantiate the controller. It triggers `controller/{route}/before` and `controller/{route}/after` events around the execution. [upload/system/engine/loader.php:69-122]()
- **`model(string $route)`**: Loads a model class. It sanitizes the route, instantiates the model using the `factory`, and then wraps it in an `Opencart\System\Engine\Proxy` object. This proxy allows for event hooks (`model/{route}/{method}/before` and `model/{route}/{method}/after`) to be triggered for every method call on the model. [upload/system/engine/loader.php:131-161]()
- **`view(string $route, array $data = [], string $code = '')`**: Renders a template file using the configured template engine (e.g., Twig). It triggers `view/{route}/before` and `view/{route}/after` events. [upload/system/engine/loader.php:174-194]()
- **`language(string $route, string $prefix = '', string $code = '')`**: Loads language strings from a language file into the `language` library. It triggers `language/{route}/before` and `language/{route}/after` events. [upload/system/engine/loader.php:199-220]()
- **`library(string $route, &...$args)`**: Loads a library class. It instantiates the library using the `factory` and stores it in the registry. [upload/system/engine/loader.php:224-251]()
- **`config(string $route)`**: Loads a configuration file. It triggers `config/{route}/before` and `config/{route}/after` events. [upload/system/engine/loader.php:253-274]()

### Model Proxy Sequence
```mermaid
sequenceDiagram
    participant C as Controller
    participant L as Loader
    participant P as Proxy
    participant M as Model
    participant E as Event
    
    C->>L: model('catalog/product')
    L->>M: new ModelProduct()
    L->>P: new Proxy(ModelProduct)
    L->>C: return Proxy
    C->>P: getProduct(42)
    P->>E: trigger('model/catalog/product/getProduct/before')
    P->>M: getProduct(42)
    M-->>P: return data
    P->>E: trigger('model/catalog/product/getProduct/after')
    P-->>C: return final data
```

Sources: [upload/system/engine/loader.php:151-160](), [upload/system/engine/proxy.php:1-95]()

## Response Output

The final step in the request flow is outputting the response. Controllers typically set the output content via `$this->response->setOutput($output)`. [upload/system/library/response.php:95-119]()

In `framework.php`, once the dispatch loop finishes, the `Response::output()` method is called to send headers and the response body to the client. [upload/system/framework.php:282-282]()

Sources: [upload/system/library/response.php:95-119](), [upload/system/framework.php:282-282]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/startup/session.php](upload/admin/controller/startup/session.php)
- [upload/admin/controller/startup/startup.php](upload/admin/controller/startup/startup.php)
- [upload/admin/index.php](upload/admin/index.php)
- [upload/catalog/controller/common/cookie.php](upload/catalog/controller/common/cookie.php)
- [upload/catalog/controller/common/currency.php](upload/catalog/controller/common/currency.php)
- [upload/catalog/controller/common/language.php](upload/catalog/controller/common/language.php)
- [upload/catalog/controller/startup/marketing.php](upload/catalog/controller/startup/marketing.php)
- [upload/catalog/controller/startup/session.php](upload/catalog/controller/startup/session.php)
- [upload/catalog/controller/startup/startup.php](upload/catalog/controller/startup/startup.php)
- [upload/catalog/language/en-gb/common/cookie.php](upload/catalog/language/en-gb/common/cookie.php)
- [upload/index.php](upload/index.php)
- [upload/system/library/cart/currency.php](upload/system/library/cart/currency.php)
- [upload/system/library/cart/customer.php](upload/system/library/cart/customer.php)
- [upload/system/library/cart/length.php](upload/system/library/cart/length.php)
- [upload/system/library/cart/tax.php](upload/system/library/cart/tax.php)
- [upload/system/library/cart/user.php](upload/system/library/cart/user.php)
- [upload/system/library/cart/weight.php](upload/system/library/cart/weight.php)
- [upload/system/library/session.php](upload/system/library/session.php)
- [upload/system/library/session/db.php](upload/system/library/session/db.php)
- [upload/system/library/session/file.php](upload/system/library/session/file.php)
- [upload/system/startup.php](upload/system/startup.php)

</details>



## Purpose and Scope

This document details OpenCart's session management system, which handles user state persistence across HTTP requests. The session system provides a unified interface for different storage backends while ensuring security and performance. This page covers the core session architecture, storage adapters, configuration options, and session lifecycle.

## Session System Architecture

OpenCart implements a flexible session management system using the adapter pattern. The core `Session` class provides a unified interface, while concrete adapters handle the actual storage and retrieval of session data in different backends (file system, database, or Redis).

The following diagram maps the high-level session concepts to the specific classes and files in the codebase:

```mermaid
classDiagram
    class Session {
        <<System\Library>>
        +array data
        -object adaptor
        -string session_id
        +__construct(string adaptor, Registry registry)
        +getId() string
        +start(string session_id) string
        +close() void
        +destroy() void
        +gc() void
    }
    
    class FileAdapter {
        <<System\Library\Session\File>>
        -object config
        +read(string session_id) array
        +write(string session_id, array data) bool
        +destroy(string session_id) void
        +gc() void
    }
    
    class DBAdapter {
        <<System\Library\Session\DB>>
        -object db
        -object config
        +read(string session_id) array
        +write(string session_id, array data) bool
        +destroy(string session_id) bool
        +gc() bool
    }
    
    class RedisAdapter {
        <<System\Library\Session\Redis>>
        -object config
        -Redis redis
        -string prefix
        +read(string session_id) array
        +write(string session_id, array data) bool
        +destroy(string session_id) bool
        +gc() bool
    }
    
    Session --> FileAdapter : "loads via $adaptor"
    Session --> DBAdapter : "loads via $adaptor"
    Session --> RedisAdapter : "loads via $adaptor"
```

Sources: [upload/system/library/session.php:11-46](), [upload/system/library/session/file.php:8-21](), [upload/system/library/session/db.php:16-34](), [upload/system/library/session/redis.php:8-25]()

## Core Session Class

The core `Session` class in `upload/system/library/session.php` serves as the main interface for session operations. It loads the appropriate adapter based on configuration and provides methods for session manipulation.

```mermaid
sequenceDiagram
    participant SC as "Startup\Controller\Session"
    participant S as "Opencart\System\Library\Session"
    participant A as "Session Adaptor (File/DB/Redis)"
    
    SC->>S: __construct(engine, registry)
    S->>S: register_shutdown_function([this, 'close'])
    S->>S: register_shutdown_function([this, 'gc'])
    SC->>S: start(session_id)
    S->>A: read(session_id)
    A-->>S: return array $data
    S->>S: $this->data = $data
    
    Note over S,A: On PHP Shutdown
    S->>A: write(session_id, data)
    S->>A: gc()
```

Key methods of the `Session` class:

- **Constructor**: Initializes the appropriate adapter based on the `$adaptor` string passed from configuration [upload/system/library/session.php:35-42]().
- **getId()**: Returns the current session ID [upload/system/library/session.php:53-55]().
- **start()**: Generates a new 26-character ID if none is provided, validates the ID format, and reads existing data from the adapter [upload/system/library/session.php:66-80]().
- **close()**: Triggered at shutdown to write `$this->data` back to the storage adapter [upload/system/library/session.php:89-91]().
- **destroy()**: Clears the local data array and instructs the adapter to delete the storage record [upload/system/library/session.php:100-104]().
- **gc()**: Triggers the adapter's garbage collection routine [upload/system/library/session.php:113-115]().

Sources: [upload/system/library/session.php:15-116]()

## Session Storage Adapters

OpenCart supports multiple storage mechanisms defined in the `Opencart\System\Library\Session` namespace.

### 1. File Storage Adapter
The `File` adapter (`upload/system/library/session/file.php`) saves session data as JSON-encoded files in the directory defined by `DIR_SESSION`.
- **Read/Write**: Uses `file_get_contents` and `file_put_contents` [upload/system/library/session/file.php:30-51]().
- **Garbage Collection**: Uses a probability check `session_divisor / session_probability` to trigger a `glob` search and `unlink` files older than `session_expire` [upload/system/library/session/file.php:74-86]().

### 2. Database Storage Adapter
The `DB` adapter (`upload/system/library/session/db.php`) uses the `session` table.
- **Schema**: Requires a table with `session_id`, `data` (text), and `expire` (datetime) [upload/system/library/session/db.php:3-8]().
- **Persistence**: Uses `REPLACE INTO` to handle both inserts and updates of session records [upload/system/library/session/db.php:61-67]().
- **GC**: Deletes rows where `expire` is in the past and runs `OPTIMIZE TABLE` [upload/system/library/session/db.php:87-92]().

### 3. Redis Storage Adapter
The `Redis` adapter uses the PHP Redis extension to store data with native TTL support.
- **TTL**: Sets expiration directly in Redis during the `write` operation [upload/system/library/session/redis.php:58]().

Sources: [upload/system/library/session/file.php:1-87](), [upload/system/library/session/db.php:1-95](), [upload/system/library/session/redis.php:1-85]()

## Session Initialization

Sessions are initialized via startup controllers before the main application logic executes.

### Catalog Startup
The `Opencart\Catalog\Controller\Startup\Session` class handles initialization for the frontend:
1. **API Check**: If the route starts with `api/` and an `api_token` is present, it attempts to start a session using that token [upload/catalog/controller/startup/session.php:21-36]().
2. **Cookie Check**: Otherwise, it looks for a cookie named via `session_name` configuration [upload/catalog/controller/startup/session.php:46-50]().
3. **Cookie Setting**: After starting the session, it sends a `setcookie` header with security parameters including `SameSite` and `httponly` [upload/catalog/controller/startup/session.php:54-64]().

Sources: [upload/catalog/controller/startup/session.php:8-66]()

## Session Libraries (Customer & User)

OpenCart provides specialized libraries that wrap session data to manage authentication states.

### Customer Library (`Opencart\System\Library\Cart\Customer`)
Used in the catalog to manage shopper sessions.
- **Initialization**: Checks `session->data['customer_id']` in the constructor to load customer data from the database [upload/system/library/cart/customer.php:73-91]().
- **Login**: Sets `session->data['customer_id']` upon successful credential verification [upload/system/library/cart/customer.php:127]().
- **Logout**: Unsets the session key [upload/system/library/cart/customer.php:157]().

### User Library (`Opencart\System\Library\Cart\User`)
Used in the admin panel to manage administrator sessions.
- **Initialization**: Checks `session->data['user_id']` and loads associated permissions from the `user_group` table [upload/system/library/cart/user.php:60-85]().
- **Permissions**: Provides `hasPermission(key, value)` to check if the logged-in user can access specific routes or actions [upload/system/library/cart/user.php:175-181]().

Sources: [upload/system/library/cart/customer.php:8-168](), [upload/system/library/cart/user.php:8-181]()

## API Session Management

The API system utilizes sessions differently than the standard web interface. API requests are typically stateless but can persist data (like cart contents or addresses) across multiple calls using an `api_token`.

```mermaid
flowchart TD
    subgraph "API Request Processing"
        A["Request with api_token"] --> B["Startup\Session::index()"]
        B --> C{"Is api/ route?"}
        C -- "Yes" --> D["Model\Setting\Api::getApiByToken()"]
        D --> E["Session::start(api_token)"]
        E --> F["Load API Session Data"]
    end
    
    subgraph "API Controllers"
        G["Catalog\Controller\Api\Order"]
        H["Catalog\Controller\Api\Cart"]
        I["Catalog\Controller\Api\Customer"]
    end
    
    F --> G
    G --> H
    G --> I
```

In the `Order` API, multiple controllers are loaded sequentially (e.g., `api/customer`, `api/payment_address`) which all rely on the data persisted in the session identified by the `api_token` [upload/catalog/controller/api/order.php:226-232]().

Sources: [upload/catalog/controller/startup/session.php:21-36](), [upload/catalog/controller/api/order.php:16-73](), [upload/catalog/controller/api/customer.php:91-103]()

## Configuration Parameters

| Parameter | Description | Source |
| :--- | :--- | :--- |
| `session_engine` | The adapter class name (e.g., `file`, `db`) | [upload/catalog/controller/startup/session.php:17]() |
| `session_name` | The name of the session cookie | [upload/catalog/controller/startup/session.php:46]() |
| `session_expire` | Seconds until session expires | [upload/catalog/controller/startup/session.php:55]() |
| `session_divisor` | Used for GC probability calculation | [upload/system/library/session/file.php:75]() |
| `session_probability` | Used for GC probability calculation | [upload/system/library/session/file.php:75]() |
| `session_samesite` | Cookie SameSite attribute (Lax/Strict/None) | [upload/catalog/controller/startup/session.php:59]() |

Sources: [upload/catalog/controller/startup/session.php:17-64](), [upload/system/library/session/file.php:75-76]()

---

# Page: System Libraries and Helpers

# System Libraries and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/task/system/mail.php](upload/admin/controller/task/system/mail.php)
- [upload/admin/model/tool/image.php](upload/admin/model/tool/image.php)
- [upload/admin/view/template/marketplace/marketplace_reply.twig](upload/admin/view/template/marketplace/marketplace_reply.twig)
- [upload/catalog/controller/event/theme.php](upload/catalog/controller/event/theme.php)
- [upload/catalog/model/tool/image.php](upload/catalog/model/tool/image.php)
- [upload/error.html](upload/error.html)
- [upload/system/engine/autoloader.php](upload/system/engine/autoloader.php)
- [upload/system/helper/bbcode.php](upload/system/helper/bbcode.php)
- [upload/system/helper/general.php](upload/system/helper/general.php)
- [upload/system/library/cache.php](upload/system/library/cache.php)
- [upload/system/library/cache/apcu.php](upload/system/library/cache/apcu.php)
- [upload/system/library/cache/file.php](upload/system/library/cache/file.php)
- [upload/system/library/cache/mem.php](upload/system/library/cache/mem.php)
- [upload/system/library/cache/memcached.php](upload/system/library/cache/memcached.php)
- [upload/system/library/cache/redis.php](upload/system/library/cache/redis.php)
- [upload/system/library/db.php](upload/system/library/db.php)
- [upload/system/library/db/mysqli.php](upload/system/library/db/mysqli.php)
- [upload/system/library/db/pdo.php](upload/system/library/db/pdo.php)
- [upload/system/library/db/pgsql.php](upload/system/library/db/pgsql.php)
- [upload/system/library/document.php](upload/system/library/document.php)
- [upload/system/library/image.php](upload/system/library/image.php)
- [upload/system/library/mail.php](upload/system/library/mail.php)
- [upload/system/library/mail/mail.php](upload/system/library/mail/mail.php)
- [upload/system/library/mail/smtp.php](upload/system/library/mail/smtp.php)
- [upload/system/library/template.php](upload/system/library/template.php)
- [upload/system/library/template/template.php](upload/system/library/template/template.php)
- [upload/system/library/template/twig.php](upload/system/library/template/twig.php)
- [upload/system/library/url.php](upload/system/library/url.php)

</details>



This page documents the core system libraries and helper functions that provide the underlying infrastructure for OpenCart. These libraries are typically initialized during the framework startup and registered into the `Registry` to be accessible across the application.

## Database Abstraction Layer

OpenCart provides a database abstraction layer that supports multiple drivers. The primary `DB` class acts as a wrapper that instantiates a specific driver based on the configuration.

### Supported Drivers
*   **MySQLi**: The standard driver for MySQL/MariaDB databases [upload/system/library/db/mysqli.php:8-244]().
*   **PDO**: A driver using PHP Data Objects, supporting prepared statements [upload/system/library/db/pdo.php:8-187]().
*   **PostgreSQL**: A driver for PostgreSQL databases [upload/system/library/db/pgsql.php:8-167]().

### Data Flow and Implementation
When a query is executed, the driver handles escaping (if not using prepared statements), execution, and formatting the result into a standard object containing `row`, `rows`, and `num_rows`.

**Database Interaction Flow**
```mermaid
graph TD
    "Controller/Model" -- "$this->db->query(sql)" --> "DB_Class[Opencart\System\Library\DB]"
    "DB_Class" -- "instantiates" --> "Driver[MySQLi / PDO / PgSQL]"
    "Driver" -- "escape($value)" --> "Real_Escape[Database Engine]"
    "Driver" -- "query($sql)" --> "Result_Set"
    "Result_Set" -- "formats to stdClass" --> "Controller/Model"
```

| Method | Description | Source |
| :--- | :--- | :--- |
| `query(string $sql)` | Executes SQL and returns a result object with `row` (first record) and `rows` (all records). | [upload/system/library/db/mysqli.php:130-182]() |
| `escape(string $value)` | Escapes values to prevent SQL injection. In PDO, this creates a named parameter. | [upload/system/library/db/pdo.php:134-140]() |
| `getLastId()` | Returns the auto-increment ID from the last `INSERT` operation. | [upload/system/library/db/mysqli.php:215-217]() |
| `countAffected()` | Returns the number of rows affected by the last `INSERT`, `UPDATE`, or `DELETE`. | [upload/system/library/db/mysqli.php:204-206]() |

**Sources:** [upload/system/library/db/mysqli.php](), [upload/system/library/db/pdo.php](), [upload/system/library/db/pgsql.php](), [upload/system/library/db.php]()

---

## Caching Strategies

The `Cache` library provides a unified interface for temporary data storage to reduce database load. Like the DB library, it uses a driver-based architecture.

### Cache Drivers
*   **File**: Stores cache data as serialized files in `DIR_CACHE` [upload/system/library/cache/file.php]().
*   **Redis**: Uses a Redis server for high-performance in-memory caching [upload/system/library/cache/redis.php]().
*   **Memcached**: Supports Memcached distributed memory caching [upload/system/library/cache/memcached.php]().
*   **APCu**: Uses APC User Cache [upload/system/library/cache/apcu.php]().
*   **Mem**: A simple in-memory cache for the current request [upload/system/library/cache/mem.php]().

**Cache Operations**
```mermaid
sequenceDiagram
    participant App as "Application Logic"
    participant Cache as "Cache Library"
    participant Driver as "Cache Driver (e.g., Redis)"
    
    App->>Cache: get('product.123')
    Cache->>Driver: read('product.123')
    Driver-->>App: return data (or null)
    
    Note over App, Driver: If cache miss
    App->>Cache: set('product.123', $data)
    Cache->>Driver: write('product.123', $data)
```

**Sources:** [upload/system/library/cache.php](), [upload/system/library/cache/file.php](), [upload/system/library/cache/redis.php](), [upload/system/library/cache/memcached.php](), [upload/system/library/cache/apcu.php](), [upload/system/library/cache/mem.php]()

---

## Template Engine (Twig)

OpenCart utilizes **Twig** as its primary templating engine. The `Twig` library handles the initialization of the Twig environment, including paths, namespaces, and caching.

*   **Namespacing**: The `addPath` method allows extensions to register their own template directories [upload/system/library/template/twig.php:47-53]().
*   **Rendering**: The `render` method locates the `.twig` file, merges it with the provided `$data` array, and returns the compiled HTML [upload/system/library/template/twig.php:64-123]().
*   **Customization**: Templates can be rendered from raw code strings, which is used by the modification system to apply changes before rendering [upload/system/library/template/twig.php:96-98]().

**Sources:** [upload/system/library/template/twig.php](), [upload/system/library/template/template.php]()

---

## Image Processing

The `Image` library is a wrapper for the PHP GD extension. It is primarily used for resizing product images and adding watermarks.

### Key Capabilities
*   **Resizing**: Supports various modes (width-constrained, height-constrained, or proportional) [upload/system/library/image.php:168-225]().
*   **Watermarking**: Overlays one image onto another at specified positions (e.g., `bottomright`, `middlecenter`) [upload/system/library/image.php:235-284]().
*   **Format Support**: Handles PNG, JPEG, GIF, and WebP [upload/system/library/image.php:64-74]().

The `Catalog\Model\Tool\Image` model typically consumes this library to generate cached versions of images at specific dimensions [upload/catalog/model/tool/image.php:23-70]().

**Sources:** [upload/system/library/image.php](), [upload/catalog/model/tool/image.php](), [upload/admin/model/tool/image.php]()

---

## URL and Routing

The `Url` library generates internal links within the application. It includes a rewrite system used for SEO-friendly URLs.

*   **Link Generation**: The `link` method constructs a URL based on a route and arguments [upload/system/library/url.php:92-116]().
*   **Rewriting**: External classes can register rewrite rules via `addRewrite`. These are commonly used by the SEO URL system to transform `index.php?route=product/product&product_id=40` into `/iphone` [upload/system/library/url.php:75-79]().

**Sources:** [upload/system/library/url.php]()

---

## Mail System

The `Mail` library provides an abstraction layer for sending emails, supporting different adaptors.

### Mail Adaptors
*   **Mail**: Uses PHP's built-in `mail()` function [upload/system/library/mail/mail.php]().
*   **SMTP**: Connects to an SMTP server for sending emails [upload/system/library/mail/smtp.php]().

### Usage
The `Mail` class acts as a facade, delegating the actual sending to the configured adaptor.
```php
// Example usage
$mail = new \Opencart\System\Library\Mail('smtp', [
    'smtp_hostname' => 'smtp.example.com',
    'smtp_username' => 'user@example.com',
    'smtp_password' => 'password',
    'smtp_port'     => 587,
    'smtp_timeout'  => 5
]);
$mail->setTo('recipient@example.com');
$mail->setFrom('sender@example.com');
$mail->setSender('Your Store');
$mail->setSubject('Test Subject');
$mail->setHtml('<h1>Hello!</h1>');
$mail->send();
```

**Sources:** [upload/system/library/mail.php](), [upload/system/library/mail/mail.php](), [upload/system/library/mail/smtp.php](), [upload/admin/controller/task/system/mail.php]()

---

## Other System Libraries

| Library | Role | Key File |
| :--- | :--- | :--- |
| **Document** | Manages page metadata (title, description, keywords) and assets (scripts, styles). | [upload/system/library/document.php]() |
| **Response** | Manages HTTP headers, compression (GZIP), and the final output buffer. | [upload/system/library/response.php]() |
| **Log** | Provides a simple interface for writing to system error logs. | [upload/system/library/log.php]() |
| **Customer** | Handles frontend customer authentication and session data. | [upload/system/library/cart/customer.php]() |
| **User** | Handles backend administrator authentication and permissions. | [upload/system/library/cart/user.php]() |

**Sources:** [upload/system/library/document.php](), [upload/system/library/response.php](), [upload/system/library/log.php](), [upload/system/library/cart/customer.php](), [upload/system/library/cart/user.php]()

---

## Helper Functions

OpenCart provides several global helper functions, primarily located in `upload/system/helper/general.php`, `upload/system/helper/utf8.php`, and `upload/system/helper/bbcode.php`. These functions offer common utilities for string manipulation, file/directory operations, validation, and more.

### General Helpers (`upload/system/helper/general.php`)
This file contains a collection of miscellaneous utility functions.

*   `oc_token(int $length = 32)`: Generates a random hexadecimal token [upload/system/helper/general.php:9-11]().
*   `oc_get_ip()`: Retrieves the client's IP address, checking various `$_SERVER` headers for proxies like CloudFlare [upload/system/helper/general.php:14-36]().
*   `oc_strlen(string $string)`: Returns the length of a string using `mb_strlen` for multi-byte safety [upload/system/helper/general.php:45-47]().
*   `oc_strpos(string $string, string $needle, int $offset = 0)`: Finds the position of the first occurrence of a substring using `mb_strpos` [upload/system/helper/general.php:56-58]().
*   `oc_substr(string $string, int $offset, ?int $length = null)`: Extracts a substring using `mb_substr` [upload/system/helper/general.php:78-80]().
*   `oc_file_read(string $file)`: Reads the content of a file [upload/system/helper/general.php:146-152]().
*   `oc_file_write(string $file, string $content, bool $append = false)`: Writes content to a file, with an option to append [upload/system/helper/general.php:155-161]().
*   `oc_directory_read(string $directory, bool $recursive = false, string $regex = '')`: Reads directory contents, optionally recursively and filtered by regex [upload/system/helper/general.php:178-219]().
*   `oc_directory_create(string $path, int $permission = 0777)`: Creates a directory recursively [upload/system/helper/general.php:230-236]().
*   `oc_directory_delete(string $directory)`: Deletes a directory and its contents recursively [upload/system/helper/general.php:239-266]().
*   `oc_validate_email(string $email)`: Validates an email address, including IDN support [upload/system/helper/general.php:288-306]().

### UTF-8 Helpers (`upload/system/helper/utf8.php`)
This file provides functions for safe UTF-8 string manipulation, often wrapping PHP's `mb_*` functions.

### BBCode Helpers (`upload/system/helper/bbcode.php`)
This helper provides functionality to parse and render BBCode.

**Sources:** [upload/system/helper/general.php](), [upload/system/helper/utf8.php](), [upload/system/helper/bbcode.php]()

---

## Code Entity Mapping

The following diagram maps high-level system concepts to their specific implementation classes in the codebase.

**System Concept to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Database"
        "Templating"
        "Image Tools"
        "URL Handling"
        "Mail Sending"
        "Caching"
        "Document Management"
        "HTTP Response"
        "Logging"
        "General Utilities"
    end

    subgraph "Code Entity Space"
        "Database" --> "Opencart\System\Library\DB"
        "Templating" --> "Opencart\System\Library\Template\Twig"
        "Image Tools" --> "Opencart\System\Library\Image"
        "URL Handling" --> "Opencart\System\Library\Url"
        "Mail Sending" --> "Opencart\System\Library\Mail"
        "Caching" --> "Opencart\System\Library\Cache"
        "Document Management" --> "Opencart\System\Library\Document"
        "HTTP Response" --> "Opencart\System\Library\Response"
        "Logging" --> "Opencart\System\Library\Log"
        "General Utilities" --> "oc_token(), oc_get_ip(), etc."
    end
```

**Sources:** [upload/system/library/db.php](), [upload/system/library/template/twig.php](), [upload/system/library/image.php](), [upload/system/library/url.php](), [upload/system/library/mail.php](), [upload/system/library/cache.php](), [upload/system/library/document.php](), [upload/system/library/response.php](), [upload/system/library/log.php](), [upload/system/helper/general.php]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/cron/currency.php](upload/admin/controller/cron/currency.php)
- [upload/admin/controller/event/article.php](upload/admin/controller/event/article.php)
- [upload/admin/controller/event/attribute.php](upload/admin/controller/event/attribute.php)
- [upload/admin/controller/event/banner.php](upload/admin/controller/event/banner.php)
- [upload/admin/controller/event/category.php](upload/admin/controller/event/category.php)
- [upload/admin/controller/event/country.php](upload/admin/controller/event/country.php)
- [upload/admin/controller/event/currency.php](upload/admin/controller/event/currency.php)
- [upload/admin/controller/event/custom_field.php](upload/admin/controller/event/custom_field.php)
- [upload/admin/controller/event/customer_group.php](upload/admin/controller/event/customer_group.php)
- [upload/admin/controller/event/filter.php](upload/admin/controller/event/filter.php)
- [upload/admin/controller/event/geo_zone.php](upload/admin/controller/event/geo_zone.php)
- [upload/admin/controller/event/information.php](upload/admin/controller/event/information.php)
- [upload/admin/controller/event/language.php](upload/admin/controller/event/language.php)
- [upload/admin/controller/event/location.php](upload/admin/controller/event/location.php)
- [upload/admin/controller/event/manufacturer.php](upload/admin/controller/event/manufacturer.php)
- [upload/admin/controller/event/option.php](upload/admin/controller/event/option.php)
- [upload/admin/controller/event/product.php](upload/admin/controller/event/product.php)
- [upload/admin/controller/event/review.php](upload/admin/controller/event/review.php)
- [upload/admin/controller/event/setting.php](upload/admin/controller/event/setting.php)
- [upload/admin/controller/event/store.php](upload/admin/controller/event/store.php)
- [upload/admin/controller/event/tax_class.php](upload/admin/controller/event/tax_class.php)
- [upload/admin/controller/event/tax_rate.php](upload/admin/controller/event/tax_rate.php)
- [upload/admin/controller/event/topic.php](upload/admin/controller/event/topic.php)
- [upload/admin/controller/event/translation.php](upload/admin/controller/event/translation.php)
- [upload/admin/controller/event/zone.php](upload/admin/controller/event/zone.php)
- [upload/admin/controller/startup/error.php](upload/admin/controller/startup/error.php)
- [upload/admin/view/javascript/common/login.js](upload/admin/view/javascript/common/login.js)
- [upload/catalog/controller/event/debug.php](upload/catalog/controller/event/debug.php)
- [upload/catalog/controller/event/translation.php](upload/catalog/controller/event/translation.php)
- [upload/catalog/controller/startup/error.php](upload/catalog/controller/startup/error.php)
- [upload/install/opencart-en-gb.sql](upload/install/opencart-en-gb.sql)
- [upload/install/opencart-fr-fr.sql](upload/install/opencart-fr-fr.sql)
- [upload/system/config/admin.php](upload/system/config/admin.php)
- [upload/system/config/catalog.php](upload/system/config/catalog.php)
- [upload/system/config/default.php](upload/system/config/default.php)
- [upload/system/config/install.php](upload/system/config/install.php)
- [upload/system/engine/action.php](upload/system/engine/action.php)
- [upload/system/engine/controller.php](upload/system/engine/controller.php)
- [upload/system/engine/event.php](upload/system/engine/event.php)
- [upload/system/engine/factory.php](upload/system/engine/factory.php)
- [upload/system/engine/loader.php](upload/system/engine/loader.php)
- [upload/system/engine/model.php](upload/system/engine/model.php)
- [upload/system/engine/proxy.php](upload/system/engine/proxy.php)
- [upload/system/engine/registry.php](upload/system/engine/registry.php)
- [upload/system/framework.php](upload/system/framework.php)
- [upload/system/library/request.php](upload/system/library/request.php)

</details>



The OpenCart Event System is a publisher-subscriber implementation that allows developers to hook into the execution flow of the framework. It provides a way to modify data or trigger additional logic before or after specific actions (Controllers, Models, Views, Languages, and Configs) without modifying the core source files.

## Core Components

The system is built around three primary classes in `upload/system/engine/`:

1.  **`Event`**: The manager class that stores registered listeners and handles the matching of triggers to actions. [upload/system/engine/event.php:17-109]()
2.  **`Action`**: Represents the subscriber's logic. It encapsulates a route (e.g., `extension/pay_plugin/event/handler`) that is executed when a trigger matches. [upload/system/engine/action.php:19-101]()
3.  **`Loader`**: The framework's resource loader which contains the hardcoded "hooks" that fire the events during the lifecycle of a request. [upload/system/engine/loader.php:17-122]()

### Event Lifecycle and Data Flow

The following diagram illustrates how a request for a controller triggers the before/after event hooks.

**Controller Event Execution Flow**

```mermaid
sequenceDiagram
    participant L as Loader::controller()
    participant E as Event::trigger()
    participant A as Action (Subscriber)
    participant C as Target Controller

    L->>E: trigger("controller/route/before", [args])
    E->>A: execute()
    A-->>E: return modified args
    E-->>L: return
    L->>C: call index() with args
    C-->>L: return $output
    L->>E: trigger("controller/route/after", [args, output])
    E->>A: execute()
    A-->>E: return modified output
    E-->>L: return
    L-->>L: return $output
```

Sources: [upload/system/engine/loader.php:110-115]()

## Event Registration

Events can be registered in two ways: via configuration files or dynamically during the application startup.

### 1. Configuration-based Registration
The framework bootstraps global events defined in the application configuration (e.g., `catalog.php` or `admin.php`). These are loaded into the `Event` object during the `framework.php` startup sequence. [upload/system/framework.php:67-73]()

Example configuration in `upload/system/config/catalog.php`:
```php
$_['action_event'] = [
    'controller/*/before' => [
        0 => 'event/language.before'
    ]
];
```
Sources: [upload/system/config/catalog.php:44-61](), [upload/system/config/admin.php:47-66]()

### 2. Database-driven Registration
Most extensions register events via the `startup/event` controller. This controller fetches active events from the `oc_event` database table and calls `$this->event->register()`.

**Code Entity Mapping: Registration Logic**

```mermaid
graph TD
    subgraph "Registry Space"
        REG["Registry"]
        EV_OBJ["Event Object (Opencart\\System\\Engine\\Event)"]
    end

    subgraph "Code Entity Space"
        STARTUP["Controller\\Startup\\Event"]
        DB["DB Table: oc_event"]
        LOADER["Loader::controller()"]
    end

    STARTUP -->|query| DB
    STARTUP -->|register(trigger, action, priority)| EV_OBJ
    LOADER -->|trigger(event, args)| EV_OBJ
    EV_OBJ -->|execute(registry, args)| ACTION["Action Object (Opencart\\System\\Engine\\Action)"]
    ACTION -->|call| HANDLER["Subscriber Controller/Model Method"]
```

Sources: [upload/system/engine/event.php:45-59](), [upload/system/framework.php:63-73]()

## Trigger Patterns

The `Event::trigger` method uses a pseudo-regex matching system where `*` acts as a wildcard. [upload/system/engine/event.php:71]()

| Hook Type | Trigger Pattern | Arguments Passed |
| :--- | :--- | :--- |
| **Controller** | `controller/{route}/before` | `[&$route, &$args]` |
| | `controller/{route}/after` | `[&$route, &$args, &$output]` |
| **Model** | `model/{route}/before` | `[&$route, &$args]` |
| | `model/{route}/after` | `[&$route, &$args, &$output]` |
| **View** | `view/{route}/before` | `[&$route, &$data, &$code, &$output]` |
| | `view/{route}/after` | `[&$route, &$data, &$output]` |
| **Language** | `language/{route}/before` | `[&$route, &$prefix, &$code]` |
| | `language/{route}/after` | `[&$route, &$prefix, &$code, &$output]` |
| **Config** | `config/{route}/before` | `[&$route]` |
| | `config/{route}/after` | `[&$route, &$output]` |

Sources: [upload/system/engine/loader.php:110-272]()

## Implementation Details

### The Proxy Pattern for Models
Unlike controllers which are called directly by the `Loader`, models are loaded as `Proxy` objects. When a method is called on a model proxy, it intercepts the call to fire the `before` and `after` events. [upload/system/engine/loader.php:151-160]()

### Argument Manipulation
Arguments are passed by reference (`&`). This allows a "before" event to modify the input data before it reaches the target controller or model, and an "after" event to modify the final output before it is returned to the caller. [upload/system/engine/loader.php:110-115]()

### View Overriding
In `Loader::view()`, if a "before" event populates the `$output` variable, the framework skips the standard template rendering engine and uses the event-provided output instead. This allows extensions to completely replace a page's HTML. [upload/system/engine/loader.php:185-188]()

## Admin Management
Administrators can view and toggle registered events in the Admin panel under **Extension > Events**. This interface is handled by the `marketplace/event` controller. [upload/admin/controller/marketplace/event.php:11-20]()

Sources:
*   [upload/system/engine/event.php]()
*   [upload/system/engine/loader.php]()
*   [upload/system/engine/action.php]()
*   [upload/system/framework.php]()
*   [upload/system/config/catalog.php]()
*   [upload/system/config/admin.php]()
*   [upload/admin/controller/marketplace/event.php]()

---

# Page: Subscription System

# Subscription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/cron/subscription.php](upload/admin/controller/cron/subscription.php)
- [upload/admin/controller/mail/subscription.php](upload/admin/controller/mail/subscription.php)
- [upload/admin/controller/sale/order.php](upload/admin/controller/sale/order.php)
- [upload/admin/controller/sale/subscription.php](upload/admin/controller/sale/subscription.php)
- [upload/admin/language/en-gb/sale/order.php](upload/admin/language/en-gb/sale/order.php)
- [upload/admin/language/en-gb/sale/subscription.php](upload/admin/language/en-gb/sale/subscription.php)
- [upload/admin/model/sale/order.php](upload/admin/model/sale/order.php)
- [upload/admin/model/sale/returns.php](upload/admin/model/sale/returns.php)
- [upload/admin/model/sale/subscription.php](upload/admin/model/sale/subscription.php)
- [upload/admin/view/template/sale/order_info.twig](upload/admin/view/template/sale/order_info.twig)
- [upload/admin/view/template/sale/order_invoice.twig](upload/admin/view/template/sale/order_invoice.twig)
- [upload/admin/view/template/sale/order_shipping.twig](upload/admin/view/template/sale/order_shipping.twig)
- [upload/admin/view/template/sale/subscription_info.twig](upload/admin/view/template/sale/subscription_info.twig)
- [upload/catalog/controller/account/download.php](upload/catalog/controller/account/download.php)
- [upload/catalog/controller/account/order.php](upload/catalog/controller/account/order.php)
- [upload/catalog/controller/account/returns.php](upload/catalog/controller/account/returns.php)
- [upload/catalog/controller/account/reward.php](upload/catalog/controller/account/reward.php)
- [upload/catalog/controller/account/subscription.php](upload/catalog/controller/account/subscription.php)
- [upload/catalog/controller/account/transaction.php](upload/catalog/controller/account/transaction.php)
- [upload/catalog/controller/api/cart.php](upload/catalog/controller/api/cart.php)
- [upload/catalog/controller/api/customer.php](upload/catalog/controller/api/customer.php)
- [upload/catalog/controller/api/order.php](upload/catalog/controller/api/order.php)
- [upload/catalog/controller/mail/subscription.php](upload/catalog/controller/mail/subscription.php)
- [upload/catalog/language/en-gb/account/order.php](upload/catalog/language/en-gb/account/order.php)
- [upload/catalog/language/en-gb/account/subscription.php](upload/catalog/language/en-gb/account/subscription.php)
- [upload/catalog/model/account/subscription.php](upload/catalog/model/account/subscription.php)
- [upload/catalog/model/checkout/order.php](upload/catalog/model/checkout/order.php)
- [upload/catalog/model/checkout/subscription.php](upload/catalog/model/checkout/subscription.php)
- [upload/system/helper/db_schema.php](upload/system/helper/db_schema.php)

</details>



The OpenCart Subscription System enables merchants to sell products with recurring payments, supporting services like memberships, software-as-a-service (SaaS), and installment plans. This system integrates with the order processing system, payment gateways, and customer account management to provide a complete subscription lifecycle management solution.

## Subscription System Architecture

The Subscription System is built around several key components that manage plan definitions, the active subscription records, and the automated renewal logic.

### Core Components and Code Entities

The following diagram maps natural language concepts to the specific PHP classes and database structures used in the codebase.

```mermaid
flowchart TD
    subgraph "Logic Layer (Code Entities)"
        AdminSub["Opencart\Admin\Controller\Sale\Subscription"]
        CatalogSub["Opencart\Catalog\Model\Checkout\Subscription"]
        CronSub["Opencart\Admin\Controller\Cron\Subscription"]
        CatalogOrderModel["Opencart\Catalog\Model\Checkout\Order"]
        AdminOrderController["Opencart\Admin\Controller\Sale\Order"]
        AdminOrderModel["Opencart\Admin\Model\Sale\Order"]
        CatalogApiOrder["Opencart\Catalog\Controller\Api\Order"]
        CatalogApiCart["Opencart\Catalog\Controller\Api\Cart"]
    end

    subgraph "Data Layer (Database Tables)"
        T_Sub["oc_subscription"]
        T_Plan["oc_subscription_plan"]
        T_Prod["oc_subscription_product"]
        T_Hist["oc_subscription_history"]
        T_Order["oc_order"]
    end

    subgraph "Concepts"
        Plan["Subscription Plan (Terms)"]
        ActiveSub["Active Subscription Instance"]
        Renewal["Cron-based Renewal"]
        OrderCreation["Order Creation"]
        CartManagement["Cart Management"]
    end

    Plan <--> T_Plan
    Plan <--> AdminSub
    ActiveSub <--> T_Sub
    ActiveSub <--> CatalogSub
    Renewal <--> CronSub
    T_Sub -- "has many" --> T_Prod
    T_Sub -- "logs to" --> T_Hist
    OrderCreation <--> CatalogOrderModel
    OrderCreation <--> AdminOrderController
    OrderCreation <--> AdminOrderModel
    OrderCreation <--> CatalogApiOrder
    CartManagement <--> CatalogApiCart
    T_Order -- "links to" --> T_Sub : "subscription_id"
    T_Sub -- "created from" --> T_Order : "order_id"
```

Sources:
- [upload/admin/controller/sale/subscription.php:8-10]()
- [upload/catalog/model/checkout/subscription.php:10-12]()
- [upload/admin/controller/cron/subscription.php:1-10]()
- [upload/system/helper/db_schema.php:1100-1154]()
- [upload/catalog/model/checkout/order.php:10-12]()
- [upload/admin/controller/sale/order.php:8-10]()
- [upload/admin/model/sale/order.php:8-10]()
- [upload/catalog/controller/api/order.php:9-11]()
- [upload/catalog/controller/api/cart.php:9-11]()
- [upload/system/helper/db_schema.php:92-93]()

### Key Data Structures

| Field | Description | Source |
|-------|-------------|--------|
| `trial_price` | Price charged during the trial period. | [upload/system/helper/db_schema.php:1113-1113]() |
| `trial_frequency` | Unit of time for trial (day, week, month, year). | [upload/system/helper/db_schema.php:1115-1115]() |
| `trial_cycle` | Number of frequency units between trial payments. | [upload/system/helper/db_schema.php:1116-1116]() |
| `trial_duration` | Total number of trial payments to be made. | [upload/system/helper/db_schema.php:1117-1117]() |
| `date_next` | The calculated date for the next automated billing attempt. | [upload/system/helper/db_schema.php:1126-1126]() |
| `remaining` | Number of non-trial payments left in the subscription. | [upload/system/helper/db_schema.php:1125-1125]()
| `subscription_id` | Primary key for the subscription record. | [upload/system/helper/db_schema.php:1100-1100]()
| `order_id` | The ID of the initial order that created the subscription. | [upload/system/helper/db_schema.php:1101-1101]()
| `subscription_plan_id` | The ID of the associated subscription plan. | [upload/system/helper/db_schema.php:1108-1108]()
| `price` | The regular price of the subscription. | [upload/system/helper/db_schema.php:1121-1121]()
| `frequency` | Unit of time for regular billing (day, week, month, year). | [upload/system/helper/db_schema.php:1123-1123]()
| `cycle` | Number of frequency units between regular payments. | [upload/system/helper/db_schema.php:1124-1124]()
| `duration` | Total number of regular payments to be made. | [upload/system/helper/db_schema.php:1125-1125]()

Sources:
- [upload/system/helper/db_schema.php:1100-1154]()

## Subscription Lifecycle and Billing Logic

Subscriptions transition through various states (Active, Expired, Canceled) based on payment success and duration limits.

### Creation Flow
When a product with a subscription plan is purchased, `Opencart\Catalog\Model\Checkout\Subscription::addSubscription` is called [upload/catalog/model/checkout/subscription.php:58-58](). This method calculates the initial `date_next` and sets the `trial_remaining` or `remaining` counters based on the plan definition [upload/catalog/model/checkout/subscription.php:59-75](). The `subscription_id` is then stored in the `oc_order` table for the initial order [upload/catalog/model/checkout/order.php:92-93]().

### Automated Renewal (Cron)
The system relies on a background task to process renewals. The `Opencart\Admin\Controller\Cron\Subscription` controller [upload/admin/controller/cron/subscription.php:1-10]() is responsible for identifying subscriptions where `date_next <= NOW()`. This controller would typically be invoked by a system cron job.

```mermaid
sequenceDiagram
    participant CronJob as "System Cron Job"
    participant CronController as "Opencart\Admin\Controller\Cron\Subscription"
    participant SubModel as "Opencart\Admin\Model\Sale\Subscription"
    participant OrderModel as "Opencart\Catalog\Model\Checkout\Order"
    participant PaymentExtension as "Payment Gateway Extension"

    CronJob->>CronController: Execute `index()`
    CronController->>SubModel: `getSubscriptions()` (filter by `date_next <= NOW()`)
    activate SubModel
    SubModel-->>CronController: List of due subscriptions
    deactivate SubModel

    loop For each due subscription
        CronController->>OrderModel: `addOrder()` (create new order for renewal)
        activate OrderModel
        OrderModel-->>CronController: `order_id` of new renewal order
        deactivate OrderModel

        CronController->>PaymentExtension: `recurringPayment()` (attempt payment)
        activate PaymentExtension
        alt Payment Successful
            PaymentExtension-->>CronController: Success
            CronController->>SubModel: `editDateNext()` (update next billing date)
            CronController->>SubModel: `editRemaining()` (decrement remaining cycles)
            CronController->>SubModel: `addHistory()` (log success)
        else Payment Failed
            PaymentExtension-->>CronController: Failure
            CronController->>SubModel: `addHistory()` (log failure)
            CronController->>SubModel: Update subscription status (e.g., "Failed")
        end
    end
```

Sources:
- [upload/catalog/model/checkout/subscription.php:198-240]()
- [upload/admin/model/sale/subscription.php:50-72]()
- [upload/catalog/model/checkout/order.php:92-93]()
- [upload/admin/controller/cron/subscription.php:1-10]()

## Trial Periods and Billing Cycles

The billing logic distinguishes between "Trial" and "Regular" phases.

1.  **Trial Phase**: If `trial_status` is enabled and `trial_duration > 0`, the system uses `trial_price`, `trial_frequency`, and `trial_cycle` to calculate intervals [upload/catalog/model/checkout/subscription.php:59-61](). The `trial_remaining` field tracks the number of trial payments left [upload/catalog/model/checkout/subscription.php:60-60]().
2.  **Transition**: Once `trial_remaining` reaches 0, the system switches to the regular `price`, `frequency`, and `cycle` settings [upload/catalog/model/checkout/subscription.php:62-64](). The `remaining` field tracks the number of regular payments left [upload/catalog/model/checkout/subscription.php:63-63]().
3.  **Calculation**: Next dates are calculated using PHP's `strtotime` with the frequency and cycle (e.g., `+1 month`) [upload/catalog/model/checkout/subscription.php:71-73]().

Sources:
- [upload/catalog/model/checkout/subscription.php:58-85]()
- [upload/system/helper/db_schema.php:1113-1123]()

## Administrative Management

Administrators manage subscriptions via `Admin\Controller\Sale\Subscription` [upload/admin/controller/sale/subscription.php:8-10]().

### Key Admin Functions
*   **Filtering**: Subscriptions can be filtered by `subscription_id`, `order_id`, `customer`, and `subscription_status_id` [upload/admin/controller/sale/subscription.php:17-52](). The `getList()` method in `Opencart\Admin\Controller\Sale\Subscription` constructs the filter data for retrieving subscriptions [upload/admin/controller/sale/subscription.php:124-208]().
*   **History**: Every automated action or manual status change is recorded in the history table via `addHistory` [upload/admin/model/sale/subscription.php:30-30]().
*   **Order Linking**: Subscriptions are tied to specific order products. The admin view uses `getSubscriptionByOrderProductId` to link a line item in an order to its recurring profile [upload/admin/model/sale/subscription.php:137-148](). The `admin/view/template/sale/order_info.twig` template displays subscription information within an order, including a link to edit the subscription [upload/admin/view/template/sale/order_info.twig:131-136]().

### Subscription Info View
The `sale/subscription_info.twig` template [upload/admin/view/template/sale/subscription_info.twig:1-15065]() displays the current state of a subscription, including the calculated next payment date and the payment method details stored as JSON [upload/admin/model/sale/subscription.php:113-114](). It also allows administrators to view and potentially modify subscription details.

Sources:
- [upload/admin/controller/sale/subscription.php:14-105]()
- [upload/admin/model/sale/subscription.php:108-119]()
- [upload/admin/view/template/sale/order_info.twig:131-136]()
- [upload/admin/view/template/sale/subscription_info.twig:1-15065]()
- [upload/admin/controller/sale/subscription.php:124-208]()

## Customer Self-Service

Customers can view and manage their subscriptions through their account dashboard.

*   **List View**: Handled by `Opencart\Catalog\Controller\Account\Subscription::index` [upload/catalog/controller/account/subscription.php:14-14](). This controller loads the `account/subscription` language file [upload/catalog/controller/account/subscription.php:15-15]() and retrieves subscriptions using `Opencart\Catalog\Model\Account\Subscription::getSubscriptions` [upload/catalog/model/account/subscription.php:1-50]().
*   **Detail View**: Shows payment history and terms [upload/catalog/controller/account/subscription.php:116-116]().
*   **Cancellation**: If the payment extension supports it, customers can trigger a cancellation which updates the status in `oc_subscription` to the configured "Canceled" status ID.

Sources:
- [upload/catalog/controller/account/subscription.php:14-132]()
- [upload/catalog/model/account/subscription.php:1-50]()
- [upload/catalog/controller/account/subscription.php:15-15]()

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/mail/affiliate.php](upload/admin/controller/mail/affiliate.php)
- [upload/admin/controller/mail/customer.php](upload/admin/controller/mail/customer.php)
- [upload/admin/controller/mail/forgotten.php](upload/admin/controller/mail/forgotten.php)
- [upload/admin/controller/mail/returns.php](upload/admin/controller/mail/returns.php)
- [upload/admin/controller/mail/reward.php](upload/admin/controller/mail/reward.php)
- [upload/admin/controller/mail/transaction.php](upload/admin/controller/mail/transaction.php)
- [upload/admin/controller/sale/order.php](upload/admin/controller/sale/order.php)
- [upload/admin/controller/sale/subscription.php](upload/admin/controller/sale/subscription.php)
- [upload/admin/language/en-gb/sale/order.php](upload/admin/language/en-gb/sale/order.php)
- [upload/admin/language/en-gb/sale/subscription.php](upload/admin/language/en-gb/sale/subscription.php)
- [upload/admin/model/sale/order.php](upload/admin/model/sale/order.php)
- [upload/admin/model/sale/returns.php](upload/admin/model/sale/returns.php)
- [upload/admin/model/sale/subscription.php](upload/admin/model/sale/subscription.php)
- [upload/admin/view/template/sale/order_info.twig](upload/admin/view/template/sale/order_info.twig)
- [upload/admin/view/template/sale/order_invoice.twig](upload/admin/view/template/sale/order_invoice.twig)
- [upload/admin/view/template/sale/order_shipping.twig](upload/admin/view/template/sale/order_shipping.twig)
- [upload/admin/view/template/sale/subscription_info.twig](upload/admin/view/template/sale/subscription_info.twig)
- [upload/catalog/controller/account/download.php](upload/catalog/controller/account/download.php)
- [upload/catalog/controller/account/order.php](upload/catalog/controller/account/order.php)
- [upload/catalog/controller/account/returns.php](upload/catalog/controller/account/returns.php)
- [upload/catalog/controller/account/reward.php](upload/catalog/controller/account/reward.php)
- [upload/catalog/controller/account/subscription.php](upload/catalog/controller/account/subscription.php)
- [upload/catalog/controller/account/transaction.php](upload/catalog/controller/account/transaction.php)
- [upload/catalog/controller/api/cart.php](upload/catalog/controller/api/cart.php)
- [upload/catalog/controller/api/customer.php](upload/catalog/controller/api/customer.php)
- [upload/catalog/controller/api/order.php](upload/catalog/controller/api/order.php)
- [upload/catalog/controller/api/payment_address.php](upload/catalog/controller/api/payment_address.php)
- [upload/catalog/controller/api/payment_method.php](upload/catalog/controller/api/payment_method.php)
- [upload/catalog/controller/api/shipping_address.php](upload/catalog/controller/api/shipping_address.php)
- [upload/catalog/controller/api/shipping_method.php](upload/catalog/controller/api/shipping_method.php)
- [upload/catalog/controller/api/subscription.php](upload/catalog/controller/api/subscription.php)
- [upload/catalog/controller/mail/affiliate.php](upload/catalog/controller/mail/affiliate.php)
- [upload/catalog/controller/mail/forgotten.php](upload/catalog/controller/mail/forgotten.php)
- [upload/catalog/controller/mail/gdpr.php](upload/catalog/controller/mail/gdpr.php)
- [upload/catalog/controller/mail/order.php](upload/catalog/controller/mail/order.php)
- [upload/catalog/controller/mail/register.php](upload/catalog/controller/mail/register.php)
- [upload/catalog/controller/mail/review.php](upload/catalog/controller/mail/review.php)
- [upload/catalog/controller/mail/transaction.php](upload/catalog/controller/mail/transaction.php)
- [upload/catalog/language/en-gb/account/order.php](upload/catalog/language/en-gb/account/order.php)
- [upload/catalog/language/en-gb/account/subscription.php](upload/catalog/language/en-gb/account/subscription.php)
- [upload/catalog/language/en-gb/api/payment_method.php](upload/catalog/language/en-gb/api/payment_method.php)
- [upload/catalog/language/en-gb/api/shipping_method.php](upload/catalog/language/en-gb/api/shipping_method.php)
- [upload/catalog/model/account/subscription.php](upload/catalog/model/account/subscription.php)
- [upload/catalog/model/checkout/order.php](upload/catalog/model/checkout/order.php)
- [upload/catalog/model/checkout/subscription.php](upload/catalog/model/checkout/subscription.php)
- [upload/system/helper/db_schema.php](upload/system/helper/db_schema.php)

</details>



Order Management in OpenCart is a comprehensive system designed to handle the entire lifecycle of customer orders from creation to fulfillment. This document explains the architecture, components, and workflows of the Order Management system, focusing on the administrative interface, the data model, and the REST API integration used for order manipulation.

## System Overview

The Order Management system allows store administrators to manage the complete sales cycle. Key capabilities include filtering orders, processing status updates, managing customer data associated with sales, and generating documentation like invoices and shipping lists.

```mermaid
flowchart TD
    subgraph "Order Management System"
        AdminOrder["Opencart\Admin\Controller\Sale\Order"]
        OrderModel["Opencart\Admin\Model\Sale\Order"]
        OrderView["sale/order_info.twig"]
        OrderAPI["Opencart\Catalog\Controller\Api\Order"]
        History["Order History Table"]
    end

    subgraph "Related Systems"
        Cart["Opencart\System\Library\Cart"]
        Customer["Opencart\Admin\Model\Customer\Customer"]
        Subscription["Opencart\Admin\Model\Sale\Subscription"]
    end

    DB_Order[("DB: order")]
    DB_Product[("DB: order_product")]

    AdminOrder <--> OrderModel
    AdminOrder --> OrderView
    OrderAPI <--> OrderModel
    OrderModel <--> DB_Order
    OrderModel <--> DB_Product
    
    Cart --> OrderAPI
    Customer --> OrderAPI
    OrderModel --> Subscription
    OrderModel --> History
```

Sources: [upload/admin/controller/sale/order.php:8-14](), [upload/admin/model/sale/order.php:10-25](), [upload/catalog/controller/api/order.php:10-16](), [upload/catalog/model/checkout/order.php:10-20]().

## Architecture

The system utilizes a split model approach. `Opencart\Catalog\Model\Checkout\Order` handles the creation and initial history of orders during the storefront checkout process, while `Opencart\Admin\Model\Sale\Order` provides the administrative CRUD operations and reporting tools.

### Key Controller Methods

| Class | Method | Description |
|-------|--------|-------------|
| `Admin\Controller\Sale\Order` | `index()` | Loads the order list with filters. [upload/admin/controller/sale/order.php:14-159]() |
| `Admin\Controller\Sale\Order` | `list()` | Returns the rendered HTML list for AJAX updates. [upload/admin/controller/sale/order.php:166-170]() |
| `Admin\Controller\Sale\Order` | `info()` | Displays the detailed order view and editor. [upload/admin/controller/sale/order.php:548-550]() |
| `Catalog\Controller\Api\Order` | `index()` | Router for order-related API calls (confirm, history_add, etc). [upload/catalog/controller/api/order.php:16-73]() |

### Data Flow: Order Creation (API)

The OpenCart admin order editor actually uses the Catalog API to modify orders. This ensures that the same business logic (tax calculation, shipping validation) is applied whether the order comes from the frontend or the admin panel.

```mermaid
sequenceDiagram
    participant Admin as Admin UI
    participant API as Catalog\Controller\Api\Order
    participant Cart as Catalog\Controller\Api\Cart
    participant Model as Catalog\Model\Checkout\Order
    participant DB as MySQL

    Admin->>API: call=product_add (POST data)
    API->>Cart: addProduct()
    Cart->>API: Success Response
    Admin->>API: call=confirm
    API->>Model: addOrder($data)
    Model->>DB: INSERT INTO `order`
    Model->>DB: INSERT INTO `order_product`
    API-->>Admin: order_id
```

Sources: [upload/catalog/controller/api/order.php:33-35](), [upload/catalog/controller/api/order.php:60-62](), [upload/catalog/model/checkout/order.php:92-93](), [upload/catalog/controller/api/cart.php:150-200]().

## Data Structure

The database schema for orders is highly normalized to track snapshots of products, options, and totals at the time of purchase, preventing future catalog changes from altering historical records.

### Database Tables
- **order**: Primary record containing customer details, totals, and status. [upload/system/helper/db_schema.php:1152-1270]()
- **order_product**: Snapshot of products purchased, including calculated tax and reward points. [upload/system/helper/db_schema.php:1316-1345]()
- **order_option**: Specific product options (e.g., Color: Red) selected for the order. [upload/system/helper/db_schema.php:1296-1314]()
- **order_total**: Breakdown of the final price (Sub-Total, Shipping, Taxes, Total). [upload/system/helper/db_schema.php:1370-1389]()
- **order_history**: Audit log of status changes and comments. [upload/system/helper/db_schema.php:1280-1294]()

Sources: [upload/system/helper/db_schema.php:1152-1389]().

## Order API Implementation

The `Catalog\Controller\Api\Order` class acts as a facade for the complex checkout sequence. It orchestrates calls to various sub-APIs to build a valid order state in the session before final confirmation.

### API Entry Points (`index` method)
The API uses a `call` parameter to route requests:
- `customer`: Sets the customer ID or guest info. [upload/catalog/controller/api/order.php:27-29]()
- `payment_address` / `shipping_address`: Sets address data in the session. [upload/catalog/controller/api/order.php:36-41]()
- `shipping_method` / `payment_method`: Validates and selects methods. [upload/catalog/controller/api/order.php:42-53]()
- `confirm`: The final step that persists the order to the database. [upload/catalog/controller/api/order.php:60-62]()

### Order Confirmation Logic
The `confirm()` method in the API performs extensive validation:
1. Validates that the cart is not empty. [upload/catalog/controller/api/order.php:360-362]()
2. Checks stock levels if `config_stock_checkout` is disabled. [upload/catalog/controller/api/cart.php:110-112]()
3. Ensures all required addresses and methods are set. [upload/catalog/controller/api/order.php:385-420]()
4. Calls `Model\Checkout\Order::addOrder` to persist data. [upload/catalog/controller/api/order.php:436-440]()

Sources: [upload/catalog/controller/api/order.php:16-73](), [upload/catalog/controller/api/order.php:347-440](), [upload/catalog/controller/api/cart.php:16-141]().

## Order History and Notifications

Updating an order status triggers the history system, which can optionally notify the customer via email.

### History Process
1. `Admin\Controller\Sale\Order::addHistory` is called via AJAX. [upload/admin/controller/sale/order.php:1052-1064]()
2. This triggers the Catalog API `history_add`. [upload/catalog/controller/api/order.php:63-65]()
3. The system uses an event-based mailer. `Catalog\Controller\Mail\Order::index` is often hooked to the `addHistory` method. [upload/catalog/controller/mail/order.php:12-19]()
4. If `notify` is true, an email is dispatched using the template `mail/order_add.twig` or `mail/order_edit.twig`. [upload/catalog/controller/mail/order.php:123-130]()

Sources: [upload/admin/controller/sale/order.php:1052-1064](), [upload/catalog/controller/mail/order.php:1-58]().

## Returns and Vouchers

OpenCart includes integrated systems for handling post-purchase actions.

- **Returns**: Managed via `Admin\Model\Sale\Returns`. Administrators can track faulty products, link them to original orders, and issue replacements or refunds.
- **Vouchers**: Purchased as products but handled as "Order Totals" during checkout. When an order with a voucher is confirmed, the system generates a unique code for future use.

Sources: [upload/admin/model/sale/returns.php:1-50](), [upload/admin/controller/sale/order.php:118-120]().

## Subscriptions within Orders

Orders can contain subscription products. These are linked via the `subscription_id` in the `order` table.

- When an order with a subscription is confirmed, the `Catalog\Model\Checkout\Subscription::addSubscription` method is called. [upload/catalog/model/checkout/subscription.php:58-85]()
- The subscription record tracks `date_next` (the next billing date) and `trial_remaining` cycles. [upload/catalog/model/checkout/subscription.php:60-75]()
- Admin management is handled via `Admin\Controller\Sale\Subscription`. [upload/admin/controller/sale/subscription.php:8-14]()

Sources: [upload/catalog/model/checkout/subscription.php:10-85](), [upload/admin/controller/sale/subscription.php:1-105]().

---

# Page: Product Catalog System

# Product Catalog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/catalog/product.php](upload/admin/controller/catalog/product.php)
- [upload/admin/model/catalog/attribute.php](upload/admin/model/catalog/attribute.php)
- [upload/admin/model/catalog/category.php](upload/admin/model/catalog/category.php)
- [upload/admin/model/catalog/download.php](upload/admin/model/catalog/download.php)
- [upload/admin/model/catalog/filter.php](upload/admin/model/catalog/filter.php)
- [upload/admin/model/catalog/information.php](upload/admin/model/catalog/information.php)
- [upload/admin/model/catalog/manufacturer.php](upload/admin/model/catalog/manufacturer.php)
- [upload/admin/model/catalog/option.php](upload/admin/model/catalog/option.php)
- [upload/admin/model/catalog/product.php](upload/admin/model/catalog/product.php)
- [upload/admin/model/catalog/subscription_plan.php](upload/admin/model/catalog/subscription_plan.php)
- [upload/admin/model/cms/article.php](upload/admin/model/cms/article.php)
- [upload/admin/model/cms/topic.php](upload/admin/model/cms/topic.php)
- [upload/admin/model/customer/custom_field.php](upload/admin/model/customer/custom_field.php)
- [upload/admin/model/customer/customer_group.php](upload/admin/model/customer/customer_group.php)
- [upload/admin/view/template/catalog/product_form.twig](upload/admin/view/template/catalog/product_form.twig)
- [upload/catalog/controller/information/contact.php](upload/catalog/controller/information/contact.php)
- [upload/catalog/controller/product/category.php](upload/catalog/controller/product/category.php)
- [upload/catalog/controller/product/compare.php](upload/catalog/controller/product/compare.php)
- [upload/catalog/controller/product/manufacturer.php](upload/catalog/controller/product/manufacturer.php)
- [upload/catalog/controller/product/product.php](upload/catalog/controller/product/product.php)
- [upload/catalog/controller/product/search.php](upload/catalog/controller/product/search.php)
- [upload/catalog/controller/product/special.php](upload/catalog/controller/product/special.php)
- [upload/catalog/model/catalog/product.php](upload/catalog/model/catalog/product.php)
- [upload/system/library/cart/cart.php](upload/system/library/cart/cart.php)

</details>



The Product Catalog System is the central engine of OpenCart, responsible for managing the lifecycle of products, categories, manufacturers, and attributes. It provides the administrative tools to define complex product structures and the frontend logic to display them to customers.

## System Overview

The system bridges the administrative backend with the customer-facing storefront through a series of specialized models and controllers.

### Code-to-Entity Mapping
The following diagram maps high-level catalog concepts to their primary implementing classes in the codebase.

```mermaid
flowchart LR
    subgraph "Natural Language Concepts"
        Product["Products"]
        Category["Categories"]
        Brand["Manufacturers"]
        Spec["Attributes"]
        Choice["Options"]
        Filter["Filters"]
    end

    subgraph "Code Entity Space (Admin)"
        A_Prod["Opencart\\Admin\\Model\\Catalog\\Product"]
        A_Cat["Opencart\\Admin\\Model\\Catalog\\Category"]
        A_Man["Opencart\\Admin\\Model\\Catalog\\Manufacturer"]
        A_Attr["Opencart\\Admin\\Model\\Catalog\\Attribute"]
        A_Opt["Opencart\\Admin\\Model\\Catalog\\Option"]
        A_Filter["Opencart\\Admin\\Model\\Catalog\\Filter"]
    end

    subgraph "Code Entity Space (Catalog)"
        C_Prod["Opencart\\Catalog\\Model\\Catalog\\Product"]
        C_Cat["Opencart\\Catalog\\Model\\Catalog\\Category"]
        C_Man["Opencart\\Catalog\\Model\\Catalog\\Manufacturer"]
    end

    Product <--> A_Prod
    Category <--> A_Cat
    Brand <--> A_Man
    Spec <--> A_Attr
    Choice <--> A_Opt
    Filter <--> A_Filter

    A_Prod -.-> C_Prod
    A_Cat -.-> C_Cat
    A_Man -.-> C_Man
```
Sources: 
- [upload/admin/model/catalog/product.php:10-10]()
- [upload/catalog/model/catalog/product.php:10-10]()
- [upload/admin/model/catalog/category.php:10-10]()
- [upload/catalog/model/catalog/category.php:62-62]()
- [upload/admin/model/catalog/manufacturer.php]()
- [upload/catalog/model/catalog/manufacturer.php]()
- [upload/admin/model/catalog/attribute.php]()
- [upload/admin/model/catalog/option.php]()
- [upload/admin/model/catalog/filter.php:10-10]()

---

## Core Components

### 1. Admin Product Management
The admin system handles the creation and complex relationships of products. This includes the "Master/Variant" system where a master product acts as a template for multiple variations (e.g., different sizes or colors), each having its own SKU and stock level [upload/admin/model/catalog/product.php:58-61]().

**Key Features:**
*   **Data Persistence:** Managed via `addProduct` [upload/admin/model/catalog/product.php:58-58]() and `editProduct`.
*   **Relationship Mapping:** Links products to categories [upload/admin/model/catalog/product.php:81-86](), filters [upload/admin/model/catalog/product.php:89-93](), and stores [upload/admin/model/catalog/product.php:96-100]().
*   **Variant Overrides:** Uses JSON fields `variant` and `override` in the database to manage differences between master and variant products [upload/admin/model/catalog/product.php:59-59]().

For details, see [Admin Product Management](#5.1).

### 2. Frontend Product Display
The storefront controllers aggregate data from various models to render product pages and listing grids. The `Opencart\Catalog\Controller\Product\Product` class handles the main product view [upload/catalog/controller/product/product.php:8-8](), while `Opencart\Catalog\Controller\Product\Category` manages listing pages [upload/catalog/controller/product/category.php:8-8]().

**Key Features:**
*   **Price Pipeline:** Calculates final prices by checking for discounts [upload/catalog/model/catalog/product.php:25-25]() and specials [upload/catalog/model/catalog/product.php:27-38]().
*   **Breadcrumbs:** Dynamically generated based on the category path [upload/catalog/controller/product/product.php:51-102]().
*   **Stock Validation:** Performed during the display and "Add to Cart" actions [upload/system/library/cart/cart.php:82-85]().

For details, see [Frontend Product Display](#5.2).

### 3. CMS — Blog and Articles
OpenCart includes a built-in CMS for content marketing. It utilizes a similar MVC structure to the product catalog, allowing for hierarchical "Topics" (similar to categories) and "Articles" (similar to products) [upload/admin/model/cms/article.php:2-2]().

**Key Features:**
*   **Content Organization:** Articles can be assigned to multiple topics [upload/admin/controller/cms/article.php:2-2]().
*   **Engagement:** Supports a comment system with moderation [upload/admin/model/cms/article.php:2-2]().

For details, see [CMS — Blog and Articles](#5.3).

---

## Data Interaction Flow

The following diagram illustrates how a product request is fulfilled in the storefront, showing the interaction between the controller, models, and system libraries.

```mermaid
sequenceDiagram
    participant C as "Catalog\\Controller\\Product\\Product"
    participant M as "Catalog\\Model\\Catalog\\Product"
    participant DB as "Database"
    participant L as "System\\Library\\Cart\\Cart"

    C->>M: getProduct(product_id) [upload/catalog/controller/product/product.php:26-26]
    M->>DB: SELECT DISTINCT ... FROM product [upload/catalog/model/catalog/product.php:81-81]
    DB-->>M: Raw Row Data
    M->>M: Parse JSON variant/override [upload/catalog/model/catalog/product.php:86-87]
    M-->>C: Formatted Product Array
    
    Note over C,L: When Customer adds to cart
    C->>L: add(product_id, quantity, option) [upload/catalog/controller/checkout/cart.php:100-100]
    L->>DB: SELECT * FROM product_to_store [upload/system/library/cart/cart.php:82-82]
    L->>L: Calculate Option Price Prefixes [upload/system/library/cart/cart.php:118-134]
    L->>DB: INSERT INTO cart [upload/system/library/cart/cart.php:200-200]
```
Sources:
- [upload/catalog/model/catalog/product.php:80-96]()
- [upload/system/library/cart/cart.php:75-145]()
- [upload/catalog/controller/product/product.php:26-26]()

---

## Category Hierarchy and Paths
OpenCart uses a **Closure Table** pattern to manage hierarchical category data efficiently. This allows for complex nesting while maintaining fast retrieval of full paths for breadcrumbs and SEO URLs.

| Method | Purpose | File |
| :--- | :--- | :--- |
| `addPath()` | Inserts ancestor-descendant relationships | [upload/admin/model/catalog/category.php:49-49]() |
| `repairCategories()` | Rebuilds the path table to fix hierarchy errors | [upload/admin/model/catalog/category.php:182-182]() |
| `getCategory()` | Retrieves category details including meta tags | [upload/catalog/model/catalog/category.php:64-64]() |

Sources:
- [upload/admin/model/catalog/category.php:45-54]()
- [upload/catalog/controller/product/category.php:64-72]()

---

# Page: Admin Product Management

# Admin Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/catalog/attribute.php](upload/admin/controller/catalog/attribute.php)
- [upload/admin/controller/catalog/category.php](upload/admin/controller/catalog/category.php)
- [upload/admin/controller/catalog/download.php](upload/admin/controller/catalog/download.php)
- [upload/admin/controller/catalog/filter.php](upload/admin/controller/catalog/filter.php)
- [upload/admin/controller/catalog/information.php](upload/admin/controller/catalog/information.php)
- [upload/admin/controller/catalog/manufacturer.php](upload/admin/controller/catalog/manufacturer.php)
- [upload/admin/controller/catalog/option.php](upload/admin/controller/catalog/option.php)
- [upload/admin/controller/catalog/product.php](upload/admin/controller/catalog/product.php)
- [upload/admin/controller/catalog/review.php](upload/admin/controller/catalog/review.php)
- [upload/admin/controller/cms/article.php](upload/admin/controller/cms/article.php)
- [upload/admin/controller/cms/topic.php](upload/admin/controller/cms/topic.php)
- [upload/admin/language/en-gb/catalog/category.php](upload/admin/language/en-gb/catalog/category.php)
- [upload/admin/language/en-gb/catalog/information.php](upload/admin/language/en-gb/catalog/information.php)
- [upload/admin/language/en-gb/catalog/manufacturer.php](upload/admin/language/en-gb/catalog/manufacturer.php)
- [upload/admin/language/en-gb/catalog/product.php](upload/admin/language/en-gb/catalog/product.php)
- [upload/admin/language/en-gb/cms/article.php](upload/admin/language/en-gb/cms/article.php)
- [upload/admin/language/en-gb/cms/topic.php](upload/admin/language/en-gb/cms/topic.php)
- [upload/admin/model/catalog/attribute.php](upload/admin/model/catalog/attribute.php)
- [upload/admin/model/catalog/category.php](upload/admin/model/catalog/category.php)
- [upload/admin/model/catalog/download.php](upload/admin/model/catalog/download.php)
- [upload/admin/model/catalog/filter.php](upload/admin/model/catalog/filter.php)
- [upload/admin/model/catalog/information.php](upload/admin/model/catalog/information.php)
- [upload/admin/model/catalog/manufacturer.php](upload/admin/model/catalog/manufacturer.php)
- [upload/admin/model/catalog/option.php](upload/admin/model/catalog/option.php)
- [upload/admin/model/catalog/product.php](upload/admin/model/catalog/product.php)
- [upload/admin/model/catalog/review.php](upload/admin/model/catalog/review.php)
- [upload/admin/model/catalog/subscription_plan.php](upload/admin/model/catalog/subscription_plan.php)
- [upload/admin/model/cms/article.php](upload/admin/model/cms/article.php)
- [upload/admin/model/cms/topic.php](upload/admin/model/cms/topic.php)
- [upload/admin/model/customer/custom_field.php](upload/admin/model/customer/custom_field.php)
- [upload/admin/model/customer/customer_group.php](upload/admin/model/customer/customer_group.php)
- [upload/admin/view/template/catalog/product_form.twig](upload/admin/view/template/catalog/product_form.twig)
- [upload/admin/view/template/cms/article_form.twig](upload/admin/view/template/cms/article_form.twig)
- [upload/admin/view/template/cms/topic_form.twig](upload/admin/view/template/cms/topic_form.twig)

</details>



## Purpose and Scope

This document describes the Admin Product Management system in OpenCart, which enables store administrators to create, edit, delete, and manage product information. The system handles basic product data, variants, categories, attributes, options, images, SEO, and other product-related features.

For information about how products are displayed to customers, see [Frontend Product Display](5.2).

## System Overview

The Admin Product Management system follows OpenCart's MVC (Model-View-Controller) architecture and consists of:

1.  **Controller** - Handles HTTP requests and user interactions.
2.  **Model** - Manages data operations and business logic.
3.  **View** - Templates for displaying the user interface.

### Product Management Workflow

```mermaid
flowchart TB
    subgraph "Admin Interface"
        ProductList["catalog/product.list"]
        ProductForm["catalog/product.form"]
        ProductFilter["catalog/product.getList filters"]
    end
    
    subgraph "Controller Layer: Opencart\Admin\Controller\Catalog\Product"
        PC_index["index()"]
        PC_list["list()"]
        PC_getList["getList()"]
        PC_save["save()"]
        PC_delete["delete()"]
        PC_copy["copy()"]
    end
    
    subgraph "Model Layer: Opencart\Admin\Model\Catalog\Product"
        PM_add["addProduct()"]
        PM_edit["editProduct()"]
        PM_delete["deleteProduct()"]
        PM_copy["copyProduct()"]
        PM_get["getProduct()"]
    end
    
    subgraph "Database Tables"
        Product["oc_product"]
        ProductDescription["oc_product_description"]
        ProductToCategory["oc_product_to_category"]
        ProductImage["oc_product_image"]
    end
    
    ProductList --> PC_index
    ProductList --> PC_list
    ProductFilter --> PC_getList
    ProductForm --> PC_save
    
    PC_index --> PC_getList
    PC_save --> PM_add
    PC_save --> PM_edit
    PC_delete --> PM_delete
    PC_copy --> PM_copy
    
    PM_add --> Product
    PM_add --> ProductDescription
    PM_add --> ProductToCategory
    PM_add --> ProductImage
```

Sources:
- [upload/admin/controller/catalog/product.php:16-194]()
- [upload/admin/controller/catalog/product.php:212-495]()
- [upload/admin/model/catalog/product.php:58-191]()
- [upload/admin/model/catalog/product.php:241-392]()

## Core Components

### Product Controller

The `Opencart\Admin\Controller\Catalog\Product` class handles all HTTP requests related to product management.

| Method | Purpose |
| :--- | :--- |
| `index()` | Entry point that displays the product listing page and filter sidebar. [upload/admin/controller/catalog/product.php:16-194]() |
| `list()` | AJAX entry point for refreshing the product table. [upload/admin/controller/catalog/product.php:201-205]() |
| `getList()` | Formats product data for the Twig template, including image resizing via `tool/image`. [upload/admin/controller/catalog/product.php:212-495]() |
| `form()` | Renders the complex product form with multiple tabs. [upload/admin/controller/catalog/product.php:502-647]() |
| `save()` | Validates and persists product data using the Product Model. [upload/admin/controller/catalog/product.php:654-790]() |

Sources:
- [upload/admin/controller/catalog/product.php:10-790]()

### Product Model

The `Opencart\Admin\Model\Catalog\Product` class handles database persistence. It uses the `DB` library to execute queries against various `oc_product_*` tables.

```mermaid
classDiagram
    class ProductModel {
        +addProduct(array data) int
        +editProduct(int product_id, array data) void
        +copyProduct(int product_id) void
        +deleteProduct(int product_id) void
        +getProduct(int product_id) array
        +getProducts(array data) array
        +addVariant(int master_id, array data) int
        +editVariant(int master_id, int product_id, array data) void
    }
```

Sources:
- [upload/admin/model/catalog/product.php:10-58]()
- [upload/admin/model/catalog/product.php:58-191]()
- [upload/admin/model/catalog/product.php:241-392]()
- [upload/admin/model/catalog/product.php:519-642]()

## Product Data Structure

The product data structure is highly relational, spreading across multiple tables to support multi-language and multi-store environments.

### Core Product Data (`oc_product`)
The primary table stores non-translatable data.
- `master_id`: Used for the variant system. [upload/admin/model/catalog/product.php:59-59]()
- `model`: The product identifier. [upload/admin/model/catalog/product.php:59-59]()
- `variant`: JSON encoded variant data. [upload/admin/model/catalog/product.php:59-59]()
- `override`: JSON encoded override flags for variants. [upload/admin/model/catalog/product.php:59-59]()

### Multilingual Data (`oc_product_description`)
Stores translatable fields per `language_id`.
- `name`, `description`, `tag`, `meta_title`, `meta_description`, `meta_keyword`. [upload/admin/model/catalog/product.php:68-70]()

### Integration with Sub-systems
- **Categories**: Assigned via `oc_product_to_category`. [upload/admin/model/catalog/product.php:81-86]()
- **Filters**: Assigned via `oc_product_filter`. [upload/admin/model/catalog/product.php:89-93]()
- **Attributes**: Stored in `oc_product_attribute`. [upload/admin/model/catalog/product.php:117-128]()
- **Options**: Managed via `oc_product_option` and `oc_product_option_value`. [upload/admin/model/catalog/product.php:131-135]()

Sources:
- [upload/admin/model/catalog/product.php:58-191]()

## Product Management UI

### Product Form Tabs
The `product_form.twig` organizes data into several functional tabs.

| Tab | Content / Implementation |
| :--- | :--- |
| `General` | Language-specific fields (Name, Description, Meta). [upload/admin/view/template/catalog/product_form.twig:39-151]() |
| `Data` | Model, SKU, Price, Quantity, Shipping, Dimensions. [upload/admin/view/template/catalog/product_form.twig:153-324]() |
| `Links` | Manufacturer, Categories, Filters, Stores, Downloads. [upload/admin/view/template/catalog/product_form.twig:326-444]() |
| `Attribute` | Key-value pairs for technical specs. [upload/admin/view/template/catalog/product_form.twig:446-512]() |
| `Option` | Selectable choices (Size, Color) affecting price/stock. [upload/admin/view/template/catalog/product_form.twig:514-802]() |
| `Subscription` | Links to `subscription_plan`. [upload/admin/view/template/catalog/product_form.twig:804-866]() |
| `SEO` | Store-specific SEO keywords. [upload/admin/view/template/catalog/product_form.twig:993-1029]() |

Sources:
- [upload/admin/view/template/catalog/product_form.twig:24-37]()

## Master/Variant System

OpenCart 4 introduced a robust Master/Variant system. A "Master" product acts as a template, while "Variants" are distinct products linked via `master_id`.

- **Inheritance**: Variants inherit properties from the master product unless an "override" is set. [upload/admin/view/template/catalog/product_form.twig:17-19]()
- **Override Logic**: The UI uses `<x-switch>` components to toggle whether a specific field (like price or image) is unique to the variant or inherited. [upload/admin/view/template/catalog/product_form.twig:55-57]()
- **Implementation**: `addProduct()` and `editProduct()` handle the `variant` and `override` JSON fields. [upload/admin/model/catalog/product.php:59-59]()

Sources:
- [upload/admin/model/catalog/product.php:519-642]()
- [upload/admin/view/template/catalog/product_form.twig:53-58]()

## Associated Catalog Entities

### Categories
Managed by `Opencart\Admin\Controller\Catalog\Category`. It uses a **MySQL Hierarchical Data Closure Table Pattern** (`oc_category_path`) to manage parent-child relationships efficiently. [upload/admin/model/catalog/category.php:45-54]()

### Attributes and Options
- **Attributes**: Grouped characteristics (e.g., "Memory" group contains "8GB" attribute). [upload/admin/controller/catalog/attribute.php:112-115]()
- **Options**: Interactive choices that can modify the price, points, or weight of the product. [upload/admin/model/catalog/product.php:131-135]()

### Filters
Filters are grouped into `filter_group` entities. They are assigned to products and categories to provide faceted search on the frontend. [upload/admin/model/catalog/filter.php:31-47]()

### Manufacturers and Downloads
- **Manufacturers**: Linked via `manufacturer_id` in the product table. [upload/admin/model/catalog/manufacturer.php:199-211]()
- **Downloads**: Digital files linked to products via `oc_product_to_download`. [upload/admin/controller/catalog/download.php:112-119]()

Sources:
- [upload/admin/model/catalog/category.php:10-102]()
- [upload/admin/model/catalog/filter.php:10-47]()
- [upload/admin/controller/catalog/attribute.php:10-53]()
- [upload/admin/controller/catalog/download.php:10-53]()

## SEO URLs

Product SEO URLs are managed via the `Opencart\Admin\Model\Design\SeoUrl` model.
- During product save, the controller iterates through `product_seo_url` data for each store and language. [upload/admin/model/catalog/product.php:169-177]()
- Category SEO URLs are unique because they include the full keyword path of parent categories. [upload/admin/model/catalog/category.php:68-90]()

Sources:
- [upload/admin/model/catalog/product.php:169-177]()
- [upload/admin/model/catalog/category.php:68-90]()

---

# Page: Frontend Product Display

# Frontend Product Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/assets/framework/component.js](upload/assets/framework/component.js)
- [upload/assets/framework/component/price.js](upload/assets/framework/component/price.js)
- [upload/assets/framework/library/request.js](upload/assets/framework/library/request.js)
- [upload/catalog/controller/information/contact.php](upload/catalog/controller/information/contact.php)
- [upload/catalog/controller/product/category.php](upload/catalog/controller/product/category.php)
- [upload/catalog/controller/product/compare.php](upload/catalog/controller/product/compare.php)
- [upload/catalog/controller/product/manufacturer.php](upload/catalog/controller/product/manufacturer.php)
- [upload/catalog/controller/product/product.php](upload/catalog/controller/product/product.php)
- [upload/catalog/controller/product/search.php](upload/catalog/controller/product/search.php)
- [upload/catalog/controller/product/special.php](upload/catalog/controller/product/special.php)
- [upload/catalog/model/catalog/product.php](upload/catalog/model/catalog/product.php)
- [upload/catalog/view/javascript/catalog/product.js](upload/catalog/view/javascript/catalog/product.js)
- [upload/catalog/view/javascript/catalog/review.js](upload/catalog/view/javascript/catalog/review.js)
- [upload/catalog/view/javascript/catalog/thumb.js](upload/catalog/view/javascript/catalog/thumb.js)
- [upload/catalog/view/javascript/checkout/cart.js](upload/catalog/view/javascript/checkout/cart.js)
- [upload/catalog/view/javascript/checkout/payment_address.js](upload/catalog/view/javascript/checkout/payment_address.js)
- [upload/catalog/view/javascript/common/cart.js](upload/catalog/view/javascript/common/cart.js)
- [upload/catalog/view/stylesheet/stylesheet.css](upload/catalog/view/stylesheet/stylesheet.css)
- [upload/catalog/view/template/product/product.html](upload/catalog/view/template/product/product.html)
- [upload/system/library/cart/cart.php](upload/system/library/cart/cart.php)

</details>



## Purpose and Scope

This document describes the frontend product display system in OpenCart, which is responsible for presenting product information to customers in the storefront. It covers individual product pages, category listings, search results, manufacturer pages, and special offer displays. This section also details the `Cart` library's role in the pricing pipeline for products added to the customer's session.

## Product Display Architecture Overview

The frontend product display system follows OpenCart's MVC architecture where controllers handle the request processing, models retrieve data, and views render the output. Product display spans multiple controllers in the `Opencart\Catalog\Controller\Product` namespace.

### Code Entity Mapping: Natural Language to Code Space

The following diagram maps common frontend catalog concepts to their respective implementation classes and methods within the codebase.

```mermaid
graph TD
    subgraph "Code Entity Space"
        C_Prod["Controller\Product\Product::index()"]
        C_Cat["Controller\Product\Category::index()"]
        C_Man["Controller\Product\Manufacturer::info()"]
        C_Search["Controller\Product\Search::index()"]
        C_Special["Controller\Product\Special::index()"]
        M_Prod["Model\Catalog\Product"]
        L_Cart["Library\Cart\Cart"]
    end

    subgraph "Natural Language Space"
        P1["Product Page"] --> C_Prod
        P2["Category Listing"] --> C_Cat
        P3["Manufacturer Page"] --> C_Man
        P4["Search Results"] --> C_Search
        P5["Special Offers"] --> C_Special
        D1["Database Retrieval (Single)"] -- "getProduct()" --> M_Prod
        D2["Database Retrieval (Multiple)"] -- "getProducts()" --> M_Prod
        D3["Database Retrieval (Specials)"] -- "getSpecials()" --> M_Prod
        T1["Price Pipeline"] -- "getProducts()" --> L_Cart
    end

    C_Prod -.-> M_Prod
    C_Cat -.-> M_Prod
    C_Man -.-> M_Prod
    C_Search -.-> M_Prod
    C_Special -.-> M_Prod
```
Sources: [upload/catalog/controller/product/product.php:8-14](), [upload/catalog/controller/product/category.php:8-14](), [upload/catalog/controller/product/manufacturer.php:8-14](), [upload/catalog/controller/product/search.php:8-14](), [upload/catalog/controller/product/special.php:8-14](), [upload/catalog/model/catalog/product.php:10-80](), [upload/system/library/cart/cart.php:8-75]()

## Individual Product Display

The individual product page is managed by `Opencart\Catalog\Controller\Product\Product`. It aggregates data from the product model, including descriptions, images, options, and related products.

### Data Flow for Product Details

When a user visits a product page (e.g., `route=product/product&product_id=42`), the system executes the following logic:

1.  **Validation**: The controller checks for `product_id` in `this->request->get` [upload/catalog/controller/product/product.php:18-22]().
2.  **Model Loading**: It calls `model_catalog_product->getProduct($product_id)` [upload/catalog/controller/product/product.php:26](). This method retrieves product details, including calculated `discount`, `special`, `reward` points, and `reviews` count via subqueries [upload/catalog/model/catalog/product.php:81]().
3.  **Metadata**: Sets document title, description, and keywords using data from the `product_description` table [upload/catalog/controller/product/product.php:32-34]().
4.  **Pricing**: Calculates tax using `this->tax->calculate()` and checks if the customer is logged in if `config_customer_price` is enabled [upload/catalog/controller/product/product.php:336-351]().
5.  **Options & Variants**: Iterates through product options. If a product has a `master_id`, it is treated as a variant of a master product [upload/catalog/controller/product/product.php:363-401]().

Sources: [upload/catalog/controller/product/product.php:14-480](), [upload/catalog/model/catalog/product.php:80-96]()

## Product Listings and Search

Listing pages (Category, Manufacturer, Specials, and Search) share a common pattern of using `getProducts()` with filter arrays.

### The Listing Pipeline

```mermaid
sequenceDiagram
    participant C as Controller (Category/Search/Manufacturer/Special)
    participant M as Model\Catalog\Product
    participant T as Model\Tool\Image
    participant V as View (Twig Template)

    C->>M: getProducts($filter_data) OR getSpecials($filter_data)
    M-->>C: Array of Product Records
    loop For Each Product
        C->>T: resize($image, $width, $height)
        C->>C: Calculate Tax/Special Prices (using $this->tax->calculate())
        C->>V: Render Product Thumb (via product/thumb controller)
    end
```

### Category Listings
The `Opencart\Catalog\Controller\Product\Category::index()` method handles category product listings. It retrieves category information using `model_catalog_category->getCategory()` [upload/catalog/controller/product/category.php:64](), then fetches products belonging to that category using `model_catalog_product->getProducts()` with `filter_category_id` [upload/catalog/controller/product/category.php:186-196]().

### Manufacturer Pages
The `Opencart\Catalog\Controller\Product\Manufacturer::info()` method displays products by a specific manufacturer. It uses `model_catalog_manufacturer->getManufacturer()` [upload/catalog/controller/product/manufacturer.php:113]() and then `model_catalog_product->getProducts()` with `filter_manufacturer_id` [upload/catalog/controller/product/manufacturer.php:165-170]().

### Special Offers
The `Opencart\Catalog\Controller\Product\Special::index()` method lists products with special prices. It calls `model_catalog_product->getSpecials()` to retrieve these products [upload/catalog/controller/product/special.php:96]().

### Search Implementation
The search controller (`Opencart\Catalog\Controller\Product\Search::index()`) allows filtering by `search` (keyword), `tag`, `description`, and `category_id` [upload/catalog/controller/product/search.php:17-45](). It constructs a `$filter_data` array and passes it to `model_catalog_product->getProducts($filter_data)` [upload/catalog/controller/product/search.php:169-187]().

Sources: [upload/catalog/controller/product/category.php:186-196](), [upload/catalog/controller/product/manufacturer.php:165-170](), [upload/catalog/controller/product/special.php:96](), [upload/catalog/controller/product/search.php:168-187](), [upload/catalog/model/catalog/product.php:113-140]()

## Pricing and Cart Pipeline

The `Cart` library (`Opencart\System\Library\Cart\Cart`) is central to how product prices are calculated once added to a session. It handles the complexity of options, discounts, and taxes.

### Pricing Calculation Logic
The `getProducts()` method in the Cart library performs the following steps:
1.  **Session Sync**: Updates `session_id` for logged-in customers to ensure cart persistence [upload/system/library/cart/cart.php:54-60]().
2.  **Product Retrieval**: Fetches product details from the database, joining with `product_to_store` and `product_description` tables [upload/system/library/cart/cart.php:82]().
3.  **Option Processing**: Decodes JSON options and calculates price modifiers (prefix `+` or `-`) based on `product_option` and `product_option_value` data [upload/system/library/cart/cart.php:110-123](). It also checks stock status for options [upload/system/library/cart/cart.php:121-122]().
4.  **Variant Handling**: If a product has a `variant` (JSON string), it merges these into `product_options` [upload/system/library/cart/cart.php:95-101]().
5.  **Discount/Special Priority**:
    *   **Discount**: Checked via a subquery in the product model for specific quantities [upload/catalog/model/catalog/product.php:25]().
    *   **Special**: Checked for the current date range and customer group [upload/catalog/model/catalog/product.php:27-38]().
6.  **Final Total**: Returns an array containing `price`, `total` (price * quantity), and `tax_class_id` [upload/system/library/cart/cart.php:230-245]().

Sources: [upload/system/library/cart/cart.php:75-250](), [upload/catalog/model/catalog/product.php:24-43]()

## Comparison and Reviews

### Product Comparison
The `Opencart\Catalog\Controller\Product\Compare::index()` controller manages a list of product IDs stored in `this->session->data['compare']` [upload/catalog/controller/product/compare.php:14-234](). It displays product details, including attributes, in a side-by-side table. The `remove` GET parameter allows removing products from the comparison list [upload/catalog/controller/product/compare.php:21-30]().

### Product Reviews
Reviews are handled by the `Opencart\Catalog\Controller\Product\Review` controller.
*   **Listing**: The `info()` method fetches approved reviews for a given `product_id`.
*   **Submission**: The `write()` method validates `name`, `text`, and `rating` (1-5) before saving to the database. It also includes CAPTCHA validation if enabled.

Sources: [upload/catalog/controller/product/compare.php:14-50](), [upload/catalog/controller/product/review.php:1-50]()

## Common Frontend JavaScript

Frontend interactions like "Add to Cart" on product pages are handled by JavaScript.
The `upload/catalog/view/javascript/product.js` file contains the `Controller` for the product page. It uses `loader.request` to send AJAX requests, for example, to `checkout/cart.add` when a user clicks the "Add to Cart" button [upload/catalog/view/javascript/product.js:172-173](). This script also loads product data from `loader.storage('catalog/product-42')` [upload/catalog/view/javascript/product.js:27]().

The `upload/assets/framework/component.js` file exports the base `Controller` and `WebComponent` classes and imports various general and custom components, including `price.js` and `currency.js` [upload/assets/framework/component.js:1-24]().

Sources: [upload/catalog/view/javascript/product.js:1-200](), [upload/assets/framework/component.js:1-24]()

---

# Page: CMS — Blog and Articles

# CMS — Blog and Articles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/catalog/attribute.php](upload/admin/controller/catalog/attribute.php)
- [upload/admin/controller/catalog/category.php](upload/admin/controller/catalog/category.php)
- [upload/admin/controller/catalog/download.php](upload/admin/controller/catalog/download.php)
- [upload/admin/controller/catalog/filter.php](upload/admin/controller/catalog/filter.php)
- [upload/admin/controller/catalog/information.php](upload/admin/controller/catalog/information.php)
- [upload/admin/controller/catalog/manufacturer.php](upload/admin/controller/catalog/manufacturer.php)
- [upload/admin/controller/catalog/option.php](upload/admin/controller/catalog/option.php)
- [upload/admin/controller/catalog/review.php](upload/admin/controller/catalog/review.php)
- [upload/admin/controller/cms/article.php](upload/admin/controller/cms/article.php)
- [upload/admin/controller/cms/comment.php](upload/admin/controller/cms/comment.php)
- [upload/admin/controller/cms/topic.php](upload/admin/controller/cms/topic.php)
- [upload/admin/controller/common/pagination.php](upload/admin/controller/common/pagination.php)
- [upload/admin/language/en-gb/cms/comment.php](upload/admin/language/en-gb/cms/comment.php)
- [upload/admin/view/template/catalog/category.twig](upload/admin/view/template/catalog/category.twig)
- [upload/admin/view/template/catalog/information.twig](upload/admin/view/template/catalog/information.twig)
- [upload/admin/view/template/catalog/manufacturer.twig](upload/admin/view/template/catalog/manufacturer.twig)
- [upload/admin/view/template/catalog/subscription_plan.twig](upload/admin/view/template/catalog/subscription_plan.twig)
- [upload/admin/view/template/cms/article.twig](upload/admin/view/template/cms/article.twig)
- [upload/admin/view/template/cms/comment.twig](upload/admin/view/template/cms/comment.twig)
- [upload/admin/view/template/cms/comment_list.twig](upload/admin/view/template/cms/comment_list.twig)
- [upload/admin/view/template/cms/topic.twig](upload/admin/view/template/cms/topic.twig)
- [upload/admin/view/template/design/translation.twig](upload/admin/view/template/design/translation.twig)
- [upload/admin/view/template/tool/log.twig](upload/admin/view/template/tool/log.twig)
- [upload/catalog/controller/cms/comment.php](upload/catalog/controller/cms/comment.php)
- [upload/catalog/controller/common/pagination.php](upload/catalog/controller/common/pagination.php)
- [upload/catalog/controller/product/review.php](upload/catalog/controller/product/review.php)
- [upload/catalog/controller/product/thumb.php](upload/catalog/controller/product/thumb.php)
- [upload/catalog/language/en-gb/cms/comment.php](upload/catalog/language/en-gb/cms/comment.php)
- [upload/catalog/language/en-gb/product/review.php](upload/catalog/language/en-gb/product/review.php)
- [upload/catalog/model/cms/article.php](upload/catalog/model/cms/article.php)

</details>



The OpenCart CMS (Content Management System) provides a built-in infrastructure for managing long-form content, organized into articles and topics. It includes a complete commenting system with moderation workflows and anti-spam integration.

## System Architecture

The CMS is divided into two primary administrative entities: **Articles** (the content) and **Topics** (the taxonomy). These are surfaced in the catalog (frontend) via the `cms/blog` and `cms/article` routes.

### CMS Data Flow: Admin to Catalog

This diagram illustrates how content authored in the Admin context is persisted and subsequently retrieved by the Catalog context.

**Content Management Lifecycle**

```mermaid
graph TD
    subgraph "Admin Space (Management)"
        A["Admin Controller: cms/article.form"] -- "POST Data" --> B["Admin Model: cms/article.addArticle"]
        B -- "SQL INSERT" --> DB[("Database: oc_article")]
        C["Admin Controller: cms/topic.form"] -- "POST Data" --> D["Admin Model: cms/topic.addTopic"]
        D -- "SQL INSERT" --> DB
    end

    subgraph "Catalog Space (Display)"
        E["Catalog Controller: cms/blog"] -- "Request List" --> F["Catalog Model: cms/article.getArticles"]
        G["Catalog Controller: cms/blog.info"] -- "Request Item" --> H["Catalog Model: cms/article.getArticle"]
        F -- "SQL SELECT" --> DB
        H -- "SQL SELECT" --> DB
        H -- "Return Data" --> G
        G -- "Render" --> I["Twig Template: cms/blog_info"]
    end
```

Sources: `upload/admin/controller/cms/article.php`, `upload/catalog/model/cms/article.php`, `upload/admin/controller/cms/topic.php`.

---

## Article Management

Articles represent the core content units. Each article supports multi-language descriptions, SEO URL aliases, and assignment to multiple stores and topics.

### Key Functions (Admin Model)

The `Opencart\Admin\Model\Cms\Article` class handles article persistence:

| Function | Purpose | File Reference |
| :--- | :--- | :--- |
| `addArticle(data)` | Inserts a new article and handles related data (descriptions, SEO, topics). | [upload/admin/model/cms/article.php:11-100]() |
| `editArticle(article_id, data)` | Updates existing records and refreshes related mappings. | [upload/admin/model/cms/article.php:102-180]() |
| `getDescriptions(article_id)` | Retrieves multi-language content (title, description, meta tags). | [upload/admin/model/cms/article.php:244-258]() |
| `getTopics(article_id)` | Returns the topic IDs associated with a specific article. | [upload/admin/model/cms/article.php:306-320]() |

### Taxonomy (Topics)

Topics provide a flat categorization layer for articles. Unlike Categories (which use a hierarchical closure table pattern), Topics are simpler groupings.

*   **Model:** `Opencart\Admin\Model\Cms\Topic` handles `addTopic`, `editTopic`, and `deleteTopic` [upload/admin/model/cms/topic.php:10-150]().
*   **Controller:** `Opencart\Admin\Controller\Cms\Topic` manages the UI for topic lists and forms [upload/admin/controller/cms/topic.php:10-100]().

Sources: `upload/admin/model/cms/article.php`, `upload/admin/model/cms/topic.php`, `upload/admin/controller/cms/topic.php`.

---

## Commenting and Moderation

The CMS includes a robust commenting system located in `upload/catalog/controller/cms/comment.php`. It supports nested replies, likes/dislikes, and mandatory moderation based on store settings.

### Comment Submission Logic

The submission process uses a token-based approach (`comment_token`) to prevent cross-site request forgery and brute force automated submissions.

**Comment Processing Flow**

```mermaid
sequenceDiagram
    participant C as "Browser (Catalog)"
    participant Ctrl as "Catalog Controller (cms/comment.add)"
    participant M as "Catalog Model (cms/article)"
    participant S as "Session/Security"

    C->>Ctrl: "POST comment data + comment_token"
    Ctrl->>S: "Validate comment_token"
    Note over Ctrl: "Check if Customer Logged In"
    Ctrl->>Ctrl: "Validate Length (10-1000 chars)"
    
    alt "Anti-Spam Enabled"
        Ctrl->>Ctrl: "Check Captcha"
    end

    Ctrl->>M: "addComment(article_id, data)"
    M-->>Ctrl: "article_comment_id"
    Ctrl-->>C: "JSON Success (Message: 'Awaiting Approval')"
```

### Key Comment Features

1.  **Anti-Spam:** Integration with the system's Captcha extensions. The controller checks if the 'comment' page is enabled in `config_captcha_page` [upload/catalog/controller/cms/comment.php:92-96]().
2.  **Rating System:** Users can "Like" or "Dislike" comments. This is handled by `cms/comment.rate`, which verifies the `comment_token` before updating the database [upload/catalog/controller/cms/comment.php:50-51]().
3.  **Nested Replies:** Comments support a `parent_id`. The `getList` function fetches top-level comments and counts replies for each [upload/catalog/controller/cms/comment.php:149-170]().
4.  **Login Requirement:** If configured, the system generates a redirect URL to the login page that returns the user to the specific article after successful authentication [upload/catalog/controller/cms/comment.php:44]().

Sources: `upload/catalog/controller/cms/comment.php`, `upload/catalog/model/cms/article.php`.

---

## Technical Implementation Details

### SEO and Routing
Articles utilize the standard OpenCart SEO URL system. When an article is saved, the `design/seo_url` model is called to map the `article_id` to a keyword for a specific store and language [upload/admin/model/cms/article.php:65-75]().

### Article-to-Store Mapping
Multi-store support is implemented via the `oc_article_to_store` table. This allows content to be isolated to specific sub-domains or storefronts. The `addStore` and `getStores` methods in the admin model manage these relationships [upload/admin/model/cms/article.php:280-300]().

### Frontend Article Listing
The `Opencart\Catalog\Controller\Cms\Blog` controller handles the display logic.
*   **List View:** Retrieves a paginated list of articles filtered by `topic_id` if provided.
*   **Info View:** Displays the full article content and loads the comment sub-controller via `$this->load->controller('cms/comment')`.

Sources: `upload/admin/model/cms/article.php`, `upload/catalog/controller/cms/comment.php`.

---

# Page: Checkout Process

# Checkout Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/header.php](upload/admin/controller/common/header.php)
- [upload/admin/view/javascript/common.js](upload/admin/view/javascript/common.js)
- [upload/admin/view/stylesheet/stylesheet.css](upload/admin/view/stylesheet/stylesheet.css)
- [upload/admin/view/template/common/header.twig](upload/admin/view/template/common/header.twig)
- [upload/catalog/controller/account/address.php](upload/catalog/controller/account/address.php)
- [upload/catalog/controller/account/affiliate.php](upload/catalog/controller/account/affiliate.php)
- [upload/catalog/controller/account/edit.php](upload/catalog/controller/account/edit.php)
- [upload/catalog/controller/account/register.php](upload/catalog/controller/account/register.php)
- [upload/catalog/controller/account/wishlist.php](upload/catalog/controller/account/wishlist.php)
- [upload/catalog/controller/checkout/cart.php](upload/catalog/controller/checkout/cart.php)
- [upload/catalog/controller/checkout/checkout.php](upload/catalog/controller/checkout/checkout.php)
- [upload/catalog/controller/checkout/confirm.php](upload/catalog/controller/checkout/confirm.php)
- [upload/catalog/controller/checkout/payment_address.php](upload/catalog/controller/checkout/payment_address.php)
- [upload/catalog/controller/checkout/payment_method.php](upload/catalog/controller/checkout/payment_method.php)
- [upload/catalog/controller/checkout/register.php](upload/catalog/controller/checkout/register.php)
- [upload/catalog/controller/checkout/shipping_address.php](upload/catalog/controller/checkout/shipping_address.php)
- [upload/catalog/controller/checkout/shipping_method.php](upload/catalog/controller/checkout/shipping_method.php)
- [upload/catalog/controller/common/cart.php](upload/catalog/controller/common/cart.php)
- [upload/catalog/controller/common/header.php](upload/catalog/controller/common/header.php)
- [upload/catalog/model/checkout/cart.php](upload/catalog/model/checkout/cart.php)
- [upload/catalog/model/cms/antispam.php](upload/catalog/model/cms/antispam.php)
- [upload/catalog/model/cms/topic.php](upload/catalog/model/cms/topic.php)
- [upload/catalog/model/design/banner.php](upload/catalog/model/design/banner.php)
- [upload/catalog/model/design/layout.php](upload/catalog/model/design/layout.php)
- [upload/catalog/model/design/theme.php](upload/catalog/model/design/theme.php)
- [upload/catalog/model/design/translation.php](upload/catalog/model/design/translation.php)
- [upload/catalog/view/javascript/common.js](upload/catalog/view/javascript/common.js)
- [upload/catalog/view/template/checkout/cart.twig](upload/catalog/view/template/checkout/cart.twig)
- [upload/catalog/view/template/checkout/cart_list.twig](upload/catalog/view/template/checkout/cart_list.twig)
- [upload/catalog/view/template/checkout/checkout.twig](upload/catalog/view/template/checkout/checkout.twig)
- [upload/catalog/view/template/checkout/confirm.twig](upload/catalog/view/template/checkout/confirm.twig)
- [upload/catalog/view/template/checkout/payment_address.twig](upload/catalog/view/template/checkout/payment_address.twig)
- [upload/catalog/view/template/checkout/payment_method.twig](upload/catalog/view/template/checkout/payment_method.twig)
- [upload/catalog/view/template/checkout/register.twig](upload/catalog/view/template/checkout/register.twig)
- [upload/catalog/view/template/checkout/shipping_address.twig](upload/catalog/view/template/checkout/shipping_address.twig)
- [upload/catalog/view/template/checkout/shipping_method.twig](upload/catalog/view/template/checkout/shipping_method.twig)
- [upload/extension/opencart/catalog/controller/payment/bank_transfer.php](upload/extension/opencart/catalog/controller/payment/bank_transfer.php)
- [upload/extension/opencart/catalog/controller/payment/cheque.php](upload/extension/opencart/catalog/controller/payment/cheque.php)
- [upload/extension/opencart/catalog/controller/payment/cod.php](upload/extension/opencart/catalog/controller/payment/cod.php)
- [upload/extension/opencart/catalog/controller/payment/free_checkout.php](upload/extension/opencart/catalog/controller/payment/free_checkout.php)
- [upload/extension/opencart/catalog/model/payment/bank_transfer.php](upload/extension/opencart/catalog/model/payment/bank_transfer.php)
- [upload/extension/opencart/catalog/model/payment/cheque.php](upload/extension/opencart/catalog/model/payment/cheque.php)
- [upload/extension/opencart/catalog/model/payment/cod.php](upload/extension/opencart/catalog/model/payment/cod.php)
- [upload/extension/opencart/catalog/model/payment/free_checkout.php](upload/extension/opencart/catalog/model/payment/free_checkout.php)
- [upload/extension/opencart/catalog/model/total/coupon.php](upload/extension/opencart/catalog/model/total/coupon.php)
- [upload/extension/opencart/catalog/model/total/credit.php](upload/extension/opencart/catalog/model/total/credit.php)
- [upload/extension/opencart/catalog/model/total/handling.php](upload/extension/opencart/catalog/model/total/handling.php)
- [upload/extension/opencart/catalog/model/total/low_order_fee.php](upload/extension/opencart/catalog/model/total/low_order_fee.php)
- [upload/extension/opencart/catalog/model/total/reward.php](upload/extension/opencart/catalog/model/total/reward.php)
- [upload/extension/opencart/catalog/model/total/shipping.php](upload/extension/opencart/catalog/model/total/shipping.php)
- [upload/extension/opencart/catalog/model/total/sub_total.php](upload/extension/opencart/catalog/model/total/sub_total.php)
- [upload/extension/opencart/catalog/model/total/tax.php](upload/extension/opencart/catalog/model/total/tax.php)
- [upload/extension/opencart/catalog/model/total/total.php](upload/extension/opencart/catalog/model/total/total.php)
- [upload/system/vendor.php](upload/system/vendor.php)

</details>



This document details the checkout process in OpenCart, covering the complete flow from shopping cart to order confirmation. The checkout process is a critical component of the e-commerce platform that handles customer registration/login, address collection, shipping and payment method selection, and order creation.

## 1. Checkout Process Overview

The OpenCart checkout process consists of a series of steps that customers must complete to place an order. The system is designed to be flexible and can be configured to accommodate different business requirements.

```mermaid
flowchart TD
    A["Cart Page (checkout/cart)"] --> B{"Customer Logged In?"}
    B -- "No" --> C["Customer Login or Registration (checkout/register)"]
    B -- "Yes" --> D["Payment Address (checkout/payment_address)"]
    C --> D
    D --> E{"Shipping Required?"}
    E -- "Yes" --> F["Shipping Address (checkout/shipping_address)"]
    E -- "No" --> H
    F --> G["Shipping Method Selection (checkout/shipping_method)"]
    G --> H["Payment Method Selection (checkout/payment_method)"]
    H --> I["Order Confirmation (checkout/confirm)"]
    I --> J["Order Success"]
```

The checkout flow is controlled by the main checkout controller which loads different components based on the user's progress through the checkout process.

Sources:
- [upload/catalog/controller/checkout/checkout.php:1-78]()
- [upload/catalog/view/template/checkout/checkout.twig:1-39]()

## 2. Checkout Entry Point

The main controller that orchestrates the checkout process is `Opencart\Catalog\Controller\Checkout\Checkout`. This controller validates the cart and loads the appropriate components for each step.

### Code Entity Space Mapping

| Component | Controller Class | Key Function |
| :--- | :--- | :--- |
| **Registration** | `Opencart\Catalog\Controller\Checkout\Register` | `index()`, `save()` |
| **Payment Address** | `Opencart\Catalog\Controller\Checkout\PaymentAddress` | `index()`, `save()` |
| **Shipping Address** | `Opencart\Catalog\Controller\Checkout\ShippingAddress` | `index()`, `save()` |
| **Shipping Method** | `Opencart\Catalog\Controller\Checkout\ShippingMethod` | `getMethods()`, `save()` |
| **Payment Method** | `Opencart\Catalog\Controller\Checkout\PaymentMethod` | `getMethods()`, `save()` |
| **Confirm** | `Opencart\Catalog\Controller\Checkout\Confirm` | `index()`, `confirm()` |

The checkout controller performs key validations before allowing checkout:
- Verifies that the cart has products via `$this->cart->hasProducts()` [upload/catalog/controller/checkout/checkout.php:40]().
- Checks product stock availability via `$this->cart->hasStock()` [upload/catalog/controller/checkout/checkout.php:44]().
- Ensures minimum quantity requirements are met via `$this->cart->hasMinimum()` [upload/catalog/controller/checkout/checkout.php:48]().

Sources:
- [upload/catalog/controller/checkout/checkout.php:40-66]()
- [upload/catalog/controller/checkout/register.php:10-16]()
- [upload/catalog/controller/checkout/confirm.php:10-16]()

## 3. Customer Authentication and Registration

### 3.1 Registration and Guest Checkout
The `checkout/register` controller handles both account creation and guest checkout. It checks if guest checkout is allowed based on `config_checkout_guest` and whether the cart contains downloads or subscriptions [upload/catalog/controller/checkout/register.php:26]().

```mermaid
flowchart LR
    subgraph "checkout/register.php"
    Save["save()"]
    Validate["Validation Logic"]
    end
    
    subgraph "Session & DB"
    Sess["$this->session->data['customer']"]
    DBCust["Table: oc_customer"]
    end

    Save -->|Validate| Validate
    Validate -->|Success| Sess
    Validate -->|If Register| DBCust
```

Sources:
- [upload/catalog/controller/checkout/register.php:26-31]()
- [upload/catalog/controller/checkout/register.php:126-140]()
- [upload/catalog/view/template/checkout/register.twig:6-17]()

## 4. Address Management

OpenCart separates payment and shipping addresses. For physical products, both are required; for digital products, only payment is needed.

- **Payment Address**: Managed by `Opencart\Catalog\Controller\Checkout\PaymentAddress`. It allows selecting an existing address from the address book or adding a new one [upload/catalog/controller/checkout/payment_address.php:14-20]().
- **Shipping Address**: Managed by `Opencart\Catalog\Controller\Checkout\ShippingAddress`. It is only invoked if `$this->cart->hasShipping()` returns true [upload/catalog/controller/checkout/confirm.php:42]().

Sources:
- [upload/catalog/controller/checkout/payment_address.php:14-62]()
- [upload/catalog/controller/checkout/shipping_address.php:14-71]()

## 5. Shipping and Payment Methods

### 5.1 Shipping Method Selection
The `ShippingMethod` controller retrieves quotes from enabled shipping extensions.
1. `getMethods()` calls the `quote` method of each enabled shipping extension [upload/catalog/controller/checkout/shipping_method.php:66]().
2. `save()` stores the selected `shipping_method` in `$this->session->data` [upload/catalog/controller/checkout/shipping_method.php:126]().

### 5.2 Payment Method Selection
Similarly, `PaymentMethod` controller:
1. `getMethods()` filters available payment methods based on the payment address [upload/catalog/controller/checkout/payment_method.php:104]().
2. `save()` stores the selected `payment_method` and handles the "Agree to Terms" validation [upload/catalog/controller/checkout/payment_method.php:147]().

Sources:
- [upload/catalog/controller/checkout/shipping_method.php:35-77]()
- [upload/catalog/controller/checkout/payment_method.php:58-115]()
- [upload/catalog/view/template/checkout/payment_method.twig:1-20]()

## 6. Order Confirmation

The `Opencart\Catalog\Controller\Checkout\Confirm` controller is the final gate. It performs a comprehensive validation of the entire session state.

### 6.1 Final Validation Logic
The controller verifies:
- Customer session data [upload/catalog/controller/checkout/confirm.php:32]().
- Cart products, stock, and minimums [upload/catalog/controller/checkout/confirm.php:37]().
- Shipping address/method if shipping is required [upload/catalog/controller/checkout/confirm.php:42-51]().
- Payment address and method [upload/catalog/controller/checkout/confirm.php:60-67]().
- Agreement to store terms [upload/catalog/controller/checkout/confirm.php:70]().

### 6.2 Order Creation
If valid, the controller populates `$order_data` and interacts with `Opencart\Catalog\Model\Checkout\Order`.

```mermaid
sequenceDiagram
    participant C as checkout/confirm
    participant M as model/checkout/order
    participant DB as Database (oc_order)
    
    C->>C: Prepare $order_data (totals, products, addresses)
    C->>M: addOrder($order_data)
    M->>DB: INSERT INTO oc_order
    M-->>C: Returns order_id
    C->>C: Store order_id in Session
```

Sources:
- [upload/catalog/controller/checkout/confirm.php:16-88]()
- [upload/catalog/controller/checkout/confirm.php:91-283]()

## 7. Cart and Total Calculations

The checkout process relies on the `Cart` library and `checkout/cart` model to calculate totals.

- **Product Retrieval**: `Opencart\Catalog\Model\Checkout\Cart::getProducts()` handles the complex logic of fetching products, options, and applying discounts/specials [upload/catalog/model/checkout/cart.php:22-189]().
- **Totals Pipeline**: Order totals (subtotal, tax, shipping, total) are calculated by iterating through enabled "total" extensions [upload/catalog/controller/checkout/cart.php:185-195]().

Sources:
- [upload/catalog/model/checkout/cart.php:22-189]()
- [upload/catalog/system/library/cart/cart.php:75-150]()
- [upload/catalog/controller/checkout/cart.php:167-181]()

## 8. Subscription Handling

If the cart contains subscription products, the checkout enforces specific rules:
- **Registration**: Guest checkout is disabled if a subscription is present [upload/catalog/controller/checkout/register.php:26]().
- **Display**: Subscription trial and duration text is generated using the language system [upload/catalog/controller/checkout/cart.php:143-153]().
- **Order Data**: Subscription details are mapped into the order product data during the confirm step [upload/catalog/controller/checkout/confirm.php:263-270]().

Sources:
- [upload/catalog/controller/checkout/cart.php:143-153]()
- [upload/catalog/controller/checkout/register.php:26]()
- [upload/catalog/controller/checkout/confirm.php:263-270]()

---

# Page: Customer Management

# Customer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/authorize.php](upload/admin/controller/common/authorize.php)
- [upload/admin/controller/common/forgotten.php](upload/admin/controller/common/forgotten.php)
- [upload/admin/controller/common/login.php](upload/admin/controller/common/login.php)
- [upload/admin/controller/common/logout.php](upload/admin/controller/common/logout.php)
- [upload/admin/controller/cron/gdpr.php](upload/admin/controller/cron/gdpr.php)
- [upload/admin/controller/customer/customer.php](upload/admin/controller/customer/customer.php)
- [upload/admin/controller/customer/customer_approval.php](upload/admin/controller/customer/customer_approval.php)
- [upload/admin/controller/customer/gdpr.php](upload/admin/controller/customer/gdpr.php)
- [upload/admin/controller/mail/authorize.php](upload/admin/controller/mail/authorize.php)
- [upload/admin/controller/mail/gdpr.php](upload/admin/controller/mail/gdpr.php)
- [upload/admin/controller/marketing/affiliate.php](upload/admin/controller/marketing/affiliate.php)
- [upload/admin/controller/marketing/contact.php](upload/admin/controller/marketing/contact.php)
- [upload/admin/controller/marketing/coupon.php](upload/admin/controller/marketing/coupon.php)
- [upload/admin/controller/marketing/marketing.php](upload/admin/controller/marketing/marketing.php)
- [upload/admin/controller/sale/returns.php](upload/admin/controller/sale/returns.php)
- [upload/admin/controller/startup/authorize.php](upload/admin/controller/startup/authorize.php)
- [upload/admin/controller/startup/login.php](upload/admin/controller/startup/login.php)
- [upload/admin/controller/startup/permission.php](upload/admin/controller/startup/permission.php)
- [upload/admin/controller/tool/upload.php](upload/admin/controller/tool/upload.php)
- [upload/admin/controller/user/api.php](upload/admin/controller/user/api.php)
- [upload/admin/controller/user/profile.php](upload/admin/controller/user/profile.php)
- [upload/admin/controller/user/user.php](upload/admin/controller/user/user.php)
- [upload/admin/controller/user/user_permission.php](upload/admin/controller/user/user_permission.php)
- [upload/admin/language/en-gb/common/authorize.php](upload/admin/language/en-gb/common/authorize.php)
- [upload/admin/language/en-gb/common/forgotten.php](upload/admin/language/en-gb/common/forgotten.php)
- [upload/admin/language/en-gb/customer/customer.php](upload/admin/language/en-gb/customer/customer.php)
- [upload/admin/language/en-gb/customer/gdpr.php](upload/admin/language/en-gb/customer/gdpr.php)
- [upload/admin/language/en-gb/mail/authorize.php](upload/admin/language/en-gb/mail/authorize.php)
- [upload/admin/language/en-gb/mail/authorize_reset.php](upload/admin/language/en-gb/mail/authorize_reset.php)
- [upload/admin/language/en-gb/mail/gdpr_approve.php](upload/admin/language/en-gb/mail/gdpr_approve.php)
- [upload/admin/language/en-gb/mail/gdpr_delete.php](upload/admin/language/en-gb/mail/gdpr_delete.php)
- [upload/admin/language/en-gb/mail/gdpr_deny.php](upload/admin/language/en-gb/mail/gdpr_deny.php)
- [upload/admin/language/en-gb/mail/gdpr_export.php](upload/admin/language/en-gb/mail/gdpr_export.php)
- [upload/admin/language/en-gb/user/profile.php](upload/admin/language/en-gb/user/profile.php)
- [upload/admin/model/customer/customer.php](upload/admin/model/customer/customer.php)
- [upload/admin/model/user/user.php](upload/admin/model/user/user.php)
- [upload/admin/view/template/catalog/attribute_form.twig](upload/admin/view/template/catalog/attribute_form.twig)
- [upload/admin/view/template/catalog/category_form.twig](upload/admin/view/template/catalog/category_form.twig)
- [upload/admin/view/template/catalog/download_form.twig](upload/admin/view/template/catalog/download_form.twig)
- [upload/admin/view/template/catalog/filter_form.twig](upload/admin/view/template/catalog/filter_form.twig)
- [upload/admin/view/template/catalog/information_form.twig](upload/admin/view/template/catalog/information_form.twig)
- [upload/admin/view/template/catalog/manufacturer_form.twig](upload/admin/view/template/catalog/manufacturer_form.twig)
- [upload/admin/view/template/catalog/option_form.twig](upload/admin/view/template/catalog/option_form.twig)
- [upload/admin/view/template/catalog/review_form.twig](upload/admin/view/template/catalog/review_form.twig)
- [upload/admin/view/template/common/authorize.twig](upload/admin/view/template/common/authorize.twig)
- [upload/admin/view/template/common/authorize_reset.twig](upload/admin/view/template/common/authorize_reset.twig)
- [upload/admin/view/template/common/authorize_unlock.twig](upload/admin/view/template/common/authorize_unlock.twig)
- [upload/admin/view/template/common/forgotten.twig](upload/admin/view/template/common/forgotten.twig)
- [upload/admin/view/template/common/forgotten_reset.twig](upload/admin/view/template/common/forgotten_reset.twig)
- [upload/admin/view/template/common/login.twig](upload/admin/view/template/common/login.twig)
- [upload/admin/view/template/customer/custom_field_form.twig](upload/admin/view/template/customer/custom_field_form.twig)
- [upload/admin/view/template/customer/customer_approval_list.twig](upload/admin/view/template/customer/customer_approval_list.twig)
- [upload/admin/view/template/customer/customer_form.twig](upload/admin/view/template/customer/customer_form.twig)
- [upload/admin/view/template/customer/customer_group_form.twig](upload/admin/view/template/customer/customer_group_form.twig)
- [upload/admin/view/template/customer/gdpr_list.twig](upload/admin/view/template/customer/gdpr_list.twig)
- [upload/admin/view/template/design/banner_form.twig](upload/admin/view/template/design/banner_form.twig)
- [upload/admin/view/template/design/layout_form.twig](upload/admin/view/template/design/layout_form.twig)
- [upload/admin/view/template/localisation/geo_zone_form.twig](upload/admin/view/template/localisation/geo_zone_form.twig)
- [upload/admin/view/template/localisation/tax_class_form.twig](upload/admin/view/template/localisation/tax_class_form.twig)
- [upload/admin/view/template/mail/authorize.twig](upload/admin/view/template/mail/authorize.twig)
- [upload/admin/view/template/mail/authorize_reset.twig](upload/admin/view/template/mail/authorize_reset.twig)
- [upload/admin/view/template/mail/gdpr_approve.twig](upload/admin/view/template/mail/gdpr_approve.twig)
- [upload/admin/view/template/mail/gdpr_delete.twig](upload/admin/view/template/mail/gdpr_delete.twig)
- [upload/admin/view/template/mail/gdpr_deny.twig](upload/admin/view/template/mail/gdpr_deny.twig)
- [upload/admin/view/template/mail/gdpr_export.twig](upload/admin/view/template/mail/gdpr_export.twig)
- [upload/admin/view/template/marketing/affiliate_form.twig](upload/admin/view/template/marketing/affiliate_form.twig)
- [upload/admin/view/template/marketing/contact.twig](upload/admin/view/template/marketing/contact.twig)
- [upload/admin/view/template/marketing/coupon_form.twig](upload/admin/view/template/marketing/coupon_form.twig)
- [upload/admin/view/template/user/api_form.twig](upload/admin/view/template/user/api_form.twig)
- [upload/catalog/controller/account/account.php](upload/catalog/controller/account/account.php)
- [upload/catalog/controller/account/authorize.php](upload/catalog/controller/account/authorize.php)
- [upload/catalog/controller/account/forgotten.php](upload/catalog/controller/account/forgotten.php)
- [upload/catalog/controller/account/login.php](upload/catalog/controller/account/login.php)
- [upload/catalog/controller/account/password.php](upload/catalog/controller/account/password.php)
- [upload/catalog/controller/information/gdpr.php](upload/catalog/controller/information/gdpr.php)
- [upload/catalog/controller/mail/authorize.php](upload/catalog/controller/mail/authorize.php)
- [upload/catalog/controller/startup/authorize.php](upload/catalog/controller/startup/authorize.php)
- [upload/catalog/language/en-gb/account/account.php](upload/catalog/language/en-gb/account/account.php)
- [upload/catalog/language/en-gb/account/authorize.php](upload/catalog/language/en-gb/account/authorize.php)
- [upload/catalog/language/en-gb/account/forgotten.php](upload/catalog/language/en-gb/account/forgotten.php)
- [upload/catalog/language/en-gb/account/password.php](upload/catalog/language/en-gb/account/password.php)
- [upload/catalog/language/en-gb/account/register.php](upload/catalog/language/en-gb/account/register.php)
- [upload/catalog/language/en-gb/checkout/register.php](upload/catalog/language/en-gb/checkout/register.php)
- [upload/catalog/language/en-gb/information/contact.php](upload/catalog/language/en-gb/information/contact.php)
- [upload/catalog/language/en-gb/information/gdpr.php](upload/catalog/language/en-gb/information/gdpr.php)
- [upload/catalog/language/en-gb/mail/gdpr.php](upload/catalog/language/en-gb/mail/gdpr.php)
- [upload/catalog/model/account/address.php](upload/catalog/model/account/address.php)
- [upload/catalog/model/account/affiliate.php](upload/catalog/model/account/affiliate.php)
- [upload/catalog/model/account/customer.php](upload/catalog/model/account/customer.php)
- [upload/catalog/model/account/gdpr.php](upload/catalog/model/account/gdpr.php)
- [upload/catalog/model/account/returns.php](upload/catalog/model/account/returns.php)
- [upload/catalog/model/account/reward.php](upload/catalog/model/account/reward.php)
- [upload/catalog/model/account/transaction.php](upload/catalog/model/account/transaction.php)
- [upload/catalog/model/account/wishlist.php](upload/catalog/model/account/wishlist.php)
- [upload/catalog/model/catalog/review.php](upload/catalog/model/catalog/review.php)

</details>



The Customer Management system in OpenCart handles all aspects of customer data, including registration, account management, authentication, and administrative functions. This document details the technical architecture and key components of customer-related functionality in OpenCart.

## Purpose and Scope

This documentation covers the following aspects of the Customer Management system:

- Customer data structure and storage.
- Customer registration and account creation.
- Admin panel customer management capabilities.
- Customer account functionality (Wishlist, Rewards, Returns).
- Integration with checkout process.
- Customer authentication and security.
- GDPR and compliance tools.

## Customer Data Architecture

The Customer Management system is distributed across both admin and catalog (frontend) components, with models that handle the underlying data operations.

```mermaid
flowchart TB
    subgraph "Admin Interface"
        AdminCustomerController["CustomerController\nadmin/controller/customer/customer.php"]
        AdminCustomerModel["CustomerModel\nadmin/model/customer/customer.php"]
    end
    
    subgraph "Catalog Interface"
        AccountRegister["RegisterController\ncatalog/controller/account/register.php"]
        AccountLogin["LoginController\ncatalog/controller/account/login.php"]
        AccountAddress["AddressController\ncatalog/controller/account/address.php"]
        CatalogCustomerModel["CustomerModel\ncatalog/model/account/customer.php"]
    end
    
    subgraph "Database Tables"
        CustomerTable[("oc_customer")]
        AddressTable[("oc_address")]
        CustomerGroupTable[("oc_customer_group")]
        CustomerHistoryTable[("oc_customer_history")]
        CustomerIPTable[("oc_customer_ip")]
        CustomerRewardTable[("oc_customer_reward")]
        CustomerTransactionTable[("oc_customer_transaction")]
        CustomerWishlistTable[("oc_customer_wishlist")]
        CustomerLoginTable[("oc_customer_login")]
    end
    
    AdminCustomerController --> AdminCustomerModel
    AccountRegister --> CatalogCustomerModel
    AccountLogin --> CatalogCustomerModel
    AccountAddress --> CatalogCustomerModel
    
    AdminCustomerModel --> CustomerTable
    AdminCustomerModel --> AddressTable
    AdminCustomerModel --> CustomerHistoryTable
    AdminCustomerModel --> CustomerIPTable
    AdminCustomerModel --> CustomerRewardTable
    AdminCustomerModel --> CustomerTransactionTable
    
    CatalogCustomerModel --> CustomerTable
    CatalogCustomerModel --> AddressTable
    CatalogCustomerModel --> CustomerLoginTable
    CatalogCustomerModel --> CustomerIPTable
    CatalogCustomerModel --> CustomerWishlistTable
    
    CustomerTable --> CustomerGroupTable
```

Sources: 
- [upload/admin/controller/customer/customer.php:10-119]()
- [upload/catalog/model/account/customer.php:10-64]()

## Customer Data Structure

The main customer entity contains personal information, authentication details, and preferences. Password security is handled via `password_hash()` with the `PASSWORD_DEFAULT` algorithm.

```mermaid
classDiagram
    class Customer {
        customer_id: int
        customer_group_id: int
        store_id: int
        language_id: int
        firstname: string
        lastname: string
        email: string
        telephone: string
        password: string (Hashed)
        newsletter: bool
        status: bool
        safe: bool
        custom_field: json
        ip: string
        date_added: datetime
    }
    
    class Address {
        address_id: int
        customer_id: int
        firstname: string
        lastname: string
        company: string
        address_1: string
        address_2: string
        city: string
        postcode: string
        country_id: int
        zone_id: int
        custom_field: json
        default: bool
    }
    
    Customer "1" --> "*" Address: has
```

Sources:
- [upload/catalog/model/account/customer.php:40-54]()
- [upload/catalog/model/account/customer.php:90-92]()

## Customer Registration and Approval

The registration flow involves validation, persistence, and an optional approval step managed via the `oc_customer_approval` table.

### Registration Logic
When a customer registers, the system checks the `approval` flag of the assigned `customer_group_id`. If enabled, the customer's status is set to `0` and an entry is created in the approval model.

```mermaid
sequenceDiagram
    participant User
    participant RegisterController as catalog/controller/account/register
    participant CustomerModel as catalog/model/account/customer
    participant ApprovalModel as catalog/model/account/approval
    
    User->>RegisterController: Submit Form
    RegisterController->>CustomerModel: addCustomer(data)
    Note over CustomerModel: Hash Password
    CustomerModel->>CustomerModel: Check Customer Group Approval
    alt Approval Required
        CustomerModel->>ApprovalModel: addApproval(customer_id, 'customer')
        CustomerModel-->>RegisterController: customer_id (status=0)
    else No Approval
        CustomerModel-->>RegisterController: customer_id (status=1)
    end
```

Sources:
- [upload/catalog/model/account/customer.php:40-64]()
- [upload/admin/controller/customer/customer_approval.php:16-118]()

## Admin Customer Management

The Admin interface provides tools for manual overrides, credit management, and GDPR compliance.

### Customer Management Tools
| Tool | Implementation | File Reference |
| :--- | :--- | :--- |
| **Customer List** | `getList()` with filters for IP, email, and status. | [upload/admin/controller/customer/customer.php:137-241]() |
| **GDPR Requests** | Management of data deletion and export requests. | [upload/admin/controller/mail/gdpr.php]() |
| **Custom Fields** | JSON-encoded dynamic fields stored in `custom_field`. | [upload/catalog/model/account/customer.php:52-52]() |
| **Reward Points** | Management of `oc_customer_reward` entries. | [upload/catalog/model/account/customer.php:171-173]() |

### Administrative Configuration
Store-wide customer settings are managed in the main settings controller:
- **Login Display Prices**: `config_customer_price` determines if prices are visible to guests.
- **Max Login Attempts**: `config_login_attempts` controls brute-force protection.
- **Account Terms**: `config_account_id` links to an Information page for registration terms.

Sources:
- [upload/admin/controller/customer/customer.php:10-119]()
- [upload/admin/model/customer/customer.php:11-45]()
- [upload/admin/view/template/customer/customer_form.twig:1-1000]()

## Authentication and Security

### Frontend Login Flow
The `Login::login()` method performs several security checks before establishing a session:
1. **Brute Force**: Checks `getLoginAttempts()` against `config_login_attempts`.
2. **Approval**: Verifies the customer's `status` is active.
3. **Session Token**: Generates a `customer_token` for URL-based session persistence.

```mermaid
flowchart TD
    LoginReq["Login Request"] --> BruteCheck{"Brute Force Check\n(config_login_attempts)"}
    BruteCheck -->|Exceeded| ErrorAttempts["Error: Too many attempts"]
    BruteCheck -->|OK| Auth{"Verify Password\n(password_verify)"}
    Auth -->|Fail| LogAttempt["addLoginAttempt()"]
    Auth -->|Success| StatusCheck{"Customer Status == 1?"}
    StatusCheck -->|No| ErrorApproved["Error: Account needs approval"]
    StatusCheck -->|Yes| SessionStart["Create customer_token\nSet session->data['customer']"]
```

Sources:
- [upload/catalog/controller/account/login.php:108-150]()
- [upload/catalog/controller/account/login.php:157-168]()

### Security Features
- **Password Requirements**: Admin can configure minimum length and character complexity (uppercase, numbers, symbols).
- **Authorized Devices**: Tracks `oc_customer_authorize` to detect logins from new browsers/IPs.
- **IP Logging**: Every login records the IP via `addLogin()`.

Sources:
- [upload/catalog/controller/account/login.php:188-188]()
- [upload/admin/controller/common/authorize.php]()
- [upload/catalog/controller/account/authorize.php]()

## Account Functionality

### Address Book
Managed via `Opencart\Catalog\Model\Account\Address`. Customers can have multiple addresses, with one designated as `default`.
- [upload/catalog/model/account/address.php]()

### Wishlist
Authenticated customers have their wishlist persisted in the database (`oc_customer_wishlist`). If a guest adds items to a wishlist and then logs in, the session-based wishlist is migrated to the database.
- [upload/catalog/controller/account/login.php:177-185]()

### Returns
Returns are handled by `Opencart\Admin\Controller\Sale\Returns`. Administrators can define custom `return_status`, `return_action`, and `return_reason`.
- [upload/admin/controller/sale/returns.php:16-120]()

## Marketing and Affiliates
Customers can also act as affiliates. This is handled via the `oc_customer_affiliate` table.
- **Tracking**: Affiliates use a unique `tracking` code to identify referrals.
- **Payment**: Supports Cheque, PayPal, and Bank Transfer.

Sources:
- [upload/admin/controller/marketing/affiliate.php:102-118]()
- [upload/catalog/model/account/affiliate.php]()
- [upload/admin/view/template/marketing/affiliate_form.twig:1-1000]()

## GDPR and Privacy
OpenCart includes a GDPR toolset for handling data requests.
- **Policy Link**: `config_gdpr_id` defines the privacy policy page.
- **Request Management**: Admin can view and process requests for data export or account deletion.

Sources:
- [upload/admin/controller/mail/gdpr.php]()
- [upload/catalog/controller/information/gdpr.php]()

---

# Page: Store Configuration

# Store Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/localisation/country.php](upload/admin/controller/localisation/country.php)
- [upload/admin/controller/localisation/currency.php](upload/admin/controller/localisation/currency.php)
- [upload/admin/controller/localisation/language.php](upload/admin/controller/localisation/language.php)
- [upload/admin/controller/localisation/length_class.php](upload/admin/controller/localisation/length_class.php)
- [upload/admin/controller/localisation/location.php](upload/admin/controller/localisation/location.php)
- [upload/admin/controller/localisation/order_status.php](upload/admin/controller/localisation/order_status.php)
- [upload/admin/controller/localisation/return_action.php](upload/admin/controller/localisation/return_action.php)
- [upload/admin/controller/localisation/return_reason.php](upload/admin/controller/localisation/return_reason.php)
- [upload/admin/controller/localisation/return_status.php](upload/admin/controller/localisation/return_status.php)
- [upload/admin/controller/localisation/stock_status.php](upload/admin/controller/localisation/stock_status.php)
- [upload/admin/controller/localisation/tax_class.php](upload/admin/controller/localisation/tax_class.php)
- [upload/admin/controller/localisation/tax_rate.php](upload/admin/controller/localisation/tax_rate.php)
- [upload/admin/controller/localisation/weight_class.php](upload/admin/controller/localisation/weight_class.php)
- [upload/admin/controller/localisation/zone.php](upload/admin/controller/localisation/zone.php)
- [upload/admin/controller/setting/setting.php](upload/admin/controller/setting/setting.php)
- [upload/admin/controller/setting/store.php](upload/admin/controller/setting/store.php)
- [upload/admin/language/en-gb/setting/setting.php](upload/admin/language/en-gb/setting/setting.php)
- [upload/admin/language/en-gb/setting/store.php](upload/admin/language/en-gb/setting/store.php)
- [upload/admin/model/localisation/country.php](upload/admin/model/localisation/country.php)
- [upload/admin/model/localisation/currency.php](upload/admin/model/localisation/currency.php)
- [upload/admin/model/localisation/geo_zone.php](upload/admin/model/localisation/geo_zone.php)
- [upload/admin/model/localisation/language.php](upload/admin/model/localisation/language.php)
- [upload/admin/model/localisation/length_class.php](upload/admin/model/localisation/length_class.php)
- [upload/admin/model/localisation/location.php](upload/admin/model/localisation/location.php)
- [upload/admin/model/localisation/order_status.php](upload/admin/model/localisation/order_status.php)
- [upload/admin/model/localisation/return_action.php](upload/admin/model/localisation/return_action.php)
- [upload/admin/model/localisation/return_reason.php](upload/admin/model/localisation/return_reason.php)
- [upload/admin/model/localisation/return_status.php](upload/admin/model/localisation/return_status.php)
- [upload/admin/model/localisation/stock_status.php](upload/admin/model/localisation/stock_status.php)
- [upload/admin/model/localisation/subscription_status.php](upload/admin/model/localisation/subscription_status.php)
- [upload/admin/model/localisation/tax_class.php](upload/admin/model/localisation/tax_class.php)
- [upload/admin/model/localisation/tax_rate.php](upload/admin/model/localisation/tax_rate.php)
- [upload/admin/model/localisation/weight_class.php](upload/admin/model/localisation/weight_class.php)
- [upload/admin/model/localisation/zone.php](upload/admin/model/localisation/zone.php)
- [upload/admin/model/marketing/affiliate.php](upload/admin/model/marketing/affiliate.php)
- [upload/admin/model/marketing/coupon.php](upload/admin/model/marketing/coupon.php)
- [upload/admin/model/marketing/marketing.php](upload/admin/model/marketing/marketing.php)
- [upload/admin/model/setting/store.php](upload/admin/model/setting/store.php)
- [upload/admin/model/tool/backup.php](upload/admin/model/tool/backup.php)
- [upload/admin/view/template/setting/setting.twig](upload/admin/view/template/setting/setting.twig)
- [upload/admin/view/template/setting/store_form.twig](upload/admin/view/template/setting/store_form.twig)
- [upload/catalog/model/localisation/address_format.php](upload/catalog/model/localisation/address_format.php)
- [upload/catalog/model/localisation/country.php](upload/catalog/model/localisation/country.php)
- [upload/catalog/model/localisation/currency.php](upload/catalog/model/localisation/currency.php)
- [upload/catalog/model/localisation/geo_zone.php](upload/catalog/model/localisation/geo_zone.php)
- [upload/catalog/model/localisation/language.php](upload/catalog/model/localisation/language.php)
- [upload/catalog/model/localisation/location.php](upload/catalog/model/localisation/location.php)
- [upload/catalog/model/localisation/order_status.php](upload/catalog/model/localisation/order_status.php)
- [upload/catalog/model/localisation/return_reason.php](upload/catalog/model/localisation/return_reason.php)
- [upload/catalog/model/localisation/stock_status.php](upload/catalog/model/localisation/stock_status.php)
- [upload/catalog/model/localisation/subscription_status.php](upload/catalog/model/localisation/subscription_status.php)
- [upload/catalog/model/localisation/zone.php](upload/catalog/model/localisation/zone.php)
- [upload/catalog/model/marketing/coupon.php](upload/catalog/model/marketing/coupon.php)
- [upload/catalog/model/marketing/marketing.php](upload/catalog/model/marketing/marketing.php)

</details>



The Store Configuration system in OpenCart serves as the central hub for managing all settings that control store operation, appearance, and behavior. It implements a hierarchical design allowing for global default settings and store-specific overrides, enabling multi-store functionality from a single installation.

## Configuration Architecture

The architecture bridges the database storage layer with the core framework's `Registry` and `Config` classes.

### Configuration Data Flow

The following diagram illustrates how settings move from the database to the admin interface and into the system's runtime configuration.

```mermaid
graph TB
    subgraph "Database Layer"
        SettingTable["db_table: oc_setting"]
        StoreTable["db_table: oc_store"]
    end
    
    subgraph "Model Layer"
        SettingModel["Opencart\\Admin\\Model\\Setting\\Setting"]
        StoreModel["Opencart\\Admin\\Model\\Setting\\Store"]
    end
    
    subgraph "Core Engine"
        Config["Opencart\\System\\Library\\Config"]
        Registry["Opencart\\System\\Engine\\Registry"]
    end
    
    subgraph "Controller Layer"
        SettingController["Opencart\\Admin\\Controller\\Setting\\Setting"]
        StoreController["Opencart\\Admin\\Controller\\Setting\\Store"]
    end
    
    subgraph "View Layer"
        SettingView["setting/setting.twig"]
        StoreFormView["setting/store_form.twig"]
    end
    
    SettingTable --> SettingModel
    StoreTable --> StoreModel
    
    SettingModel --> Config
    StoreModel --> Config
    
    Config --> Registry
    
    Registry --> SettingController
    Registry --> StoreController
    
    SettingController --> SettingView
    StoreController --> StoreFormView
```
Sources: [upload/admin/controller/setting/setting.php:8-14](), [upload/admin/controller/setting/store.php:8-14](), [upload/admin/model/setting/store.php:10-14]()

### Settings Storage and Localisation

Configuration settings are stored in the `oc_setting` table. Settings are grouped by a `code` (usually `config`) and identified by a `key`. Localisation settings (Languages, Currencies, Countries) are managed via specific localisation models and controllers.

| Entity | Admin Controller | Admin Model |
| :--- | :--- | :--- |
| **Settings** | `setting/setting` | `setting/setting` |
| **Stores** | `setting/store` | `setting/store` |
| **Languages** | `localisation/language` | `localisation/language` |
| **Currencies** | `localisation/currency` | `localisation/currency` |
| **Countries** | `localisation/country` | `localisation/country` |
| **Zones** | `localisation/zone` | `localisation/zone` |

Sources: [upload/admin/controller/setting/setting.php:132-134](), [upload/admin/controller/localisation/country.php:2-8](), [upload/admin/model/localisation/language.php:10-14]()

## Core Controller Implementation

### Setting Controller (`setting/setting.php`)
The `Setting` controller manages the primary store configuration. It loads various models to populate dropdowns for themes, layouts, countries, and languages.

*   **index()**: Loads current configuration values into the `$data` array for the Twig template. It retrieves themes via `model_setting_extension->getExtensionsByType('theme')` [upload/admin/controller/setting/setting.php:53-55]() and languages via `model_localisation_language->getLanguages()` [upload/admin/controller/setting/setting.php:132-134]().
*   **save()**: Validates POST data and updates the database. It checks for required fields like `config_meta_title` [upload/admin/controller/setting/setting.php:500-506]() and `config_name` [upload/admin/controller/setting/setting.php:518-520]().

### Localisation Management
Localisation is handled by a suite of models that manage the geographical and linguistic context of the store.

```mermaid
sequenceDiagram
    participant C as "Setting Controller (admin/controller/setting/setting.php)"
    participant MLL as "Model Localisation Language (admin/model/localisation/language.php)"
    participant MLC as "Model Localisation Currency (admin/model/localisation/currency.php)"
    participant MLCO as "Model Localisation Country (admin/model/localisation/country.php)"
    participant DB as "Database"

    C->>MLL: getLanguages() [upload/admin/controller/setting/setting.php:132]()
    MLL->>DB: SELECT * FROM oc_language
    C->>MLC: getCurrencies() [upload/admin/controller/setting/setting.php:144]()
    MLC->>DB: SELECT * FROM oc_currency
    C->>MLCO: getCountries() [upload/admin/controller/setting/setting.php:104]()
    MLCO->>DB: SELECT * FROM oc_country
```
Sources: [upload/admin/controller/setting/setting.php:132-134](), [upload/admin/model/localisation/language.php:35-40](), [upload/admin/model/localisation/country.php:146-150](), [upload/admin/controller/setting/setting.php:144](), [upload/admin/controller/setting/setting.php:104]()

## Multi-Store Setup

OpenCart allows multiple frontend stores to be managed from one admin panel. Each store has its own entry in the `oc_store` table and its own set of configuration overrides in `oc_setting` where `store_id > 0`.

### Store Model Functions (`setting/store.php`)
*   **addStore(array $data)**: Creates a new store record and clones default layout routes and SEO URLs from the default store (ID 0) to the new store [upload/admin/model/setting/store.php:31-53]().
*   **deleteStore(int $store_id)**: Performs a cascading delete, removing layouts, store assignments for products/categories, and all related settings [upload/admin/model/setting/store.php:101-152]().

### Data Structure for Store Overrides
When a setting is saved for a specific store, the `store_id` column in the `oc_setting` table differentiates it from the default.
Sources: [upload/admin/model/setting/store.php:177-183](), [upload/admin/controller/setting/store.php:157-166]()

## Localisation Implementation Detail

### Language System
Adding a new language triggers a massive data duplication process to ensure that all translatable entities (categories, products, attributes, etc.) have a record for the new language ID.
*   **addLanguage()**: Iterates through models like `catalog/attribute`, `catalog/category`, and `localisation/country` to add descriptions for the new language [upload/admin/model/localisation/language.php:35-186]().

### Currency System
Currencies include a `code`, `symbol_left`, `symbol_right`, and `decimal_place`.
*   **Currency Engines**: The system supports external engines for automatic rate updates, retrieved via extension type `currency` [upload/admin/controller/setting/setting.php:144-159]().

### Geography (Countries and Zones)
*   **Countries**: Managed via `Model\Localisation\Country`. Stores ISO codes (2 and 3) and whether a postcode is required [upload/admin/model/localisation/country.php:35-38]().
*   **Zones**: Managed via `Model\Localisation\Zone`. Linked to countries via `country_id` [upload/admin/model/localisation/zone.php:33-36]().

Sources: [upload/admin/model/localisation/language.php:35-186](), [upload/admin/model/localisation/country.php:35-47](), [upload/admin/model/localisation/zone.php:33-45]()

## Summary of Configuration Keys

The `Setting` controller handles hundreds of keys. Significant groups include:
*   **General**: `config_name`, `config_owner`, `config_address`, `config_email` [upload/admin/controller/setting/setting.php:75-78]().
*   **Tax**: `config_tax` (display prices with tax), `config_tax_default` (store/shipping/payment address) [upload/admin/language/en-gb/setting/setting.php:107-109]().
*   **Account/Checkout**: `config_customer_group_id`, `config_checkout_guest`, `config_order_status_id` [upload/admin/controller/setting/setting.php:224-250]().
*   **Stock**: `config_stock_display`, `config_stock_checkout` [upload/admin/controller/setting/setting.php:285-288]().

Sources: [upload/admin/controller/setting/setting.php:75-288](), [upload/admin/language/en-gb/setting/setting.php:107-127]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/extension/analytics.php](upload/admin/controller/extension/analytics.php)
- [upload/admin/controller/extension/captcha.php](upload/admin/controller/extension/captcha.php)
- [upload/admin/controller/extension/currency.php](upload/admin/controller/extension/currency.php)
- [upload/admin/controller/extension/dashboard.php](upload/admin/controller/extension/dashboard.php)
- [upload/admin/controller/extension/feed.php](upload/admin/controller/extension/feed.php)
- [upload/admin/controller/extension/fraud.php](upload/admin/controller/extension/fraud.php)
- [upload/admin/controller/extension/module.php](upload/admin/controller/extension/module.php)
- [upload/admin/controller/extension/payment.php](upload/admin/controller/extension/payment.php)
- [upload/admin/controller/extension/report.php](upload/admin/controller/extension/report.php)
- [upload/admin/controller/extension/shipping.php](upload/admin/controller/extension/shipping.php)
- [upload/admin/controller/extension/theme.php](upload/admin/controller/extension/theme.php)
- [upload/admin/controller/extension/total.php](upload/admin/controller/extension/total.php)
- [upload/admin/controller/marketplace/api.php](upload/admin/controller/marketplace/api.php)
- [upload/admin/controller/marketplace/installer.php](upload/admin/controller/marketplace/installer.php)
- [upload/admin/controller/marketplace/marketplace.php](upload/admin/controller/marketplace/marketplace.php)
- [upload/admin/controller/startup/extension.php](upload/admin/controller/startup/extension.php)
- [upload/admin/language/en-gb/marketplace/api.php](upload/admin/language/en-gb/marketplace/api.php)
- [upload/admin/language/en-gb/marketplace/installer.php](upload/admin/language/en-gb/marketplace/installer.php)
- [upload/admin/language/en-gb/marketplace/marketplace.php](upload/admin/language/en-gb/marketplace/marketplace.php)
- [upload/admin/model/setting/extension.php](upload/admin/model/setting/extension.php)
- [upload/admin/view/template/marketplace/api.twig](upload/admin/view/template/marketplace/api.twig)
- [upload/admin/view/template/marketplace/installer.twig](upload/admin/view/template/marketplace/installer.twig)
- [upload/admin/view/template/marketplace/installer_extension.twig](upload/admin/view/template/marketplace/installer_extension.twig)
- [upload/admin/view/template/marketplace/marketplace_comment.twig](upload/admin/view/template/marketplace/marketplace_comment.twig)
- [upload/admin/view/template/marketplace/marketplace_info.twig](upload/admin/view/template/marketplace/marketplace_info.twig)
- [upload/admin/view/template/marketplace/marketplace_list.twig](upload/admin/view/template/marketplace/marketplace_list.twig)
- [upload/catalog/controller/startup/extension.php](upload/catalog/controller/startup/extension.php)
- [upload/system/storage/marketplace/oc_language_example.ocmod.zip](upload/system/storage/marketplace/oc_language_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip](upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_payment_example.ocmod.zip](upload/system/storage/marketplace/oc_payment_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_theme_example.ocmod.zip](upload/system/storage/marketplace/oc_theme_example.ocmod.zip)
- [upload/system/storage/marketplace/opencart.ocmod.zip](upload/system/storage/marketplace/opencart.ocmod.zip)

</details>



The Extension System in OpenCart provides a framework for extending core functionality without modifying base code. This system enables store owners to add new features, payment gateways, shipping methods, themes, and other enhancements through a standardized installation and management process. It integrates with the OpenCart Marketplace for discovering and downloading extensions while using a modification system to safely alter core behavior.

## Architecture Overview

The Extension System consists of several interconnected components that work together to provide a flexible extension framework. In OpenCart 4.x, extensions are physically isolated into the `extension/` directory and use namespaces for autoloading.

```mermaid
flowchart TD
    subgraph "Core Components"
        ExtManager["Extension Manager"]
        Installer["Extension Installer\n(Admin Controller Installer)"]
        Marketplace["Marketplace Integration\n(Admin Controller Marketplace)"]
        ModSystem["OCMOD Modification System\n(Modification Engine)"]
    end
    
    subgraph "Extension Types"
        Modules["Modules"]
        Payments["Payment Methods"]
        Shipping["Shipping Methods"]
        Totals["Order Totals"]
        Themes["Themes"]
        Languages["Language Packs"]
        Analytics["Analytics"]
        Reports["Reports"]
    end
    
    subgraph "Core Integration"
        Event["Event System"]
        Autoloader["Autoloader Registry"]
        Routes["Routes & Controllers"]
    end

    ExtManager --> Installer
    ExtManager --> Marketplace
    
    Installer --> Autoloader
    Installer --> ModSystem
    
    Installer --> Modules
    Installer --> Payments
    Installer --> Shipping
    
    Autoloader --> Routes
    Event --> Routes
```

Sources:
- [upload/admin/controller/marketplace/installer.php:8-53]()
- [upload/admin/controller/marketplace/marketplace.php:8-231]()
- [upload/admin/controller/extension/module.php:122-183]()

## Extension Storage and Registry

The Extension System uses a database-backed registry to track installed extensions, their files, and modifications. The `extension` table stores activated extension codes, while `extension_install` tracks metadata for packages uploaded via the installer.

```mermaid
flowchart TD
    subgraph "Database Tables"
        DB_EXT["oc_extension\n(type, code, extension)"]
        DB_INST["oc_extension_install\n(extension_id, code, version)"]
        DB_PATH["oc_extension_path\n(path)"]
    end
    
    subgraph "File System"
        DIR_EXT["DIR_EXTENSION\n(Physical extension files)"]
        DIR_STOR["DIR_STORAGE/marketplace/\n(Uploaded .ocmod.zip)"]
    end
    
    Installer["Installer Controller"] -->|"Reads"| DIR_STOR
    Installer -->|"Extracts to"| DIR_EXT
    Installer -->|"Writes to"| DB_EXT
    Installer -->|"Writes to"| DB_INST
    DB_INST -->|"Links to"| DB_PATH
```

Sources:
- [upload/admin/model/setting/extension.php:24-47]()
- [upload/admin/model/setting/extension.php:107-115]()
- [upload/admin/model/setting/extension.php:169-173]()
- [upload/admin/controller/marketplace/installer.php:90-139]()

## Marketplace Integration

The Extension System integrates with the OpenCart Marketplace API, allowing users to browse, purchase, and download extensions directly from the admin panel. Connection requires a valid OpenCart username and secret key configured in the Marketplace API settings. The `marketplace/marketplace` controller handles the display and interaction with the marketplace, fetching extension lists and details.

For details, see [Marketplace and Extension Installation](#9.1).

```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant MP as "Marketplace Controller\n(marketplace/marketplace)"
    participant API as "OpenCart API"
    participant Installer as "Installer Controller\n(marketplace/installer)"
    
    Admin->>MP: Browse (index)
    MP->>API: Signature Auth (config_opencart_username, config_opencart_secret)
    API-->>MP: Extension List JSON
    Admin->>MP: Download Extension
    MP->>API: Request Download URL
    API-->>MP: .ocmod.zip stream
    MP->>Installer: Trigger Refresh List
```

Sources:
- [upload/admin/controller/marketplace/marketplace.php:92-98]()
- [upload/admin/controller/marketplace/marketplace.php:244-270]()
- [upload/admin/view/template/marketplace/marketplace_info.twig:77-81]()
- [upload/admin/language/en-gb/marketplace/marketplace.php:75-77]()

## Extension Types

OpenCart supports various types of extensions categorized by their functional role. Each type typically has a corresponding management controller in `admin/controller/extension/`. These controllers manage the installation, uninstallation, and configuration of extensions within their respective categories.

| Extension Type | Purpose | Admin Management Controller |
|----------------|---------|-----------------------------|
| **Module** | General widgets and features | `Opencart\Admin\Controller\Extension\Module` [upload/admin/controller/extension/module.php:8-13]() |
| **Payment** | Payment gateway integrations | `Opencart\Admin\Controller\Extension\Payment` |
| **Shipping** | Shipping rate calculations | `Opencart\Admin\Controller\Extension\Shipping` |
| **Total** | Order total line items (tax, discount) | `Opencart\Admin\Controller\Extension\Total` |
| **Theme** | Visual templates and layouts | `Opencart\Admin\Controller\Extension\Theme` |
| **Analytics** | Tracking (Google Analytics, etc.) | `Opencart\Admin\Controller\Extension\Analytics` [upload/admin/controller/extension/analytics.php:8-13]() |
| **Feed** | Product data feeds (Google Shopping) | `Opencart\Admin/Controller/Extension/Feed` |
| **Captcha** | Spam prevention | `Opencart\Admin\Controller\Extension\Captcha` |
| **Currency** | Currency exchange rate updates | `Opencart\Admin\Controller\Extension\Currency` |
| **Dashboard** | Admin dashboard widgets | `Opencart\Admin\Controller\Extension\Dashboard` |
| **Fraud** | Fraud detection services | `Opencart\Admin\Controller\Extension\Fraud` |
| **Report** | Sales and customer reports | `Opencart\Admin\Controller\Extension\Report` |

Sources:
- [upload/admin/controller/extension/module.php:8-13]()
- [upload/admin/controller/extension/theme.php]()
- [upload/admin/controller/extension/analytics.php:8-13]()
- [upload/admin/controller/extension/feed.php]()
- [upload/admin/controller/extension/payment.php]()
- [upload/admin/controller/extension/shipping.php]()
- [upload/admin/controller/extension/captcha.php]()
- [upload/admin/controller/extension/total.php]()
- [upload/admin/controller/extension/fraud.php]()
- [upload/admin/controller/extension/dashboard.php]()
- [upload/admin/controller/extension/report.php]()
- [upload/admin/controller/extension/currency.php]()

## Extension Installation Process

The installation process involves uploading a `.ocmod.zip` package. The installer validates the `install.json` manifest, extracts files to the `extension/` directory, and registers the namespace in the autoloader.

1.  **Upload**: Files are sent to `marketplace/installer.upload` and stored in `DIR_STORAGE . 'marketplace/'` [upload/admin/controller/marketplace/installer.php:195-200]().
2.  **Validation**: The system checks for a valid `install.json` inside the zip, which contains metadata about the extension [upload/admin/controller/marketplace/installer.php:102-134]().
3.  **Registration**: The `install()` method in the specific extension type controller (e.g., `Module::install` [upload/admin/controller/extension/module.php:122-183](), `Analytics::install` [upload/admin/controller/extension/analytics.php:108-174]()) registers permissions and paths, and calls the extension's own `install` method if it exists.
4.  **Namespace Mapping**: The autoloader is updated to map the extension namespace to its physical directory, allowing the system to find and load extension classes [upload/admin/controller/extension/module.php:162-164]().

Sources:
- [upload/admin/controller/marketplace/installer.php:86-139]()
- [upload/admin/controller/extension/module.php:122-183]()
- [upload/admin/controller/extension/analytics.php:108-174]()
- [upload/admin/language/en-gb/marketplace/installer.php:31-32]()

## OCMOD Modification System

The OCMOD system allows extensions to modify core files virtually. Instead of editing files on disk, XML-based modifications are stored in the database and applied to a cached version of the files during execution. This ensures that core files remain untouched, simplifying updates and maintenance.

For details, see [OCMOD Modification System](#9.2).

Sources:
- [upload/admin/language/en-gb/marketplace/installer.php:13-13]()
- [upload/system/storage/marketplace/opencart.ocmod.zip:1-1]()
- [upload/system/storage/marketplace/oc_payment_example.ocmod.zip:1-1]()
- [upload/system/storage/marketplace/oc_theme_example.ocmod.zip]()
- [upload/system/storage/marketplace/oc_language_example.ocmod.zip]()
- [upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip]()

## Task System and Cron Jobs

Introduced in OpenCart 4.2, the Task System allows extensions to schedule background jobs. These tasks are registered and executed via `shell_exec` and typically managed through cron jobs. The system provides a UI in the marketplace section for managing these tasks.

For details, see [Task System and Cron Jobs](#9.3).

## Managing Extensions

Once installed, extensions appear in their respective category lists within the admin panel. The `marketplace/installer` controller provides the interface for managing uploaded extensions. Users can perform several actions:
-   **Install/Uninstall**: Register or unregister the extension in the `oc_extension` table [upload/admin/model/setting/extension.php:107-134](). This typically involves calling the extension's `install()` or `uninstall()` methods.
-   **Edit**: Access the extension's specific configuration form, usually found under `admin/controller/extension/<type>/<code>`. For example, `extension/module.php` handles module editing [upload/admin/controller/extension/module.php:79-80]().
-   **Delete**: Remove the installation record from `oc_extension_install` and delete the physical files from the server [upload/admin/controller/marketplace/installer.php:166-166]().

Sources:
- [upload/admin/controller/extension/module.php:92-101]()
- [upload/admin/model/setting/extension.php:133-140]()
- [upload/admin/view/template/marketplace/installer.twig:31-33]()
- [upload/admin/controller/marketplace/installer.php:164-166]()

---

# Page: Marketplace and Extension Installation

# Marketplace and Extension Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/marketplace/api.php](upload/admin/controller/marketplace/api.php)
- [upload/admin/controller/marketplace/installer.php](upload/admin/controller/marketplace/installer.php)
- [upload/admin/controller/marketplace/marketplace.php](upload/admin/controller/marketplace/marketplace.php)
- [upload/admin/controller/marketplace/promotion.php](upload/admin/controller/marketplace/promotion.php)
- [upload/admin/controller/startup/extension.php](upload/admin/controller/startup/extension.php)
- [upload/admin/language/en-gb/marketplace/api.php](upload/admin/language/en-gb/marketplace/api.php)
- [upload/admin/language/en-gb/marketplace/installer.php](upload/admin/language/en-gb/marketplace/installer.php)
- [upload/admin/language/en-gb/marketplace/marketplace.php](upload/admin/language/en-gb/marketplace/marketplace.php)
- [upload/admin/language/en-gb/marketplace/promotion.php](upload/admin/language/en-gb/marketplace/promotion.php)
- [upload/admin/model/setting/extension.php](upload/admin/model/setting/extension.php)
- [upload/admin/view/template/marketplace/api.twig](upload/admin/view/template/marketplace/api.twig)
- [upload/admin/view/template/marketplace/extension.twig](upload/admin/view/template/marketplace/extension.twig)
- [upload/admin/view/template/marketplace/installer.twig](upload/admin/view/template/marketplace/installer.twig)
- [upload/admin/view/template/marketplace/installer_extension.twig](upload/admin/view/template/marketplace/installer_extension.twig)
- [upload/admin/view/template/marketplace/marketplace_comment.twig](upload/admin/view/template/marketplace/marketplace_comment.twig)
- [upload/admin/view/template/marketplace/marketplace_extension.twig](upload/admin/view/template/marketplace/marketplace_extension.twig)
- [upload/admin/view/template/marketplace/marketplace_info.twig](upload/admin/view/template/marketplace/marketplace_info.twig)
- [upload/admin/view/template/marketplace/marketplace_list.twig](upload/admin/view/template/marketplace/marketplace_list.twig)
- [upload/admin/view/template/marketplace/promotion.twig](upload/admin/view/template/marketplace/promotion.twig)
- [upload/catalog/controller/startup/extension.php](upload/catalog/controller/startup/extension.php)
- [upload/extension/opencart/admin/controller/currency/ecb.php](upload/extension/opencart/admin/controller/currency/ecb.php)
- [upload/extension/opencart/admin/controller/currency/fixer.php](upload/extension/opencart/admin/controller/currency/fixer.php)
- [upload/extension/opencart/catalog/controller/currency/ecb.php](upload/extension/opencart/catalog/controller/currency/ecb.php)
- [upload/extension/opencart/catalog/controller/currency/fixer.php](upload/extension/opencart/catalog/controller/currency/fixer.php)
- [upload/install/controller/install/promotion.php](upload/install/controller/install/promotion.php)
- [upload/system/library/curl.php](upload/system/library/curl.php)
- [upload/system/storage/marketplace/oc_language_example.ocmod.zip](upload/system/storage/marketplace/oc_language_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip](upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_payment_example.ocmod.zip](upload/system/storage/marketplace/oc_payment_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_theme_example.ocmod.zip](upload/system/storage/marketplace/oc_theme_example.ocmod.zip)
- [upload/system/storage/marketplace/opencart.ocmod.zip](upload/system/storage/marketplace/opencart.ocmod.zip)

</details>



This document describes OpenCart's marketplace integration and extension installation system. It covers the process of browsing the marketplace, purchasing extensions, downloading packages, and the technical implementation of the installer.

## System Overview

The marketplace system bridges the local OpenCart installation with the central OpenCart extension repository. The installation process is handled by the `Installer` controller, which manages the lifecycle of an extension from upload/download to file deployment.

### Natural Language to Code Entity Mapping

The following diagram maps high-level marketplace concepts to the specific classes and methods that implement them.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Browse["Browse Marketplace"]
        Purchase["Purchase Extension"]
        Install["Install Package"]
        Manifest["Extension Metadata"]
    end

    subgraph "Code Entity Space"
        MarketplaceCtrl["Admin\\Controller\\Marketplace\\Marketplace"]
        InstallerCtrl["Admin\\Controller\\Marketplace\\Installer"]
        ExtensionModel["Admin\\Model\\Setting\\Extension"]
        InstallJson["install.json"]
    end

    Browse -.-> MarketplaceCtrl
    Purchase -.-> MarketplaceCtrl
    Install -.-> InstallerCtrl
    Manifest -.-> InstallJson
    InstallerCtrl --> ExtensionModel
```

Sources:
- [upload/admin/controller/marketplace/marketplace.php:8]()
- [upload/admin/controller/marketplace/installer.php:8]()
- [upload/admin/model/setting/extension.php:10]()

## Marketplace Integration

### API Authentication
The marketplace connects to `https://www.opencart.com/index.php?route=api/marketplace` using a signature-based authentication system. The store must be configured with an `opencart_username` and `opencart_secret` [upload/admin/controller/marketplace/marketplace.php:92-94]().

### Browsing and Filtering
The `Marketplace::index()` method handles the primary UI for browsing. It supports extensive filtering via the `getList()` method [upload/admin/controller/marketplace/marketplace.php:244-269]().

| Filter Parameter | Code Reference |
| :--- | :--- |
| **Category** | `filter_category` (theme, payment, shipping, module, etc.) [upload/admin/controller/marketplace/marketplace.php:101-156]() |
| **License** | `filter_license` (free, paid, purchased) [upload/admin/controller/marketplace/marketplace.php:159-184]() |
| **Sort** | `sort` (date_modified, rating, name, price) [upload/admin/controller/marketplace/marketplace.php:187-213]() |

Sources:
- [upload/admin/controller/marketplace/marketplace.php:14-230]()
- [upload/admin/language/en-gb/marketplace/marketplace.php:3-54]()

## Extension Installation Process

The installation process is centered around the `.ocmod.zip` package format.

### The `.ocmod.zip` Package Format
A valid OpenCart extension package must contain:
1. **`install.json`**: A manifest file containing extension metadata (name, code, version, author) [upload/admin/controller/marketplace/installer.php:102-134]().
2. **`upload/` directory**: Contains the files to be merged into the OpenCart root.
3. **`install.xml`** (Optional): OCMOD modification instructions.

An example of a `.ocmod.zip` file structure can be seen in `upload/system/storage/marketplace/opencart.ocmod.zip` or `upload/system/storage/marketplace/oc_payment_example.ocmod.zip`. These archives contain the necessary `install.json` and `upload/` directories.

Sources:
- [upload/admin/controller/marketplace/installer.php:102-134]()
- [upload/system/storage/marketplace/opencart.ocmod.zip]()
- [upload/system/storage/marketplace/oc_payment_example.ocmod.zip]()
- [upload/system/storage/marketplace/oc_theme_example.ocmod.zip]()
- [upload/system/storage/marketplace/oc_language_example.ocmod.zip]()
- [upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip]()

### Installation Data Flow
When a user triggers an installation, the `Installer::install()` method executes a multi-step process.

```mermaid
sequenceDiagram
    participant UI as "Installer UI"
    participant CTRL as "Admin\\Controller\\Marketplace\\Installer"
    participant ZIP as "ZipArchive"
    participant DB as "Admin\\Model\\Setting\\Extension"

    UI->>CTRL: install(extension_install_id)
    CTRL->>DB: getInstall(id)
    CTRL->>ZIP: open(DIR_STORAGE . 'marketplace/code.ocmod.zip')
    loop For each file in ZIP
        CTRL->>CTRL: Validate Path
        CTRL->>CTRL: Copy file to destination
        CTRL->>DB: addPath(extension_install_id, path)
    end
    CTRL->>CTRL: Execute install.sql (if exists)
    CTRL->>DB: editStatus(extension_install_id, 1)
    CTRL->>UI: Return Success JSON
```

Sources:
- [upload/admin/controller/marketplace/installer.php:333-639]()
- [upload/admin/model/setting/extension.php:217-230]()

### Key Installer Methods

| Method | File:Line | Description |
| :--- | :--- | :--- |
| `upload()` | [upload/admin/controller/marketplace/installer.php:189]() | Validates and moves uploaded `.ocmod.zip` files to `DIR_STORAGE . 'marketplace/'`. |
| `install()` | [upload/admin/controller/marketplace/installer.php:333]() | Extracts files from the zip and moves them to the system directories. |
| `uninstall()` | [upload/admin/controller/marketplace/installer.php:641]() | Uses tracked paths in `oc_extension_path` to delete installed files. |
| `delete()` | [upload/admin/controller/marketplace/installer.php:774]() | Deletes the `.ocmod.zip` package and the installation record. |
| `getList()` | [upload/admin/controller/marketplace/installer.php:71]() | Scans `DIR_STORAGE . 'marketplace/'` for new `.ocmod.zip` files and adds them to the `oc_extension_install` table if not already present. |

Sources:
- [upload/admin/controller/marketplace/installer.php:8-817]()
- [upload/admin/model/setting/extension.php:143-173]()

## Extension Management UI

The management interface is split between the Marketplace browser and the Extension Installer list.

### Extension Types
OpenCart categorizes extensions into specific types, which are managed via `Admin\Model\Setting\Extension`.
- **Analytics**
- **Captcha**
- **Dashboard**
- **Feed**
- **Fraud**
- **Module**
- **Payment**
- **Report**
- **Shipping**
- **Theme**
- **Total**

The `Extension::install()` method records the activation of a specific extension type and code in the `oc_extension` table [upload/admin/model/setting/extension.php:107-115]().

### Uninstallation Logic
Unlike "deleting," "uninstalling" an extension via the `Installer` controller specifically removes the files that were previously deployed. It retrieves the list of files associated with an `extension_install_id` from the database and deletes them from the filesystem [upload/admin/controller/marketplace/installer.php:690-710]().

Sources:
- [upload/admin/model/setting/extension.php:133-140]()
- [upload/admin/controller/marketplace/installer.php:71-182]()
- [upload/admin/view/template/marketplace/installer.twig:1-40]()

---

# Page: OCMOD Modification System

# OCMOD Modification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/design/translation.php](upload/admin/controller/design/translation.php)
- [upload/admin/controller/marketplace/api.php](upload/admin/controller/marketplace/api.php)
- [upload/admin/controller/marketplace/installer.php](upload/admin/controller/marketplace/installer.php)
- [upload/admin/controller/marketplace/marketplace.php](upload/admin/controller/marketplace/marketplace.php)
- [upload/admin/controller/startup/extension.php](upload/admin/controller/startup/extension.php)
- [upload/admin/language/en-gb/design/translation.php](upload/admin/language/en-gb/design/translation.php)
- [upload/admin/language/en-gb/marketplace/api.php](upload/admin/language/en-gb/marketplace/api.php)
- [upload/admin/language/en-gb/marketplace/installer.php](upload/admin/language/en-gb/marketplace/installer.php)
- [upload/admin/language/en-gb/marketplace/marketplace.php](upload/admin/language/en-gb/marketplace/marketplace.php)
- [upload/admin/model/customer/customer_approval.php](upload/admin/model/customer/customer_approval.php)
- [upload/admin/model/customer/gdpr.php](upload/admin/model/customer/gdpr.php)
- [upload/admin/model/design/translation.php](upload/admin/model/design/translation.php)
- [upload/admin/model/report/online.php](upload/admin/model/report/online.php)
- [upload/admin/model/setting/extension.php](upload/admin/model/setting/extension.php)
- [upload/admin/view/template/marketplace/api.twig](upload/admin/view/template/marketplace/api.twig)
- [upload/admin/view/template/marketplace/installer.twig](upload/admin/view/template/marketplace/installer.twig)
- [upload/admin/view/template/marketplace/installer_extension.twig](upload/admin/view/template/marketplace/installer_extension.twig)
- [upload/admin/view/template/marketplace/marketplace_comment.twig](upload/admin/view/template/marketplace/marketplace_comment.twig)
- [upload/admin/view/template/marketplace/marketplace_info.twig](upload/admin/view/template/marketplace/marketplace_info.twig)
- [upload/admin/view/template/marketplace/marketplace_list.twig](upload/admin/view/template/marketplace/marketplace_list.twig)
- [upload/catalog/controller/startup/extension.php](upload/catalog/controller/startup/extension.php)
- [upload/system/storage/marketplace/oc_language_example.ocmod.zip](upload/system/storage/marketplace/oc_language_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip](upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_payment_example.ocmod.zip](upload/system/storage/marketplace/oc_payment_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_theme_example.ocmod.zip](upload/system/storage/marketplace/oc_theme_example.ocmod.zip)
- [upload/system/storage/marketplace/opencart.ocmod.zip](upload/system/storage/marketplace/opencart.ocmod.zip)

</details>



## Purpose and Scope

The OCMOD Modification System is OpenCart's native virtual file override mechanism. It allows developers to modify core functionality by defining XML-based search-and-replace operations. Instead of altering original source code, the system generates modified versions of files in a dedicated storage directory, ensuring that the core remains untouched and upgradable.

This page covers the technical implementation of the modification engine, the database schema for storing modifications, the integration with the extension installer, and the refresh lifecycle.

## Architecture and Data Flow

OCMOD operates by intercepting file access. When a modification is "refreshed," the system parses XML instructions, applies them to the original core files, and saves the output to `DIR_STORAGE . 'modification/'`.

### Modification Logic Flow
The following diagram illustrates how an extension's XML moves from the installer into the active system cache.

```mermaid
flowchart TD
    subgraph "Extension Package (.ocmod.zip)"
        XML["install.xml"]
        JSON["install.json"]
    end

    subgraph "Admin Context (Code Entity Space)"
        InstallerC["Opencart\Admin\Controller\Marketplace\Installer"]
        ModelExt["Opencart\Admin\Model\Setting\Extension"]
        ModelMod["Opencart\Admin\Model\Setting\Modification"]
    end

    subgraph "Persistence Layer"
        DB_Ext["oc_extension_install"]
        DB_Mod["oc_modification"]
    end

    subgraph "Storage Layer"
        ModCache["DIR_STORAGE/modification/"]
    end

    XML -->|upload| InstallerC
    InstallerC -->|addInstall| ModelExt
    ModelExt -->|INSERT| DB_Ext
    InstallerC -->|addModification| ModelMod
    ModelMod -->|addModification| DB_Mod
    
    AdminAction["Refresh Button"] -->|trigger| ModelMod
    ModelMod -->|Read XML| DB_Mod
    ModelMod -->|Write Modified Files| ModCache
```
Sources: [upload/admin/controller/marketplace/installer.php:90-139](), [upload/admin/model/setting/extension.php:169-173]()

## Technical Implementation

### The Modification Model
The core logic for managing the modification lifecycle resides in the Admin Modification model. It handles the CRUD operations for the `oc_modification` table and the logic for clearing the modification cache.

Key methods include:
*   `addModification(data)`: Persists the XML and metadata to the database [upload/admin/model/setting/modification.php:12-30]().
*   `deleteModification(modification_id)`: Removes the record, typically triggered during extension uninstallation [upload/admin/model/setting/modification.php:48-52]().
*   `editStatus(modification_id, status)`: Enables or disables a specific modification without deleting it [upload/admin/model/setting/modification.php:62-66]().

Sources: [upload/admin/model/setting/modification.php]()

### Database Schema (`oc_modification`)
Modifications are identified by a unique `code` and linked to an installation record.

| Field | Type | Description |
| :--- | :--- | :--- |
| `modification_id` | INT | Primary Key |
| `extension_install_id` | INT | Link to `oc_extension_install` |
| `name` | VARCHAR | Human-readable name |
| `code` | VARCHAR | Unique identifier (e.g., `my_extension_fix`) |
| `author` | VARCHAR | Developer name |
| `version` | VARCHAR | Semantic version |
| `xml` | TEXT | The raw OCMOD XML content |
| `status` | TINYINT | Active (1) or Inactive (0) |

Sources: [upload/admin/model/setting/modification.php:115-125]()

## Integration with Installer

The `Installer` controller manages the ingestion of OCMOD files. When a `.ocmod.zip` is uploaded, the system extracts the `install.json` to identify the extension and looks for an `install.xml` file.

### Installation Sequence
1.  **Upload**: The file is moved to `DIR_STORAGE . 'marketplace/'` [upload/admin/controller/marketplace/installer.php:90-91]().
2.  **Validation**: The installer checks for a valid `install.json` [upload/admin/controller/marketplace/installer.php:102-104]().
3.  **Registration**: Metadata is stored in `oc_extension_install` [upload/admin/controller/marketplace/installer.php:133]().
4.  **XML Processing**: If an XML file is present, its contents are read and passed to the modification model to be stored in the `xml` column of the `oc_modification` table.

```mermaid
sequenceDiagram
    participant User as "Admin User"
    participant InstallerC as "Opencart\Admin\Controller\Marketplace\Installer"
    participant Zip as "ZipArchive"
    participant MExt as "Opencart\Admin\Model\Setting\Extension"
    participant MMod as "Opencart\Admin\Model\Setting\Modification"
    
    User->>InstallerC: upload()
    InstallerC->>Zip: open(file.ocmod.zip, RDONLY) [upload/admin/controller/marketplace/installer.php:99]()
    Zip-->>InstallerC: getFromName('install.json') [upload/admin/controller/marketplace/installer.php:103]()
    InstallerC->>MExt: addInstall(extension_data) [upload/admin/controller/marketplace/installer.php:133]()
    MExt-->>InstallerC: extension_install_id
    alt If install.xml exists
        Zip-->>InstallerC: getFromName('install.xml') [upload/admin/controller/marketplace/installer.php:229]()
        InstallerC->>MMod: addModification(modification_data) [upload/admin/controller/marketplace/installer.php:239]()
    end
    InstallerC->>User: Success JSON
```
Sources: [upload/admin/controller/marketplace/installer.php:189-210](), [upload/admin/model/setting/extension.php:169-173](), [upload/admin/controller/marketplace/installer.php:99](), [upload/admin/controller/marketplace/installer.php:103](), [upload/admin/controller/marketplace/installer.php:133](), [upload/admin/controller/marketplace/installer.php:229](), [upload/admin/controller/marketplace/installer.php:239]()

## OCMOD XML Selectors

The XML structure defines how files are targeted and modified.

### Tag Definitions
*   `<file path="...">`: Specifies the target file. Can use wildcards (e.g., `catalog/controller/checkout/*.php`).
*   `<operation>`: A container for a single search-and-add action.
*   `<search>`: The string or regex to find in the source file.
    *   `index`: Which occurrence to match (0-based).
    *   `limit`: Maximum number of matches.
*   `<add>`: The code to insert.
    *   `position`: Where to place the code (`before`, `after`, `replace`, `top`, `bottom`).
    *   `offset`: Number of lines to shift the insertion point.

### Error Handling
The `<operation>` tag supports an `error` attribute:
*   `error="skip"`: If the search string is not found, move to the next operation.
*   `error="log"`: Log the failure but continue.
*   `error="abort"`: Stop the refresh process and revert changes.

## Modification Refresh Process

The "Refresh" action in the admin panel (typically found under Extensions > Modifications) is what synchronizes the database XML with the physical file system.

1.  **Clear Cache**: The system deletes all files within `DIR_STORAGE . 'modification/'`.
2.  **Load Active Mods**: All records in `oc_modification` where `status = 1` are fetched.
3.  **Sequential Application**: For every `<file>` defined in every XML:
    *   The original file is read.
    *   Operations are applied in the order they appear in the database.
    *   The final resulting string is saved to the modification path, mirroring the original directory structure.
4.  **Autoloader Integration**: The OpenCart startup process ensures that if a file exists in the modification directory, it is loaded instead of the core file.

Sources: [upload/admin/controller/marketplace/installer.php:11-52](), [upload/admin/model/setting/extension.php:212-214]()

## vQmod Compatibility

While OCMOD is the native system, many legacy extensions use **vQmod**. OpenCart does not include vQmod by default, but the OCMOD system was designed with a similar XML schema to ease the transition. 
*   **OCMOD**: Database-driven, integrated into the Admin UI, refreshes manually.
*   **vQmod**: File-driven (`vqmod/xml/`), stand-alone library, refreshes automatically on file change.

Developers are encouraged to use OCMOD or the **Event System** (see [Section 2.4](2.4)) for better performance and stability.

Sources: [upload/admin/model/setting/extension.php:1-10]()

---

# Page: Task System and Cron Jobs

# Task System and Cron Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/marketplace/cron.php](upload/admin/controller/marketplace/cron.php)
- [upload/admin/controller/marketplace/event.php](upload/admin/controller/marketplace/event.php)
- [upload/admin/controller/marketplace/startup.php](upload/admin/controller/marketplace/startup.php)
- [upload/admin/controller/marketplace/task.php](upload/admin/controller/marketplace/task.php)
- [upload/admin/controller/startup/cli.php](upload/admin/controller/startup/cli.php)
- [upload/admin/controller/startup/task.php](upload/admin/controller/startup/task.php)
- [upload/admin/controller/task/admin/country.php](upload/admin/controller/task/admin/country.php)
- [upload/admin/controller/task/admin/currency.php](upload/admin/controller/task/admin/currency.php)
- [upload/admin/controller/task/admin/customer_group.php](upload/admin/controller/task/admin/customer_group.php)
- [upload/admin/controller/task/admin/language.php](upload/admin/controller/task/admin/language.php)
- [upload/admin/controller/task/admin/store.php](upload/admin/controller/task/admin/store.php)
- [upload/admin/controller/task/catalog/Information.php](upload/admin/controller/task/catalog/Information.php)
- [upload/admin/controller/task/catalog/article.php](upload/admin/controller/task/catalog/article.php)
- [upload/admin/controller/task/catalog/banner.php](upload/admin/controller/task/catalog/banner.php)
- [upload/admin/controller/task/catalog/category.php](upload/admin/controller/task/catalog/category.php)
- [upload/admin/controller/task/catalog/country.php](upload/admin/controller/task/catalog/country.php)
- [upload/admin/controller/task/catalog/currency.php](upload/admin/controller/task/catalog/currency.php)
- [upload/admin/controller/task/catalog/customer_group.php](upload/admin/controller/task/catalog/customer_group.php)
- [upload/admin/controller/task/catalog/language.php](upload/admin/controller/task/catalog/language.php)
- [upload/admin/controller/task/catalog/location.php](upload/admin/controller/task/catalog/location.php)
- [upload/admin/controller/task/catalog/manufacturer.php](upload/admin/controller/task/catalog/manufacturer.php)
- [upload/admin/controller/task/catalog/product.php](upload/admin/controller/task/catalog/product.php)
- [upload/admin/controller/task/catalog/return_reason.php](upload/admin/controller/task/catalog/return_reason.php)
- [upload/admin/controller/task/catalog/review.php](upload/admin/controller/task/catalog/review.php)
- [upload/admin/controller/task/catalog/store.php](upload/admin/controller/task/catalog/store.php)
- [upload/admin/controller/task/catalog/template.php](upload/admin/controller/task/catalog/template.php)
- [upload/admin/controller/task/catalog/topic.php](upload/admin/controller/task/catalog/topic.php)
- [upload/admin/controller/task/catalog/translation.php](upload/admin/controller/task/catalog/translation.php)
- [upload/admin/language/en-gb/marketplace/event.php](upload/admin/language/en-gb/marketplace/event.php)
- [upload/admin/language/en-gb/marketplace/task.php](upload/admin/language/en-gb/marketplace/task.php)
- [upload/admin/model/setting/task.php](upload/admin/model/setting/task.php)
- [upload/admin/view/template/design/translation_form.twig](upload/admin/view/template/design/translation_form.twig)
- [upload/admin/view/template/marketplace/cron.twig](upload/admin/view/template/marketplace/cron.twig)
- [upload/admin/view/template/marketplace/event.twig](upload/admin/view/template/marketplace/event.twig)
- [upload/admin/view/template/marketplace/startup.twig](upload/admin/view/template/marketplace/startup.twig)
- [upload/admin/view/template/marketplace/task.twig](upload/admin/view/template/marketplace/task.twig)
- [upload/admin/view/template/marketplace/task_list.twig](upload/admin/view/template/marketplace/task_list.twig)
- [upload/admin/view/template/tool/notification.twig](upload/admin/view/template/tool/notification.twig)
- [upload/admin/view/template/tool/notification_list.twig](upload/admin/view/template/tool/notification_list.twig)

</details>



The Task System, introduced in OpenCart 4.2, provides a robust framework for executing background processes and scheduled operations. It decouples long-running logic—such as generating static YAML data for the catalog—from the immediate HTTP request-response cycle, improving performance and reliability.

## System Architecture

The task system is built on a producer-consumer model. Controllers (Producers) register tasks in the database, and a Command Line Interface (CLI) runner (Consumer) executes them.

### Task Execution Flow

The execution is triggered either manually via the Admin UI or automatically through a Cron job. The system uses `shell_exec` to spawn a separate PHP process to ensure that tasks do not timeout the web server's primary thread.

#### Data Flow Diagram: Task Registration to Execution

```mermaid
graph TD
    subgraph "Producer (Admin Context)"
        A["Controller::index()"] -->|"$this->model_setting_task->addTask()"| B[("Database: oc_task")]
    end

    subgraph "Trigger Mechanism"
        C["Cron Job / Admin UI"] -->| "shell_exec('php index.php start')" | D["Marketplace\\Task::cli()"]
    end

    subgraph "Consumer (CLI Context)"
        D -->| "Fetch 'pending' tasks" | E["Model\\Setting\\Task::getTasks()"]
        E --> F["Loop Tasks"]
        F -->| "Update status to 'processing'" | G["Model\\Setting\\Task::editStatus()"]
        G --> H["Action::execute()"]
        H -->| "Success/Error" | I["Model\\Setting\\Task::editStatus()"]
        I -->| "Update status to 'complete' or 'failed'" | J[("Database: oc_task")]
    end
```
Sources: [upload/admin/controller/marketplace/task.php:178-207](), [upload/admin/controller/marketplace/task.php:216-236]()

## Task Registration

Tasks are registered using the `Opencart\Admin\Model\Setting\Task` model. A task typically consists of a unique code, a route (action), and an array of arguments.

### Key Registration Entities

| Entity | Description | Example |
| :--- | :--- | :--- |
| `code` | A unique identifier for the task instance. | `product.info.0.42` |
| `action` | The internal route to the controller method. | `task/catalog/product.info` |
| `args` | YAML-encoded parameters passed to the method. | `{"product_id": 42, "store_id": 0}` |

### Static Data Generation Tasks
A major use case in OpenCart 4.2 is the generation of static YAML files in `DIR_CATALOG . 'view/data/'`. This allows the storefront to fetch localized data (like country lists or product info) without querying the database on every page load.

Sources: [upload/admin/controller/task/catalog/product.php:41-50](), [upload/admin/controller/task/catalog/country.php:29-36]()

## CLI Execution and Shell Integration

The core execution logic resides in `Opencart\Admin\Controller\Marketplace\Task`. When a task is started, the system determines the operating system to choose the correct shell command.

*   **Linux/Unix:** Uses `shell_exec` with `> /dev/null 2>&1 &` to fork the process into the background. [upload/admin/controller/marketplace/task.php:195-197]()
*   **Windows:** Uses `pclose(popen('start /B php ...'))` for background execution. [upload/admin/controller/marketplace/task.php:199-201]()

The CLI entry point is `index.php start`, which routes to the `cli()` method. [upload/admin/controller/startup/cli.php:20-22]()

```mermaid
sequenceDiagram
    participant U as Admin UI
    participant C as Marketplace\Task::start()
    participant S as Shell (OS)
    participant CLI as Marketplace\Task::cli()

    U->>C: Click "Start"
    C->>C: Check permissions
    C->>S: shell_exec("php index.php start")
    S-->>C: Return immediately
    C-->>U: JSON Success
    Note over S, CLI: Background Process Starts
    S->>CLI: Execute Task Loop
```
Sources: [upload/admin/controller/marketplace/task.php:195-202](), [upload/admin/controller/marketplace/task.php:216-233]()

## Task Management UI

The Task Management interface is located under **Marketplace > Cron Jobs** (and specifically the Task tab). It provides:

1.  **Task List:** Displays `code`, `status`, `date_added`, and `date_modified`. [upload/admin/controller/marketplace/task.php:106-171]()
2.  **Filtering:** Filter by task code or status (`pending`, `processing`, `paused`, `complete`, `failed`). [upload/admin/controller/marketplace/task.php:17-27]()
3.  **Manual Controls:** Buttons to manually start the background runner or delete task logs. [upload/admin/controller/marketplace/task.php:51-56]()

Sources: [upload/admin/controller/marketplace/task.php:14-88](), [upload/admin/view/template/marketplace/task.twig:1-100]()

## Implementation Examples

The task system is used across various catalog entities to generate static YAML files for improved frontend performance. These files are stored in `DIR_CATALOG . 'view/data/'` within a subdirectory structure based on the store's URL.

### Example: Product Data Task
When a product is edited, a task is often triggered to refresh its static YAML representation. The `index` method in `Opencart\Admin\Controller\Task\Catalog\Product` handles this.

```php
// From upload/admin/controller/task/catalog/product.php
public function index(array $args = []): array {
    $this->load->language('task/catalog/product');

    if (!array_key_exists('product_id', $args)) {
        return ['error' => $this->language->get('error_required')];
    }

    $store_info = [
        'store_id' => 0,
        'name'     => $this->config->get('config_name'),
        'url'      => HTTP_CATALOG
    ];

    if ($args['store_id']) {
        $this->load->model('setting/store');
        $store_info = $this->model_setting_store->getStore((int)$args['store_id']);
        if (!$store_info) {
            return ['error' => $this->language->get('error_store')];
        }
    }

    $this->load->model('catalog/product');
    $product_info = $this->model_catalog_product->getProduct((int)$args['product_id']);

    if (!$product_info || !$product_info['status'] || !in_array($store_info['store_id'], $this->model_catalog_product->getStores($product_info['product_id']))) {
        return ['success' => $this->language->get('error_product')];
    }

    // ... data retrieval and processing ...

    $directory = DIR_CATALOG . 'view/data/' . parse_url($store_info['url'], PHP_URL_HOST) . '/catalog/';
    $filename = 'product-' . $product_info['product_id'] . '.yaml';

    if (!oc_directory_create($directory, 0777)) {
        return ['error' => sprintf($this->language->get('error_directory'), $directory)];
    }

    if (!file_put_contents($directory . $filename, oc_yaml_encode($product_data))) {
        return ['error' => sprintf($this->language->get('error_file'), $directory . $filename)];
    }

    return ['success' => sprintf($this->language->get('text_info'), $store_info['name'], $product_info['name'])];
}
```
Sources: [upload/admin/controller/task/catalog/product.php:20-54](), [upload/admin/controller/task/catalog/product.php:270-280]()

### Example: Catalog Country List
The `index` method in `Opencart\Admin\Controller\Task\Catalog\Country` generates a list of countries for a specific store and saves it to a YAML file.

```php
// From upload/admin/controller/task/catalog/country.php
public function index(array $args = []): array {
    $this->load->language('task/catalog/country');

    // Store
    $store_info = [
        'store_id' => 0,
        'name'     => $this->config->get('config_name'),
        'url'      => HTTP_CATALOG
    ];

    if ($args['store_id']) {
        $this->load->model('setting/store');
        $store_info = $this->model_setting_store->getStore((int)$args['store_id']);
        if (!$store_info) {
            return ['error' => $this->language->get('error_store')];
        }
    }

    // Country
    $country_data = [];
    $this->load->model('setting/setting');
    $this->load->model('localisation/country');

    $country_ids = (array)$this->model_setting_setting->getValue('config_country_list', $store_info['store_id']);

    foreach ($country_ids as $country_id) {
        $country_info = $this->model_localisation_country->getCountry((int)$country_id);
        if ($country_info && $country_info['status']) {
            $description_data = [];
            $descriptions = $this->model_localisation_country->getDescriptions($country_info['country_id']);
            foreach ($descriptions as $code => $description) {
                $description_data[$code] = ['name' => $description['name']];
            }
            $country_data[] = [
                'country_id'  => $country_info['country_id'],
                'description' => $description_data
            ];
        }
    }

    $directory = DIR_CATALOG . 'view/data/' . parse_url($store_info['url'], PHP_URL_HOST) . '/localisation/';
    $filename = 'country.yaml';

    if (!oc_directory_create($directory, 0777)) {
        return ['error' => sprintf($this->language->get('error_directory'), $directory)];
    }

    if (!file_put_contents($directory . $filename, oc_yaml_encode($country_data))) {
        return ['error' => sprintf($this->language->get('error_file'), $directory . $filename)];
    }

    return ['success' => $this->language->get('text_list'), $store_info['name']];
}
```
Sources: [upload/admin/controller/task/catalog/country.php:20-76]()

### Other Catalog Task Examples

The task system is also used for generating static YAML data for other catalog entities:

*   **Categories:** `Opencart\Admin\Controller\Task\Catalog\Category` generates category lists and individual category information. [upload/admin/controller/task/catalog/category.php:10-85](), [upload/admin/controller/task/catalog/category.php:96-198]()
*   **Manufacturers:** `Opencart\Admin\Controller\Task\Catalog\Manufacturer` generates manufacturer lists and individual manufacturer information. [upload/admin/controller/task/catalog/manufacturer.php:20-81](), [upload/admin/controller/task/catalog/manufacturer.php:83-149]()
*   **Information Pages:** `Opencart\Admin\Controller\Task\Catalog\Information` generates information page lists and individual page details. [upload/admin/controller/task/catalog/Information.php:20-80](), [upload/admin/controller/task/catalog/Information.php:91-157]()
*   **Customer Groups:** `Opencart\Admin\Controller\Task\Catalog\CustomerGroup` generates customer group lists and individual group details. [upload/admin/controller/task/catalog/customer_group.php:20-91](), [upload/admin/controller/task/catalog/customer_group.php:95-214]()
*   **Languages:** `Opencart\Admin\Controller\Task\Catalog\Language` generates language lists. [upload/admin/controller/task/catalog/language.php:20-72]()
*   **Currencies:** `Opencart\Admin\Controller\Task\Catalog\Currency` generates currency lists. [upload/admin/controller/task/catalog/currency.php:20-75]()
*   **Return Reasons:** `Opencart\Admin\Controller\Task\Catalog\ReturnReason` generates return reason lists. [upload/admin/controller/task/catalog/return_reason.php:20-75]()
*   **Topics (CMS):** `Opencart\Admin\Controller\Task\Catalog\Topic` generates topic lists and individual topic information. [upload/admin/controller/task/catalog/topic.php:20-84](), [upload/admin/controller/task/catalog/topic.php:95-161]()
*   **Articles (CMS):** `Opencart\Admin\Controller\Task\Catalog\Article` generates individual article information. [upload/admin/controller/task/catalog/article.php:20-100]()
*   **Banners:** `Opencart\Admin\Controller\Task\Catalog\Banner` generates individual banner information. [upload/admin/controller/task/catalog/banner.php:20-79]()

### Task Deletion
Many task controllers also include a `delete` method to remove the generated static files when the corresponding entity is deleted or modified. For example, `Opencart\Admin\Controller\Task\Catalog\Country::delete()` removes the `country-{id}.yaml` file. [upload/admin/controller/task/catalog/country.php:194-226]()

## Cron Job Configuration

To automate the task runner, a cron job should be added to the server's crontab. The cron job should call the admin's index file with the `start` parameter.

**Standard Crontab Entry:**
```bash
* * * * * /usr/bin/php /path/to/opencart/admin/index.php start > /dev/null 2>&1
```

The `cli()` method in `Opencart\Admin\Controller\Marketplace\Task` includes a safeguard: if a task is already marked as `processing`, it will exit to prevent multiple runners from overlapping and causing race conditions. [upload/admin/controller/marketplace/task.php:216-223]()

Sources: [upload/admin/controller/marketplace/task.php:216-223]()

---

# Page: Frontend Theming

# Frontend Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/developer.php](upload/admin/controller/common/developer.php)
- [upload/admin/controller/common/header.php](upload/admin/controller/common/header.php)
- [upload/admin/controller/design/banner.php](upload/admin/controller/design/banner.php)
- [upload/admin/controller/design/layout.php](upload/admin/controller/design/layout.php)
- [upload/admin/controller/design/seo_regex.php](upload/admin/controller/design/seo_regex.php)
- [upload/admin/controller/design/seo_url.php](upload/admin/controller/design/seo_url.php)
- [upload/admin/controller/task/admin/sass.php](upload/admin/controller/task/admin/sass.php)
- [upload/admin/controller/task/catalog/sass.php](upload/admin/controller/task/catalog/sass.php)
- [upload/admin/language/en-gb/common/dashboard.php](upload/admin/language/en-gb/common/dashboard.php)
- [upload/admin/language/en-gb/common/developer.php](upload/admin/language/en-gb/common/developer.php)
- [upload/admin/language/en-gb/design/layout.php](upload/admin/language/en-gb/design/layout.php)
- [upload/admin/language/en-gb/design/seo_regex.php](upload/admin/language/en-gb/design/seo_regex.php)
- [upload/admin/language/en-gb/design/seo_url.php](upload/admin/language/en-gb/design/seo_url.php)
- [upload/admin/language/en-gb/task/admin/sass.php](upload/admin/language/en-gb/task/admin/sass.php)
- [upload/admin/language/en-gb/task/catalog/sass.php](upload/admin/language/en-gb/task/catalog/sass.php)
- [upload/admin/model/design/seo_regex.php](upload/admin/model/design/seo_regex.php)
- [upload/admin/model/design/seo_url.php](upload/admin/model/design/seo_url.php)
- [upload/admin/view/javascript/common.js](upload/admin/view/javascript/common.js)
- [upload/admin/view/stylesheet/stylesheet.css](upload/admin/view/stylesheet/stylesheet.css)
- [upload/admin/view/template/common/developer.twig](upload/admin/view/template/common/developer.twig)
- [upload/admin/view/template/common/header.twig](upload/admin/view/template/common/header.twig)
- [upload/admin/view/template/design/seo_regex_form.twig](upload/admin/view/template/design/seo_regex_form.twig)
- [upload/admin/view/template/design/seo_regex_list.twig](upload/admin/view/template/design/seo_regex_list.twig)
- [upload/admin/view/template/design/seo_url_form.twig](upload/admin/view/template/design/seo_url_form.twig)
- [upload/catalog/controller/account/wishlist.php](upload/catalog/controller/account/wishlist.php)
- [upload/catalog/controller/checkout/cart.php](upload/catalog/controller/checkout/cart.php)
- [upload/catalog/controller/checkout/confirm.php](upload/catalog/controller/checkout/confirm.php)
- [upload/catalog/controller/common/cart.php](upload/catalog/controller/common/cart.php)
- [upload/catalog/controller/common/footer.php](upload/catalog/controller/common/footer.php)
- [upload/catalog/controller/common/header.php](upload/catalog/controller/common/header.php)
- [upload/catalog/controller/common/menu.php](upload/catalog/controller/common/menu.php)
- [upload/catalog/controller/startup/seo_url.php](upload/catalog/controller/startup/seo_url.php)
- [upload/catalog/model/checkout/cart.php](upload/catalog/model/checkout/cart.php)
- [upload/catalog/model/design/seo_url.php](upload/catalog/model/design/seo_url.php)
- [upload/catalog/view/javascript/common.js](upload/catalog/view/javascript/common.js)
- [upload/catalog/view/stylesheet/stylesheet.css](upload/catalog/view/stylesheet/stylesheet.css)
- [upload/extension/opencart/admin/language/en-gb/module/blog.php](upload/extension/opencart/admin/language/en-gb/module/blog.php)
- [upload/extension/opencart/admin/model/report/subscription.php](upload/extension/opencart/admin/model/report/subscription.php)
- [upload/extension/opencart/admin/view/template/module/blog.twig](upload/extension/opencart/admin/view/template/module/blog.twig)
- [upload/extension/opencart/catalog/controller/module/banner.php](upload/extension/opencart/catalog/controller/module/banner.php)
- [upload/extension/opencart/catalog/controller/module/bestseller.php](upload/extension/opencart/catalog/controller/module/bestseller.php)
- [upload/extension/opencart/catalog/controller/module/blog.php](upload/extension/opencart/catalog/controller/module/blog.php)
- [upload/extension/opencart/catalog/controller/module/featured.php](upload/extension/opencart/catalog/controller/module/featured.php)
- [upload/extension/opencart/catalog/controller/module/latest.php](upload/extension/opencart/catalog/controller/module/latest.php)
- [upload/extension/opencart/catalog/controller/module/special.php](upload/extension/opencart/catalog/controller/module/special.php)
- [upload/extension/opencart/catalog/language/en-gb/module/blog.php](upload/extension/opencart/catalog/language/en-gb/module/blog.php)
- [upload/extension/opencart/catalog/model/module/blog.php](upload/extension/opencart/catalog/model/module/blog.php)
- [upload/extension/opencart/catalog/view/template/module/banner.twig](upload/extension/opencart/catalog/view/template/module/banner.twig)
- [upload/extension/opencart/catalog/view/template/module/blog.twig](upload/extension/opencart/catalog/view/template/module/blog.twig)

</details>



## Purpose and Scope

This document details the OpenCart frontend theming system, focusing on how the storefront appearance is constructed, styled, and customized. It covers the Twig templating engine, SCSS-based styling, layout positions, SEO URL routing, and the developer tools provided to manage theme assets.

## Theme System Architecture

OpenCart's frontend follows an MVC (Model-View-Controller) pattern. The View layer is responsible for rendering the final HTML sent to the browser. This process involves a data flow from Controllers to Twig templates, managed by the `Template` engine.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual "Theming" space with the specific PHP classes and file structures used in the implementation.

```mermaid
flowchart TD
    subgraph "Logic & Data (Controller/Model)"
        C["Opencart\Catalog\Controller\*"]
        M["Opencart\Catalog\Model\Design\Layout"]
    end

    subgraph "View Rendering (Engine)"
        T["Opencart\System\Library\Template\Twig"]
        V["Loader::view()"]
    end

    subgraph "Assets (File System)"
        TW["catalog/view/template/*.twig"]
        SC["catalog/view/stylesheet/stylesheet.css"]
        JS["catalog/view/javascript/*.js"]
    end

    C -- "1. Prepares $data" --> V
    V -- "2. Invokes" --> T
    T -- "3. Parses" --> TW
    TW -- "4. Generates HTML" --> B["Browser"]
    B -- "5. Requests" --> SC
    B -- "6. Requests" --> JS
```

Sources:
- [upload/catalog/controller/checkout/cart.php:46]()
- [upload/catalog/controller/startup/seo_url.php:25]()
- [upload/admin/controller/common/header.php:101]()

## Templating with Twig

OpenCart uses **Twig** as its primary templating engine. This allows for a clean separation of PHP logic from HTML presentation.

### Template Data Flow
Controllers populate an associative `$data` array which is then extracted within the Twig file. For example, in the admin header, the controller sets variables like `title`, `styles`, and `links` [upload/admin/controller/common/header.php:20-25](), which are then rendered in the template [upload/admin/view/template/common/header.twig:6-22]().

### Common Storefront Components
- **Header**: Managed by `Opencart\Catalog\Controller\Common\Header`. It initializes document metadata, styles, and scripts [upload/catalog/controller/common/header.php:20-27]().
- **Layouts**: The `Layout` model determines which modules appear in which positions (Content Top, Content Bottom, Column Left, Column Right) based on the current route. For example, the cart page loads `common/column_left`, `common/column_right`, `common/content_top`, `common/content_bottom`, `common/footer`, and `common/header` [upload/catalog/controller/checkout/cart.php:39-44]().

Sources:
- [upload/admin/controller/common/header.php:16-102]()
- [upload/admin/view/template/common/header.twig:1-73]()
- [upload/catalog/controller/common/header.php:16-82]()
- [upload/catalog/controller/checkout/cart.php:39-44]()

## Styling and SCSS

OpenCart 4.x utilizes **Bootstrap 5** as its CSS framework [upload/catalog/view/stylesheet/stylesheet.css:4-7](). Styling is managed via SCSS (Sassy CSS), which is compiled into standard CSS.

### CSS Variables and Theme Colors
The system uses CSS variables defined in the `:root` selector to manage the color palette for both light and dark modes [upload/catalog/view/stylesheet/stylesheet.css:8-181]().

| Variable | Default Value (Light) | Purpose |
| :--- | :--- | :--- |
| `--bs-primary` | `#229ac8` | Primary brand color |
| `--bs-success` | `#198754` | Success/Confirmation states |
| `--bs-danger` | `#da4f49` | Error/Danger states |
| `--bs-body-bg` | `#fff` | Main background color |

### Developer Tools for SASS
Admin users with sufficient permissions can trigger a re-compilation of the SASS files through the **Developer Tools**. This process involves calling the `task/admin/sass` or `task/catalog/sass` controllers, which then execute a shell command to compile the SCSS into CSS [upload/admin/controller/task/admin/sass.php:10-22](), [upload/admin/controller/task/catalog/sass.php:10-22](). This regenerates `stylesheet.css` from `stylesheet.scss`.

Sources:
- [upload/catalog/view/stylesheet/stylesheet.css:1-181]()
- [upload/admin/controller/task/admin/sass.php:10-22]()
- [upload/admin/controller/task/catalog/sass.php:10-22]()

## SEO URL Routing

The `SeoUrl` startup controller is responsible for transforming user-friendly keywords into internal OpenCart routes.

### URL Decoding and Rewriting
When a request is received, the system checks the `_route_` parameter [upload/catalog/controller/startup/seo_url.php:36-40](). It queries the `seo_url` table to find a matching `key` and `value` for the provided keyword using `model_design_seo_url->getSeoUrlByKeyword()` [upload/catalog/controller/startup/seo_url.php:43-46]().

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as "Opencart\Catalog\Controller\Startup\SeoUrl"
    participant M as "Opencart\Catalog\Model\Design\SeoUrl"
    participant C as Router

    B->>S: Request /iphone
    S->>M: getSeoUrlByKeyword('iphone')
    M-->>S: Return ['key' => 'product_id', 'value' => '42']
    S->>S: Set $_GET['product_id'] = 42
    S->>C: Set route = product/product
```

### SEO Regex
In addition to static keyword mapping, OpenCart supports **SEO Regex** for pattern-based URL matching. The `model_design_seo_regex->getSeoRegexes()` method retrieves defined regular expressions [upload/catalog/controller/startup/seo_url.php:29](). These regexes are then used to match and replace parts of the URL to determine the correct internal route [upload/catalog/controller/startup/seo_url.php:54-56](). This allows for dynamic URL structures that don't require individual database entries for every possible permutation.

Sources:
- [upload/catalog/controller/startup/seo_url.php:20-76]()
- [upload/catalog/model/design/seo_url.php:191-215]()
- [upload/admin/controller/design/seo_url.php:127-230]()
- [upload/catalog/controller/startup/seo_url.php:27-33]()

## Developer Tools and Caching

The Admin Dashboard provides a **Developer Tools** modal [upload/admin/controller/common/developer.php:10-22]() to manage frontend performance and theme development.

### Cache Management
Developers can clear various caches to see changes immediately:
- **Theme Cache**: Deletes compiled Twig templates in `DIR_CACHE . 'template/'` [upload/admin/controller/common/developer.php:87-112]().
- **SASS Cache**: Triggers a task to regenerate CSS from SCSS for both Catalog and Admin by calling `task/admin/sass` and `task/catalog/sass` [upload/admin/controller/common/developer.php:121-193]().
- **Vendor Autoloader**: Rebuilds the PHP autoloader file for storage-based vendor packages [upload/admin/controller/common/developer.php:202-270]().

### Translation Overrides
The **Language Editor** (`design/translation`) allows administrators to override default language strings directly from the database without modifying `.php` language files. These overrides are stored in the `translation` table and applied during the page render [upload/admin/model/design/translation.php:11-25]().

Sources:
- [upload/admin/controller/common/developer.php:57-112]()
- [upload/admin/controller/common/developer.php:121-193]()
- [upload/admin/controller/common/developer.php:202-270]()
- [upload/admin/model/design/translation.php:11-25]()

---

# Page: Admin Tools

# Admin Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/filemanager.php](upload/admin/controller/common/filemanager.php)
- [upload/admin/controller/tool/backup.php](upload/admin/controller/tool/backup.php)
- [upload/admin/controller/tool/menu.php](upload/admin/controller/tool/menu.php)
- [upload/admin/controller/tool/upgrade.php](upload/admin/controller/tool/upgrade.php)
- [upload/admin/language/en-gb/tool/backup.php](upload/admin/language/en-gb/tool/backup.php)
- [upload/admin/language/en-gb/tool/menu.php](upload/admin/language/en-gb/tool/menu.php)
- [upload/admin/language/en-gb/tool/upgrade.php](upload/admin/language/en-gb/tool/upgrade.php)
- [upload/admin/model/tool/menu.php](upload/admin/model/tool/menu.php)
- [upload/admin/view/template/common/filemanager.twig](upload/admin/view/template/common/filemanager.twig)
- [upload/admin/view/template/common/filemanager_list.twig](upload/admin/view/template/common/filemanager_list.twig)
- [upload/admin/view/template/tool/backup.twig](upload/admin/view/template/tool/backup.twig)
- [upload/admin/view/template/tool/backup_history.twig](upload/admin/view/template/tool/backup_history.twig)
- [upload/admin/view/template/tool/menu.twig](upload/admin/view/template/tool/menu.twig)
- [upload/admin/view/template/tool/menu_form.twig](upload/admin/view/template/tool/menu_form.twig)
- [upload/admin/view/template/tool/menu_list.twig](upload/admin/view/template/tool/menu_list.twig)
- [upload/admin/view/template/tool/upgrade.twig](upload/admin/view/template/tool/upgrade.twig)

</details>



## Purpose and Scope

This document provides a high-level overview of the administrative tools in OpenCart used for system maintenance, file management, and security configuration. These tools enable store administrators to perform critical backend operations—such as database backups, core upgrades, and asset management—through the web interface.

For specific details about backup and upgrade processes, see [Backup and Upgrade](#11.1). For in-depth documentation on managing images and assets, see [File Management](#11.2).

## Overview of Admin Tools

OpenCart’s administrative suite is divided into functional modules handled by specific controllers in the `admin` application. These tools bridge the gap between the web interface and the underlying server file system and database.

### System Maintenance and File Operations
The following diagram maps the primary administrative controllers to their respective functional domains within the codebase:

```mermaid
graph TD
    subgraph "Admin Tool Controllers"
        FILE["Common\FileManager"]
        BACKUP["Tool\Backup"]
        UPGRADE["Tool\Upgrade"]
        SECURITY["Common\Security"]
    end

    subgraph "Code Entities & Routes"
        FILE_C["admin/controller/common/filemanager.php"]
        BACKUP_C["admin/controller/tool/backup.php"]
        UPGRADE_C["admin/controller/tool/upgrade.php"]
        SECURITY_C["admin/controller/common/security.php"]
    end

    subgraph "Filesystem & Data"
        IMG_DIR["DIR_IMAGE . 'catalog/'"]
        BK_DIR["DIR_STORAGE . 'backup/'"]
        INST_DIR["DIR_OPENCART . 'install/'"]
        DB["Database Tables"]
    end

    FILE -- "manages" --> FILE_C
    FILE_C -- "reads" --> IMG_DIR
    
    BACKUP -- "manages" --> BACKUP_C
    BACKUP_C -- "exports" --> DB
    BACKUP_C -- "saves to" --> BK_DIR

    UPGRADE -- "manages" --> UPGRADE_C
    UPGRADE_C -- "replaces" --> INST_DIR

    SECURITY -- "manages" --> SECURITY_C
    SECURITY_C -- "deletes" --> INST_DIR
```
Sources:
- [upload/admin/controller/common/filemanager.php:10-10]()
- [upload/admin/controller/tool/backup.php:8-8]()
- [upload/admin/controller/tool/upgrade.php:19-19]()
- [upload/admin/controller/common/security.php:10-10]()

## System Maintenance Tools

### Backup and Restore
The backup system allows administrators to export specific database tables into `.sql` files. It utilizes a task-based approach for execution to handle potentially large datasets without timing out the web request. The `Backup` controller [upload/admin/controller/tool/backup.php:8-8]() handles the UI and initiates the backup/restore tasks.

*   **Export:** Users select tables (excluding sensitive user/session tables by default) [upload/admin/controller/tool/backup.php:38-45](). The `getTables()` method in `model_tool_backup` retrieves available tables [upload/admin/controller/tool/backup.php:51-51]().
*   **Tasks:** Operations are offloaded to the task system using `task/system/backup` and `task/system/restore` actions [upload/admin/controller/tool/backup.php:173-180](), [upload/admin/controller/tool/backup.php:220-223]().
*   **Storage:** Backups are stored in `DIR_STORAGE . 'backup/'` [upload/admin/controller/tool/backup.php:91-91]().
*   **Upload:** SQL backup files can also be uploaded via the `upload()` method [upload/admin/controller/tool/backup.php:242-276]().

For details, see [Backup and Upgrade](#11.1).

### Upgrade System
The upgrade tool facilitates moving to newer versions of OpenCart by communicating with the official OpenCart server. The `Upgrade` controller [upload/admin/controller/tool/upgrade.php:19-19]() manages the upgrade process.

*   **Version Check:** Compares the current `VERSION` constant against the API response from `OPENCART_SERVER` [upload/admin/controller/tool/upgrade.php:42-45]().
*   **Download:** The `download()` method fetches the latest `.zip` archive from GitHub [upload/admin/controller/tool/upgrade.php:93-147]().
*   **Install:** The `install()` method extracts the `upload/install/` directory from the downloaded zip and copies files to the appropriate locations, then redirects to the web-based upgrade wizard [upload/admin/controller/tool/upgrade.php:156-240]().

For details, see [Backup and Upgrade](#11.1).

## File Management Tools

### File Manager
The File Manager is a specialized controller (`Common\FileManager`) [upload/admin/controller/common/filemanager.php:10-10]() used for browsing and uploading images to the `image/catalog/` directory [upload/admin/controller/common/filemanager.php:67-67]().

*   **Interface:** Provides a modal-based UI for selecting product and category images [upload/admin/view/template/common/filemanager.twig:1-12](). The `index()` method renders the main file manager view [upload/admin/controller/common/filemanager.php:16-48](), while `list()` and `getList()` handle directory and file listings [upload/admin/controller/common/filemanager.php:55-60](), [upload/admin/controller/common/filemanager.php:66-252]().
*   **Validation:** Restricts uploads based on `config_file_max_size` and allowed extensions like `jpg`, `png`, and `webp` [upload/admin/controller/common/filemanager.php:19-21](), [upload/admin/controller/common/filemanager.php:102-110]().
*   **Image Resizing:** Utilizes `model_tool_image->resize()` to generate thumbnails for display [upload/admin/controller/common/filemanager.php:157-162]().

For details, see [File Management](#11.2).

## Security Tools

### Security Notifications
The `Common\Security` controller performs environment checks to ensure the installation is hardened. It alerts the administrator if the `install/` directory still exists or if the `storage/` directory is within the public web root [upload/admin/controller/common/security.php:44-55]().

```mermaid
sequenceDiagram
    participant U as Admin User
    participant S as Common\Security::getList
    participant F as Filesystem
    
    U->>S: Access Dashboard
    S->>F: is_dir(DIR_OPENCART . 'install/')
    F-->>S: exists
    S->>F: DIR_STORAGE == DIR_SYSTEM . 'storage/'
    F-->>S: is_public
    S-->>U: Show "Important Security Notification!" Modal
```
Sources:
- [upload/admin/controller/common/security.php:42-111]()
- [upload/admin/view/template/common/security_list.twig:1-5]()

### Security Hardening Actions
The security tool provides automated actions to resolve common vulnerabilities:
*   **Delete Install:** Calls `oc_directory_delete` on the installation folder [upload/admin/controller/common/security.php:137-137]().
*   **Move Storage:** Moves the `storage/` directory to a non-public path and updates `config.php` and `admin/config.php` [upload/admin/controller/common/security.php:180-252]().

Sources:
- [upload/admin/controller/common/security.php:118-144]()
- [upload/admin/controller/common/security.php:151-260]()

---

# Page: Backup and Upgrade

# Backup and Upgrade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/tool/backup.php](upload/admin/controller/tool/backup.php)
- [upload/admin/controller/tool/upgrade.php](upload/admin/controller/tool/upgrade.php)
- [upload/admin/language/en-gb/tool/backup.php](upload/admin/language/en-gb/tool/backup.php)
- [upload/admin/language/en-gb/tool/upgrade.php](upload/admin/language/en-gb/tool/upgrade.php)
- [upload/admin/view/template/tool/backup.twig](upload/admin/view/template/tool/backup.twig)
- [upload/admin/view/template/tool/backup_history.twig](upload/admin/view/template/tool/backup_history.twig)
- [upload/admin/view/template/tool/upgrade.twig](upload/admin/view/template/tool/upgrade.twig)
- [upload/install/controller/upgrade/upgrade.php](upload/install/controller/upgrade/upgrade.php)
- [upload/install/controller/upgrade/upgrade_1.php](upload/install/controller/upgrade/upgrade_1.php)
- [upload/install/controller/upgrade/upgrade_10.php](upload/install/controller/upgrade/upgrade_10.php)
- [upload/install/controller/upgrade/upgrade_11.php](upload/install/controller/upgrade/upgrade_11.php)
- [upload/install/controller/upgrade/upgrade_12.php](upload/install/controller/upgrade/upgrade_12.php)
- [upload/install/controller/upgrade/upgrade_13.php](upload/install/controller/upgrade/upgrade_13.php)
- [upload/install/controller/upgrade/upgrade_14.php](upload/install/controller/upgrade/upgrade_14.php)
- [upload/install/controller/upgrade/upgrade_15.php](upload/install/controller/upgrade/upgrade_15.php)
- [upload/install/controller/upgrade/upgrade_16.php](upload/install/controller/upgrade/upgrade_16.php)
- [upload/install/controller/upgrade/upgrade_17.php](upload/install/controller/upgrade/upgrade_17.php)
- [upload/install/controller/upgrade/upgrade_2.php](upload/install/controller/upgrade/upgrade_2.php)
- [upload/install/controller/upgrade/upgrade_3.php](upload/install/controller/upgrade/upgrade_3.php)
- [upload/install/controller/upgrade/upgrade_4.php](upload/install/controller/upgrade/upgrade_4.php)
- [upload/install/controller/upgrade/upgrade_5.php](upload/install/controller/upgrade/upgrade_5.php)
- [upload/install/controller/upgrade/upgrade_6.php](upload/install/controller/upgrade/upgrade_6.php)
- [upload/install/controller/upgrade/upgrade_7.php](upload/install/controller/upgrade/upgrade_7.php)
- [upload/install/controller/upgrade/upgrade_8.php](upload/install/controller/upgrade/upgrade_8.php)
- [upload/install/controller/upgrade/upgrade_9.php](upload/install/controller/upgrade/upgrade_9.php)
- [upload/install/language/en-gb/upgrade/upgrade.php](upload/install/language/en-gb/upgrade/upgrade.php)
- [upload/install/model/upgrade/upgrade.php](upload/install/model/upgrade/upgrade.php)
- [upload/install/view/template/upgrade/upgrade.twig](upload/install/view/template/upgrade/upgrade.twig)

</details>



This document provides technical documentation for OpenCart's backup and upgrade systems. These systems allow store administrators to create database backups, restore them, and automate the process of updating the OpenCart core to newer versions.

## System Overview

OpenCart provides two primary maintenance systems for administrators:

1.  **Backup & Restore System**: Handles database exports to SQL files and restoration via a task-based background system.
2.  **Upgrade System**: Facilitates updating OpenCart by downloading the latest version from GitHub, replacing core files, and executing a multi-step database migration wizard.

```mermaid
graph TD
    subgraph "Admin Interface"
        B_UI["tool/backup.twig"]
        U_UI["tool/upgrade.twig"]
    end

    subgraph "Controllers"
        B_Ctrl["Opencart\Admin\Controller\Tool\Backup"]
        U_Ctrl["Opencart\Admin\Controller\Tool\Upgrade"]
    end

    subgraph "Processing"
        Task["Task System (Cron/CLI)"]
        Wizard["Install Wizard (upgrade_*.php)"]
    end

    B_UI --> B_Ctrl
    U_UI --> U_Ctrl
    
    B_Ctrl -->|"addTask()"| Task
    Task -->|"SQL Dump"| Storage[("DIR_STORAGE/backup/")]
    
    U_Ctrl -->|"CURL GitHub"| Zip["DIR_DOWNLOAD/*.zip"]
    Zip -->|"Extract"| Wizard
    Wizard -->|"DB Migrations"| DB[(Database)]

```
Sources: [upload/admin/controller/tool/backup.php:8-13](), [upload/admin/controller/tool/upgrade.php:13-19]()

## Database Backup System

### Overview
The backup system allows administrators to export specific database tables. In OpenCart 4.x, the actual backup and restore operations are offloaded to the **Task System** to prevent web server timeouts on large databases [upload/admin/controller/tool/backup.php:173-187]().

### Backup Process
1.  **Table Selection**: The controller fetches all tables using `model_tool_backup->getTables()` [upload/admin/controller/tool/backup.php:51]().
2.  **Exclusion List**: Sensitive tables (e.g., `user`, `user_token`, `task`) are excluded from the default selection to prevent security risks during restoration [upload/admin/controller/tool/backup.php:38-45]().
3.  **Task Creation**: Instead of executing the dump immediately, the controller adds a task with the action `task/system/backup` [upload/admin/controller/tool/backup.php:175]().
4.  **Storage**: Backups are stored as `.sql` files in `DIR_STORAGE . 'backup/'` [upload/admin/controller/tool/backup.php:91]().

### Restore Process
Restoration follows a similar asynchronous pattern. The admin selects a file from the history, and the controller registers a `task/system/restore` task [upload/admin/controller/tool/backup.php:220-228](). This ensures that long-running SQL imports are handled by the system's background cron process.

Sources: [upload/admin/controller/tool/backup.php:132-191](), [upload/admin/controller/tool/backup.php:198-235]()

## Upgrade System

The upgrade system is a multi-stage process that transitions the codebase and database from an older version to the current one.

### 1. Version Detection
The `Upgrade::index()` method performs a CURL request to the OpenCart server API (`route=api/upgrade`) to fetch the latest version info and changelog [upload/admin/controller/tool/upgrade.php:45-57](). It compares the local `VERSION` constant against the remote response [upload/admin/controller/tool/upgrade.php:67-69]().

### 2. Download and File Replacement
The upgrade process follows these steps:
*   **Download**: The `download()` method fetches a ZIP archive from GitHub [upload/admin/controller/tool/upgrade.php:119]().
*   **Installation (File Copy)**: The `install()` method opens the ZIP and extracts the `upload/install/` directory into the OpenCart root [upload/admin/controller/tool/upgrade.php:185-227]().
*   **Redirect**: Once the installer files are in place, the user is redirected to the web-based upgrade wizard [upload/admin/controller/tool/upgrade.php:233]().

### 3. The Upgrade Wizard (Migration Scripts)
The upgrade wizard executes a series of versioned scripts located in `install/controller/upgrade/upgrade_*.php`. These scripts handle specific migration logic sequentially.

| Script | Purpose | Key Actions |
| :--- | :--- | :--- |
| `upgrade_1.php` | Config Update | Rewrites `config.php` and `admin/config.php` to match new path constants [upload/install/controller/upgrade/upgrade_1.php:87-162](). |
| `upgrade_2.php` | Directory Sync | Creates missing storage directories (backup, cache, etc.) and moves files from old legacy paths [upload/install/controller/upgrade/upgrade_2.php:50-129](). |
| `upgrade_3.php` | File Extraction | Iteratively extracts the remaining files from the upgrade ZIP into the system [upload/install/controller/upgrade/upgrade_3.php:73-125](). |
| `upgrade_4.php` | Schema Migration | Compares current DB structure against `oc_db_schema()` and performs `ALTER TABLE` or `CREATE TABLE` as needed [upload/install/controller/upgrade/upgrade_4.php:24-179](). |
| `upgrade_5.php` | Setting Changes | Updates and adds missing settings in the `setting` table, including deserializing old values to JSON [upload/install/controller/upgrade/upgrade_5.php:23-257](). |
| `upgrade_6.php` | Event Migration | Migrates old event triggers and actions to the new event system format. |
| `upgrade_7.php` | Layout Migration | Migrates old layout module assignments to the new layout system. |
| `upgrade_8.php` | Event Renaming | Updates the `event` table to rename legacy event codes to the new naming convention (e.g., `subscription` to `mail_subscription`) [upload/install/controller/upgrade/upgrade_8.php:20-110](). |
| `upgrade_9.php` | SEO URL Migration | Migrates old SEO URL structures to the new system. |
| `upgrade_10.php` | Task Migration | Migrates old cron jobs to the new task system. |
| `upgrade_11.php` | Extension Migration | Migrates old extension settings and statuses. |
| `upgrade_12.php` | User Group Permissions | Updates user group permissions for new controllers. |
| `upgrade_13.php` | Language Migration | Migrates language data to new format. |
| `upgrade_14.php` | Order Status Migration | Migrates order statuses. |
| `upgrade_15.php` | Customer Group Migration | Migrates customer group settings. |
| `upgrade_16.php` | Currency Migration | Updates currency settings. |
| `upgrade_17.php` | Store Migration | Updates multi-store settings. |

```mermaid
sequenceDiagram
    participant Browser
    participant Upgrade_Ctrl as "Admin Tool/Upgrade"
    participant GitHub
    participant Wizard as "Install Upgrade Wizard"

    Browser->>Upgrade_Ctrl: download()
    Upgrade_Ctrl->>GitHub: GET zip
    GitHub-->>Upgrade_Ctrl: opencart.zip
    Browser->>Upgrade_Ctrl: install()
    Upgrade_Ctrl->>Upgrade_Ctrl: Extract /install/ folder
    Upgrade_Ctrl-->>Browser: Redirect to install/index.php
    
    loop Migration Steps (1 to N)
        Browser->>Wizard: upgrade_X()
        Wizard->>DB: Apply Schema/Data Changes
        Wizard-->>Browser: JSON {next: upgrade_X+1}
    end
```
Sources: [upload/admin/controller/tool/upgrade.php:156-241](), [upload/install/controller/upgrade/upgrade_1.php:10-16](), [upload/install/controller/upgrade/upgrade_4.php:10-26]()

## CLI Upgrade Path
While the primary interface is web-based, the modular nature of the `upgrade_*.php` controllers allows them to be triggered via the OpenCart CLI if the environment is configured to route actions to the `Install` context. Each step returns a `json['next']` URL, which the client (JavaScript or CLI runner) follows until completion [upload/install/view/template/upgrade/upgrade.twig:96-100]().

## Security and Validation
*   **Permissions**: Both `Backup` and `Upgrade` controllers enforce `modify` permission checks [upload/admin/controller/tool/backup.php:137](), [upload/admin/controller/tool/upgrade.php:104]().
*   **Sanitization**: Backup filenames are sanitized using `basename` and validated for length (5-128 chars) [upload/admin/controller/tool/backup.php:258-262]().
*   **Table Restrictions**: During backup, the system verifies that requested tables start with `DB_PREFIX` and are not in the disallowed list [upload/admin/controller/tool/backup.php:151-167]().

Sources: [upload/admin/controller/tool/backup.php:137-167](), [upload/admin/controller/tool/upgrade.php:104-110]()

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/filemanager.php](upload/admin/controller/common/filemanager.php)
- [upload/admin/model/tool/image.php](upload/admin/model/tool/image.php)
- [upload/admin/view/template/common/filemanager.twig](upload/admin/view/template/common/filemanager.twig)
- [upload/admin/view/template/common/filemanager_list.twig](upload/admin/view/template/common/filemanager_list.twig)
- [upload/admin/view/template/marketplace/marketplace_reply.twig](upload/admin/view/template/marketplace/marketplace_reply.twig)
- [upload/catalog/model/tool/image.php](upload/catalog/model/tool/image.php)
- [upload/error.html](upload/error.html)
- [upload/system/library/cache.php](upload/system/library/cache.php)
- [upload/system/library/db.php](upload/system/library/db.php)
- [upload/system/library/db/mysqli.php](upload/system/library/db/mysqli.php)
- [upload/system/library/db/pdo.php](upload/system/library/db/pdo.php)
- [upload/system/library/db/pgsql.php](upload/system/library/db/pgsql.php)
- [upload/system/library/document.php](upload/system/library/document.php)
- [upload/system/library/image.php](upload/system/library/image.php)
- [upload/system/library/url.php](upload/system/library/url.php)

</details>



## Purpose and Scope

The File Management system in OpenCart provides a robust interface for administrators to upload, organize, and manage images and other assets. This document details the technical implementation of the `FileManager` controller, the handling of file uploads via the `tool/upload` system, and how these assets are processed and resized for display.

## File Manager Architecture

The File Manager is a specialized administrative tool designed to browse the `DIR_IMAGE . 'catalog/'` directory. It is implemented as a modal-based interface that supports directory traversal, file filtering, and asset selection for various administrative forms (e.g., product images, store logos, banners).

### Core Components

| Component | Role |
|:---|:---|
| `Opencart\Admin\Controller\Common\FileManager` | Primary controller for browsing, creating folders, and deleting assets. |
| `Opencart\Admin\Controller\Tool\Upload` | Manages the database-backed upload system for non-image assets (e.g., customer uploads). |
| `Opencart\Admin\Model\Tool\Image` | Model responsible for image manipulation and generating cached resized thumbnails. |
| `common/filemanager.twig` | The main modal container template. |
| `common/filemanager_list.twig` | The partial template for rendering the file/folder grid. |

Sources: [upload/admin/controller/common/filemanager.php:10-12](), [upload/admin/controller/tool/upload.php:8-10](), [upload/admin/controller/setting/setting.php:83-85]()

### Data Flow: Directory Browsing

The `getList()` method in the `FileManager` controller handles the logic for reading the filesystem and preparing data for the Twig view.

```mermaid
graph TD
    subgraph "Request Handling"
        A["FileManager::list()"] --> B["FileManager::getList()"]
    end

    subgraph "Filesystem Interaction"
        B --> C["oc_directory_read(directory)"]
        C --> D["Filter by $allowed Extensions"]
        D --> E["Filter by $filter_name"]
    end

    subgraph "Asset Processing"
        E --> F["ModelToolImage::resize()"]
        F --> G["Generate Thumbnails"]
    end

    subgraph "Response"
        G --> H["Render common/filemanager_list.twig"]
    end

    style C stroke-dasharray: 5 5
```

Sources: [upload/admin/controller/common/filemanager.php:66-141](), [upload/admin/controller/common/filemanager.php:157-166]()

## Implementation Details

### File and Directory Navigation
The File Manager restricts access to the `DIR_IMAGE . 'catalog/'` base path [upload/admin/controller/common/filemanager.php:67](). It uses `html_entity_decode` on directory parameters to ensure special characters in folder names are handled correctly [upload/admin/controller/common/filemanager.php:71]().

Allowed image extensions are hardcoded within the listing logic to ensure only web-compatible assets are displayed: `ico`, `gif`, `jpg`, `jpe`, `jpeg`, `png`, `webp` [upload/admin/controller/common/filemanager.php:102-110]().

### Image Resizing and Caching
The system uses `ModelToolImage::resize()` to generate thumbnails. In the `Setting` controller, this is used to display the store logo and icon [upload/admin/controller/setting/setting.php:85-91]().

1. **Input**: Original image path, target width, and target height.
2. **Process**: If the file exists, the model checks for a cached version. If none exists, it performs the resize.
3. **Output**: A URL pointing to the cached image in the `image/cache/` directory.

Sources: [upload/admin/controller/setting/setting.php:83-91](), [upload/admin/controller/common/filemanager.php:162]()

### The Upload Tool (`tool/upload`)
Unlike the `FileManager` which manages public-facing images, `Opencart\Admin\Controller\Tool\Upload` manages files uploaded by customers or via specific form fields that require a unique `code` for retrieval.

- **Storage**: Files are stored in `DIR_UPLOAD`.
- **Database**: Metadata including the original filename, the masked name, and a unique 32-character code is stored in the `upload` table.
- **Security**: When deleting an upload record, the controller explicitly calls `unlink()` on the physical file before removing the database entry [upload/admin/controller/tool/upload.php:188-192]().

Sources: [upload/admin/controller/tool/upload.php:114-132](), [upload/admin/controller/tool/upload.php:186-192]()

## Security and Validation

The File Management system implements multiple layers of protection to prevent unauthorized access or malicious uploads.

### Permission Mapping

| Action | Controller Method | Required Permission |
|:---|:---|:---|
| Upload Image | `FileManager::upload` | `modify` on `common/filemanager` |
| Delete Image/Folder | `FileManager::delete` | `modify` on `common/filemanager` |
| Create Folder | `FileManager::folder` | `modify` on `common/filemanager` |
| Delete Upload | `Upload::delete` | `modify` on `tool/upload` |

Sources: [upload/admin/controller/tool/upload.php:176-178](), [upload/admin/controller/common/filemanager.php:269-271]()

### Directory Traversal Prevention
The `FileManager` validates that the requested directory path, after being resolved via `realpath`, still resides within the `DIR_IMAGE . 'catalog/'` base path. This prevents attackers from using `../` sequences to browse or delete system files outside the image directory.

Sources: [upload/admin/controller/common/filemanager.php:281-283](), [upload/admin/controller/common/filemanager.php:364-366]()

### File Validation Logic
When uploading via the `FileManager`, the system performs the following checks:
1. **Filename Length**: Must be between 3 and 255 characters [upload/admin/controller/common/filemanager.php:286-288]().
2. **Directory Existence**: Validates the target destination exists [upload/admin/controller/common/filemanager.php:291-293]().
3. **Extension White-listing**: Checks against `config_file_ext_allowed` [upload/admin/controller/common/filemanager.php:314-316]().
4. **MIME Type White-listing**: Checks against `config_file_mime_allowed` [upload/admin/controller/common/filemanager.php:321-323]().

Sources: [upload/admin/controller/common/filemanager.php:286-323]()

## Integration with Admin Forms

Forms like the Store Settings or Product Form use the `data-oc-toggle="image"` attribute on buttons to trigger the File Manager.

```mermaid
sequenceDiagram
    participant Form as "Store Setting Form"
    participant FM as "FileManager Controller"
    participant View as "filemanager.twig"

    Form->>FM: index(target, thumb)
    Note over FM: Capture 'target' (hidden input ID)<br/>and 'thumb' (img ID)
    FM->>View: Render with target/thumb data
    View->>Form: User selects image
    Note over View: JS updates target input value<br/>and replaces thumb src
```

Sources: [upload/admin/controller/common/filemanager.php:24-35](), [upload/admin/view/template/setting/setting.twig:88-91]()

In the Store Settings template, the logo selection is implemented as follows:
- An `<img>` tag with ID `thumb-logo` shows the current selection [upload/admin/view/template/setting/setting.twig:88]().
- A hidden `<input>` with ID `input-logo` stores the relative path [upload/admin/view/template/setting/setting.twig:88]().
- The "Edit" button uses `data-oc-target="#input-logo"` and `data-oc-thumb="#thumb-logo"` to tell the File Manager which elements to update upon selection [upload/admin/view/template/setting/setting.twig:90]().

Sources: [upload/admin/view/template/setting/setting.twig:85-92]()

---

# Page: Security Features

# Security Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/authorize.php](upload/admin/controller/common/authorize.php)
- [upload/admin/controller/common/dashboard.php](upload/admin/controller/common/dashboard.php)
- [upload/admin/controller/common/security.php](upload/admin/controller/common/security.php)
- [upload/admin/controller/cron/gdpr.php](upload/admin/controller/cron/gdpr.php)
- [upload/admin/controller/mail/authorize.php](upload/admin/controller/mail/authorize.php)
- [upload/admin/controller/mail/gdpr.php](upload/admin/controller/mail/gdpr.php)
- [upload/admin/controller/startup/authorize.php](upload/admin/controller/startup/authorize.php)
- [upload/admin/controller/startup/login.php](upload/admin/controller/startup/login.php)
- [upload/admin/controller/startup/permission.php](upload/admin/controller/startup/permission.php)
- [upload/admin/language/en-gb/common/authorize.php](upload/admin/language/en-gb/common/authorize.php)
- [upload/admin/language/en-gb/common/security.php](upload/admin/language/en-gb/common/security.php)
- [upload/admin/language/en-gb/customer/gdpr.php](upload/admin/language/en-gb/customer/gdpr.php)
- [upload/admin/language/en-gb/mail/authorize.php](upload/admin/language/en-gb/mail/authorize.php)
- [upload/admin/language/en-gb/mail/authorize_reset.php](upload/admin/language/en-gb/mail/authorize_reset.php)
- [upload/admin/language/en-gb/mail/gdpr_approve.php](upload/admin/language/en-gb/mail/gdpr_approve.php)
- [upload/admin/language/en-gb/mail/gdpr_delete.php](upload/admin/language/en-gb/mail/gdpr_delete.php)
- [upload/admin/language/en-gb/mail/gdpr_deny.php](upload/admin/language/en-gb/mail/gdpr_deny.php)
- [upload/admin/language/en-gb/mail/gdpr_export.php](upload/admin/language/en-gb/mail/gdpr_export.php)
- [upload/admin/view/template/common/authorize.twig](upload/admin/view/template/common/authorize.twig)
- [upload/admin/view/template/common/authorize_reset.twig](upload/admin/view/template/common/authorize_reset.twig)
- [upload/admin/view/template/common/authorize_unlock.twig](upload/admin/view/template/common/authorize_unlock.twig)
- [upload/admin/view/template/common/dashboard.twig](upload/admin/view/template/common/dashboard.twig)
- [upload/admin/view/template/common/security.twig](upload/admin/view/template/common/security.twig)
- [upload/admin/view/template/common/security_list.twig](upload/admin/view/template/common/security_list.twig)
- [upload/admin/view/template/mail/authorize.twig](upload/admin/view/template/mail/authorize.twig)
- [upload/admin/view/template/mail/authorize_reset.twig](upload/admin/view/template/mail/authorize_reset.twig)
- [upload/admin/view/template/mail/gdpr_approve.twig](upload/admin/view/template/mail/gdpr_approve.twig)
- [upload/admin/view/template/mail/gdpr_delete.twig](upload/admin/view/template/mail/gdpr_delete.twig)
- [upload/admin/view/template/mail/gdpr_deny.twig](upload/admin/view/template/mail/gdpr_deny.twig)
- [upload/admin/view/template/mail/gdpr_export.twig](upload/admin/view/template/mail/gdpr_export.twig)
- [upload/catalog/controller/account/authorize.php](upload/catalog/controller/account/authorize.php)
- [upload/catalog/controller/information/gdpr.php](upload/catalog/controller/information/gdpr.php)
- [upload/catalog/controller/mail/authorize.php](upload/catalog/controller/mail/authorize.php)
- [upload/catalog/controller/startup/authorize.php](upload/catalog/controller/startup/authorize.php)
- [upload/catalog/language/en-gb/account/authorize.php](upload/catalog/language/en-gb/account/authorize.php)
- [upload/catalog/language/en-gb/information/contact.php](upload/catalog/language/en-gb/information/contact.php)
- [upload/catalog/language/en-gb/information/gdpr.php](upload/catalog/language/en-gb/information/gdpr.php)
- [upload/catalog/language/en-gb/mail/gdpr.php](upload/catalog/language/en-gb/mail/gdpr.php)
- [upload/catalog/model/account/gdpr.php](upload/catalog/model/account/gdpr.php)
- [upload/extension/opencart/admin/controller/dashboard/activity.php](upload/extension/opencart/admin/controller/dashboard/activity.php)
- [upload/extension/opencart/admin/controller/dashboard/chart.php](upload/extension/opencart/admin/controller/dashboard/chart.php)
- [upload/extension/opencart/admin/controller/dashboard/customer.php](upload/extension/opencart/admin/controller/dashboard/customer.php)
- [upload/extension/opencart/admin/controller/dashboard/map.php](upload/extension/opencart/admin/controller/dashboard/map.php)
- [upload/extension/opencart/admin/controller/dashboard/online.php](upload/extension/opencart/admin/controller/dashboard/online.php)
- [upload/extension/opencart/admin/controller/dashboard/order.php](upload/extension/opencart/admin/controller/dashboard/order.php)
- [upload/extension/opencart/admin/controller/dashboard/recent.php](upload/extension/opencart/admin/controller/dashboard/recent.php)
- [upload/extension/opencart/admin/controller/dashboard/sale.php](upload/extension/opencart/admin/controller/dashboard/sale.php)
- [upload/extension/opencart/admin/controller/fraud/ddos.php](upload/extension/opencart/admin/controller/fraud/ddos.php)
- [upload/extension/opencart/admin/controller/fraud/ip.php](upload/extension/opencart/admin/controller/fraud/ip.php)
- [upload/extension/opencart/admin/controller/payment/bank_transfer.php](upload/extension/opencart/admin/controller/payment/bank_transfer.php)
- [upload/extension/opencart/admin/controller/shipping/flat.php](upload/extension/opencart/admin/controller/shipping/flat.php)
- [upload/extension/opencart/admin/controller/shipping/free.php](upload/extension/opencart/admin/controller/shipping/free.php)
- [upload/extension/opencart/admin/controller/shipping/item.php](upload/extension/opencart/admin/controller/shipping/item.php)
- [upload/extension/opencart/admin/controller/shipping/pickup.php](upload/extension/opencart/admin/controller/shipping/pickup.php)
- [upload/extension/opencart/admin/controller/shipping/weight.php](upload/extension/opencart/admin/controller/shipping/weight.php)
- [upload/extension/opencart/admin/view/template/fraud/ip.twig](upload/extension/opencart/admin/view/template/fraud/ip.twig)
- [upload/extension/opencart/admin/view/template/fraud/ip_ip.twig](upload/extension/opencart/admin/view/template/fraud/ip_ip.twig)

</details>



This page provides a technical overview of the security mechanisms integrated into OpenCart. It covers the authorization system, two-factor authentication (2FA), CSRF protection, the security dashboard, GDPR compliance tools, and fraud prevention measures.

## 1. Authorization and Permission System

OpenCart employs a Role-Based Access Control (RBAC) system for the administrative interface. Permissions are managed via User Groups and enforced at the controller level during the routing process.

### Permission Enforcement Flow

The `Opencart\Admin\Controller\Startup\Permission` controller intercepts requests to ensure the authenticated user has rights to the requested route.

```mermaid
sequenceDiagram
    participant B as Browser
    participant R as Router
    participant S as Startup/Permission
    participant U as User Library
    participant C as Target Controller

    B->>R: Request route (e.g., "common/security")
    R->>S: before() hook
    S->>U: hasPermission("access", route)
    U-->>S: boolean
    alt Has Access
        S->>C: Dispatch Action
        C->>U: hasPermission("modify", route)
        U-->>C: boolean
        alt Has Modify
            C->>C: Execute logic
        else No Modify
            C-->>B: Error: error_permission
        end
    else No Access
        S-->>B: Redirect to "error/permission"
    end
```

Key files involved:
- **User Library**: `Opencart\System\Library\Cart\User` defines the core logic for `hasPermission()`.
- **Startup Guard**: `Opencart\Admin\Controller\Startup\Permission` handles the global check [upload/admin/controller/startup/permission.php:1]().
- **Modify Check**: Controllers manually check for "modify" permissions before state-changing operations [upload/admin/controller/common/security.php:123-125]().

Sources:
- [upload/admin/controller/startup/permission.php:6-30]()
- [upload/admin/controller/common/security.php:123-125]()

## 2. CSRF Protection via user_token

OpenCart protects the administrative interface from Cross-Site Request Forgery (CSRF) by appending a unique `user_token` to every URL and session-validated request.

### Implementation Details
1. **Token Generation**: Upon successful login, a random string is generated and stored in `$this->session->data['user_token']`.
2. **URL Persistence**: The `Url` library and controllers ensure the token is appended to all internal links.
3. **Validation**: The `Opencart\Admin\Controller\Startup\Login` controller verifies that the `user_token` in the GET/POST request matches the one stored in the session [upload/admin/controller/startup/login.php:54-56]().

Sources:
- [upload/admin/controller/startup/login.php:54-56]()

## 3. Two-Factor Authentication (2FA)

OpenCart supports Two-Factor Authentication for both administrative users and catalog customers. This is managed via the `authorize` controllers and can be configured in the global settings.

### 2FA Process (Admin/Catalog)
- **Trigger**: When a login attempt is detected from a new device or IP, the `startup/authorize` controller redirects the user to an authorization page.
- **Delivery**: A code is typically sent via email using the `mail/authorize` controllers [upload/admin/controller/mail/authorize.php:1]().
- **Validation**: The user must enter the code which is validated against the `customer_authorize` or `user_authorize` tables.

| Entity | Startup Controller | Mail Controller | Template |
| :--- | :--- | :--- | :--- |
| **Admin** | `startup/authorize` [upload/admin/controller/startup/authorize.php]() | `mail/authorize` [upload/admin/controller/mail/authorize.php]() | `common/authorize.twig` [upload/admin/view/template/common/authorize.twig]() |
| **Catalog** | `startup/authorize` [upload/catalog/controller/startup/authorize.php]() | `mail/authorize` [upload/catalog/controller/mail/authorize.php]() | `account/authorize.twig` |

### Admin 2FA Flow
```mermaid
graph TD
    A[Admin Login] --> B{New Device/IP?};
    B -- Yes --> C[Generate `admin_authorize` token];
    C --> D[Set `admin_authorize` cookie];
    D --> E[Redirect to `common/authorize`];
    E --> F[Generate 6-digit code];
    F --> G[Store code in session];
    G --> H[Email code via `mail/authorize`];
    H --> I[Display 2FA input form];
    I --> J[User enters code];
    J --> K[Submit to `common/authorize.save`];
    K --> L{Code matches session?};
    L -- No --> M[Increment attempt count];
    M --> N{Attempts > 2?};
    N -- Yes --> O[Redirect to `common/authorize.reset`];
    N -- No --> I;
    L -- Yes --> P[Reset attempt count];
    P --> Q[Mark token as authorized];
    Q --> R[Redirect to requested page];
    B -- No --> R;
```
Sources:
- [upload/admin/controller/common/authorize.php:10-24]()
- [upload/catalog/controller/account/authorize.php:10-20]()
- [upload/admin/controller/mail/authorize.php:8-15]()

## 4. Security Dashboard & Notifications

The Security Dashboard provides automated checks for common misconfigurations. It is triggered on the main admin dashboard via the `common/security` controller.

### Security Check Logic
The `getList()` method in `Opencart\Admin\Controller\Common\Security` performs the following checks:
- **Install Directory**: Checks if `DIR_OPENCART . 'install/'` still exists [upload/admin/controller/common/security.php:44-50]().
- **Storage Location**: Verifies if `DIR_STORAGE` is located outside the public web root [upload/admin/controller/common/security.php:53-75]().
- **Admin Rename**: Detects if the admin directory is still named `admin` [upload/admin/controller/common/security.php:87-93]().

```mermaid
graph TD
    A["Dashboard index()"] --> B["Security index()"]
    B --> C["getList()"]
    C --> D{"Install Dir?"}
    C --> E{"Storage in Web Root?"}
    C --> F{"Admin Dir default?"}
    D -- "Exists" --> G["Add to Warning List"]
    E -- "Yes" --> G
    F -- "Yes" --> G
    G --> H["Render common/security_list.twig"]
```

Sources:
- [upload/admin/controller/common/security.php:42-111]()
- [upload/admin/view/template/common/security_list.twig:1-20]()

## 5. GDPR Compliance Tools

OpenCart includes a suite of tools to handle General Data Protection Regulation (GDPR) requests, including data portability (export) and the "right to be forgotten" (deletion).

### GDPR Workflow
1. **Request**: Customers submit requests via the storefront [upload/catalog/controller/information/gdpr.php:1]().
2. **Approval**: Administrators manage these requests in **Customer > GDPR**.
3. **Execution**: 
    - **Export**: Generates a JSON/CSV of customer data and emails it via `Opencart\Admin\Controller\Mail\Gdpr.export` [upload/admin/controller/mail/gdpr.php:60-227]().
    - **Deletion**: Anonymizes or deletes the customer record and associated data (addresses, orders) after a configurable limit. This process is often handled by a cron job, as seen in `admin/controller/cron/gdpr.php` [upload/admin/controller/cron/gdpr.php]().

### GDPR Request Processing
```mermaid
graph TD
    C[Customer] -- "Submits GDPR Request" --> F[Frontend `information/gdpr.action`];
    F -- "Adds request to `oc_gdpr` table" --> DB[(Database)];
    DB -- "Admin views requests" --> A[Admin Panel `customer/gdpr`];
    A -- "Admin approves/denies" --> M[Mail Controller `mail/gdpr`];
    M -- "Sends email (export/approve/deny/remove)" --> E[Email Service];
    M -- "Updates `oc_gdpr` status" --> DB;
    subgraph Cron Job
        CR[Cron `cron/gdpr`] -- "Processes pending removal requests" --> DB;
        CR -- "Anonymizes/Deletes data" --> DB;
    end
```

Sources:
- [upload/catalog/controller/information/gdpr.php:1]
- [upload/admin/controller/mail/gdpr.php:60-227]()
- [upload/admin/controller/cron/gdpr.php]()
- [upload/catalog/model/account/gdpr.php]()

## 6. Fraud Detection and IP Management

OpenCart provides IP-based security and fraud detection through several mechanisms:
- **Login Attempts**: Limits failed login attempts per IP/account.
- **IP Blacklisting**: Administrators can ban specific IP addresses from accessing the store. This is often managed through extensions like `extension/opencart/admin/controller/fraud/ip.php` [upload/extension/opencart/admin/controller/fraud/ip.php]().
- **Customer Approval**: New accounts can be held for manual review via the `Customer Approval` system.

Sources:
- [upload/extension/opencart/admin/controller/fraud/ip.php]()

## 7. Storage and File Security

- **Storage Relocation**: The system allows moving the `DIR_STORAGE` directory (containing logs, cache, and uploads) outside the public `public_html` folder via an automated tool [upload/admin/controller/common/security.php:151-260](). The `common/security` controller provides an interface for this operation [upload/admin/controller/common/security.php:147-260]().
- **Upload Validation**: The `tool/upload` controller validates file extensions and MIME types for all customer uploads.

Sources:
- [upload/admin/controller/common/security.php:147-260]()

---

# Page: Installation Process

# Installation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/cron/currency.php](upload/admin/controller/cron/currency.php)
- [upload/admin/controller/event/article.php](upload/admin/controller/event/article.php)
- [upload/admin/controller/event/banner.php](upload/admin/controller/event/banner.php)
- [upload/admin/controller/event/currency.php](upload/admin/controller/event/currency.php)
- [upload/admin/controller/event/language.php](upload/admin/controller/event/language.php)
- [upload/admin/controller/event/setting.php](upload/admin/controller/event/setting.php)
- [upload/install/cli_install.php](upload/install/cli_install.php)
- [upload/install/controller/install/step_2.php](upload/install/controller/install/step_2.php)
- [upload/install/controller/install/step_3.php](upload/install/controller/install/step_3.php)
- [upload/install/controller/install/step_4.php](upload/install/controller/install/step_4.php)
- [upload/install/controller/upgrade/upgrade.php](upload/install/controller/upgrade/upgrade.php)
- [upload/install/controller/upgrade/upgrade_1.php](upload/install/controller/upgrade/upgrade_1.php)
- [upload/install/controller/upgrade/upgrade_2.php](upload/install/controller/upgrade/upgrade_2.php)
- [upload/install/controller/upgrade/upgrade_3.php](upload/install/controller/upgrade/upgrade_3.php)
- [upload/install/controller/upgrade/upgrade_4.php](upload/install/controller/upgrade/upgrade_4.php)
- [upload/install/controller/upgrade/upgrade_5.php](upload/install/controller/upgrade/upgrade_5.php)
- [upload/install/controller/upgrade/upgrade_6.php](upload/install/controller/upgrade/upgrade_6.php)
- [upload/install/controller/upgrade/upgrade_7.php](upload/install/controller/upgrade/upgrade_7.php)
- [upload/install/controller/upgrade/upgrade_8.php](upload/install/controller/upgrade/upgrade_8.php)
- [upload/install/index.php](upload/install/index.php)
- [upload/install/language/en-gb/common/footer.php](upload/install/language/en-gb/common/footer.php)
- [upload/install/language/en-gb/install/step_1.php](upload/install/language/en-gb/install/step_1.php)
- [upload/install/language/en-gb/install/step_2.php](upload/install/language/en-gb/install/step_2.php)
- [upload/install/language/en-gb/install/step_3.php](upload/install/language/en-gb/install/step_3.php)
- [upload/install/language/en-gb/install/step_4.php](upload/install/language/en-gb/install/step_4.php)
- [upload/install/language/en-gb/upgrade/upgrade.php](upload/install/language/en-gb/upgrade/upgrade.php)
- [upload/install/model/install/install.php](upload/install/model/install/install.php)
- [upload/install/opencart-en-gb.sql](upload/install/opencart-en-gb.sql)
- [upload/install/opencart-fr-fr.sql](upload/install/opencart-fr-fr.sql)
- [upload/install/view/stylesheet/bootstrap.css](upload/install/view/stylesheet/bootstrap.css)
- [upload/install/view/stylesheet/stylesheet.css](upload/install/view/stylesheet/stylesheet.css)
- [upload/install/view/template/common/footer.twig](upload/install/view/template/common/footer.twig)
- [upload/install/view/template/common/header.twig](upload/install/view/template/common/header.twig)
- [upload/install/view/template/install/step_1.twig](upload/install/view/template/install/step_1.twig)
- [upload/install/view/template/install/step_2.twig](upload/install/view/template/install/step_2.twig)
- [upload/install/view/template/install/step_3.twig](upload/install/view/template/install/step_3.twig)
- [upload/install/view/template/install/step_4.twig](upload/install/view/template/install/step_4.twig)
- [upload/install/view/template/upgrade/upgrade.twig](upload/install/view/template/upgrade/upgrade.twig)

</details>



This page documents the OpenCart installation and initial setup process, covering both the web-based wizard and the command-line interface (CLI) installer. The installation process validates system requirements, generates the database schema, populates initial data, and creates the `config.php` files required for the application to function.

## Overview of the Installation Process

The installation is managed by a dedicated `Install` application context, separate from the `Catalog` and `Admin` contexts. It uses the same MVC architecture and registry pattern as the core framework.

### Installation Flow Diagram
The following diagram illustrates the transition from the initial request to the completion of the setup.

```mermaid
flowchart TD
    Start["index.php (Root)"] --> CheckConfig{"config.php exists?"}
    CheckConfig -- "No" --> RedirectInstall["Redirect to install/index.php"]
    CheckConfig -- "Yes" --> Boot["Boot Catalog/Admin"]
    
    RedirectInstall --> Step1["Step 1: License (step_1)"]
    Step1 --> Step2["Step 2: Pre-Installation (step_2)"]
    Step2 --> Step3["Step 3: Configuration (step_3)"]
    Step3 --> Step4["Step 4: Finished (step_4)"]
    
    subgraph "Code Entities"
        Step2Controller["Opencart\\Install\\Controller\\Install\\Step2"]
        Step3Controller["Opencart\\Install\\Controller\\Install\\Step3"]
        InstallModel["Opencart\\Install\\Model\\Install\\Install"]
    end
    
    Step2 -.-> Step2Controller
    Step3 -.-> Step3Controller
    Step3Controller --> InstallModel
```
Sources: [upload/install/index.php:15-43]()

## Web-Based Installer Wizard

The web installer is a 4-step process driven by controllers in `upload/install/controller/install/`.

### Step 1: License Agreement
Displays the license terms. The user must accept to proceed to the next route `install/step_2`.

Sources: [upload/install/view/template/install/step_1.twig]()

### Step 2: Pre-Installation Requirements
The `Step2::index()` method performs environment validation. It checks:
- **PHP Version**: Requires PHP 8.0+ [upload/install/controller/install/step_2.php:55]().
- **PHP Settings**: Validates `file_uploads` is ON and `session.auto_start` is OFF [upload/install/controller/install/step_2.php:82-84]().
- **Extensions**: Verifies `mysqli` or `pdo`, `gd`, `curl`, `openssl`, `zip`, `iconv` or `mbstring` [upload/install/controller/install/step_2.php:86-101]().
- **Write Permissions**: Checks if `config.php` and `admin/config.php` are writable [upload/install/controller/install/step_2.php:107-122]().

Sources: [upload/install/controller/install/step_2.php:54-125](), [upload/install/controller/install/step_2.php:142-230]()

### Step 3: Configuration and Execution
This is the core functional step where the database is initialized and the admin user is created.

#### 1. Input Validation
The `Step3::save()` method validates database credentials and administrator details. It attempts to instantiate a `\Opencart\System\Library\DB` object to verify the connection [upload/install/controller/install/step_3.php:117-135]().

#### 2. Database Initialization
The controller calls `model_install_install->database($data)` [upload/install/controller/install/step_3.php:162](). This model:
- Loads the `db_schema` helper [upload/install/model/install/install.php:25]().
- Drops existing tables with the specified prefix [upload/install/model/install/install.php:40-42]().
- Iterates through the schema array from `oc_db_schema()` to execute `CREATE TABLE` statements [upload/install/model/install/install.php:45-79]().
- Executes the `opencart.sql` file (e.g., `opencart-en-gb.sql`) located in the installation directory to seed initial data [upload/install/model/install/install.php:92-115]().
- Creates the primary administrator user in the `user` table [upload/install/model/install/install.php:122-124]().

#### 3. Config Generation
The installer generates two `config.php` files by concatenating strings of PHP `define()` statements and writing them to the filesystem. One for the catalog application [upload/install/controller/install/step_3.php:165-209]() and one for the admin application [upload/install/controller/install/step_3.php:221-269]().

Sources: [upload/install/controller/install/step_3.php:82-162](), [upload/install/model/install/install.php:22-139](), [upload/install/controller/install/step_3.php:165-269]()

### Step 4: Completion
Displays a success message and provides links to the storefront and admin dashboard. It includes a critical security warning to delete the `install/` directory.

Sources: [upload/install/controller/install/step_4.php:14-35]()

## CLI Installer

OpenCart provides `cli_install.php` for automated deployments. It bypasses the web UI but executes the same logic found in the controllers and models.

### CLI Execution Logic
The `CliInstall` class extends the base `Controller` [upload/install/cli_install.php:99](). It parses command line arguments into an `$option` array [upload/install/cli_install.php:154-166]() and performs validation [upload/install/cli_install.php:188-241]().

```mermaid
sequenceDiagram
    participant CLI as cli_install.php
    participant Registry as System\Engine\Registry
    participant Model as Install\Model\Install
    participant DB as System\Library\DB

    CLI->>Registry: set('request', Request) [upload/install/cli_install.php:76]()
    CLI->>CLI: index() [upload/install/cli_install.php:105]()
    CLI->>CLI: install($argv) [upload/install/cli_install.php:120]()
    CLI->>CLI: validateRequirements() [upload/install/cli_install.php:201-241]()
    CLI->>DB: new DB($db_options) [upload/install/cli_install.php:250]()
    CLI->>Model: database($config_data) [upload/install/cli_install.php:280]()
    Model->>DB: query(CREATE TABLE...) [upload/install/model/install/install.php:78]()
    CLI->>CLI: writeConfigFiles() [upload/install/cli_install.php:283-347]()
    CLI-->>CLI: Output "SUCCESS" [upload/install/cli_install.php:350]()
```

### Usage Example
```bash
php install/cli_install.php install --username admin --password password --email info@example.com --http_server http://localhost/ --db_driver mysqli --db_hostname localhost --db_username root --db_database opencart --db_port 3306 --db_prefix oc_
```

Sources: [upload/install/cli_install.php:9-28](), [upload/install/cli_install.php:99-129](), [upload/install/cli_install.php:138-199]()

## Technical Implementation Details

### Database Schema Creation
The system uses a helper-based approach to define the database structure. The `oc_db_schema()` function [upload/system/helper/db_schema.php:3]() returns a multi-dimensional array representing the entire OpenCart table structure.

| Entity | Code Reference |
| :--- | :--- |
| **Schema Definition** | `upload/system/helper/db_schema.php` |
| **Table Creation Loop** | `Opencart\Install\Model\Install\Install::database()` [upload/install/model/install/install.php:45-79]() |
| **Initial Data Seed** | `upload/install/opencart-en-gb.sql` (or other language-specific SQL files like `opencart-fr-fr.sql`) |

Sources: [upload/system/helper/db_schema.php](), [upload/install/model/install/install.php:45-79](), [upload/install/opencart-en-gb.sql](), [upload/install/opencart-fr-fr.sql]()

### Configuration File Template
The installer generates `config.php` with the following key constant groups:
- **APPLICATION**: Defines the context (`Catalog` or `Admin`) [upload/install/controller/install/step_3.php:168]().
- **HTTP**: Defines `HTTP_SERVER` [upload/install/controller/install/step_3.php:171]().
- **DIR**: Defines absolute paths to `DIR_OPENCART`, `DIR_APPLICATION`, `DIR_EXTENSION`, `DIR_IMAGE`, `DIR_SYSTEM`, `DIR_STORAGE`, `DIR_LANGUAGE`, `DIR_TEMPLATE`, `DIR_CONFIG`, `DIR_CACHE`, `DIR_DOWNLOAD`, `DIR_LOGS`, `DIR_SESSION`, `DIR_UPLOAD` [upload/install/controller/install/step_3.php:174-190]().
- **DB**: Defines `DB_DRIVER`, `DB_HOSTNAME`, `DB_USERNAME`, `DB_PASSWORD`, `DB_DATABASE`, `DB_PORT`, `DB_PREFIX`, `DB_SSL_KEY`, `DB_SSL_CERT`, `DB_SSL_CA` [upload/install/controller/install/step_3.php:193-209]().

Sources: [upload/install/controller/install/step_3.php:165-209](), [upload/install/controller/install/step_3.php:221-255]()

### File Permissions and Security
During installation, the system checks for writability of the root directory and configuration files [upload/install/controller/install/step_2.php:107-122](). Post-installation, the `index.php` of both Catalog and Admin will check if `DIR_APPLICATION` is defined; if not, they redirect back to the installer.

Sources: [upload/install/index.php:15-16](), [upload/install/controller/install/step_2.php:107-122]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Lint.yml](.github/workflows/Lint.yml)
- [.php-cs-fixer.php](.php-cs-fixer.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [phpstan.neon](phpstan.neon)
- [tools/php-cs-fixer.phar](tools/php-cs-fixer.phar)
- [tools/phpstan.phar](tools/phpstan.phar)
- [tools/phpstan/LoadedProperty.php](tools/phpstan/LoadedProperty.php)
- [tools/phpstan/RegistryPropertyReflectionExtension.php](tools/phpstan/RegistryPropertyReflectionExtension.php)
- [upload/assets/framework/component/currency.js](upload/assets/framework/component/currency.js)
- [upload/assets/framework/component/modal.js](upload/assets/framework/component/modal.js)
- [upload/assets/framework/component/pagination.js](upload/assets/framework/component/pagination.js)
- [upload/assets/framework/library/cart.js](upload/assets/framework/library/cart.js)
- [upload/assets/framework/library/config.js](upload/assets/framework/library/config.js)
- [upload/assets/framework/library/currency.js](upload/assets/framework/library/currency.js)
- [upload/assets/framework/library/language.js](upload/assets/framework/library/language.js)
- [upload/assets/framework/library/loader.js](upload/assets/framework/library/loader.js)
- [upload/assets/framework/library/local.js](upload/assets/framework/library/local.js)
- [upload/assets/framework/library/session.js](upload/assets/framework/library/session.js)
- [upload/assets/framework/library/storage.js](upload/assets/framework/library/storage.js)
- [upload/assets/framework/library/tax.js](upload/assets/framework/library/tax.js)
- [upload/assets/framework/library/template.js](upload/assets/framework/library/template.js)
- [upload/assets/framework/library/webcomponent.js](upload/assets/framework/library/webcomponent.js)
- [upload/system/library/session/redis.php](upload/system/library/session/redis.php)
- [upload/system/storage/vendor/autoload.php](upload/system/storage/vendor/autoload.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/Connect/ConnectClient.php](upload/system/storage/vendor/aws/aws-sdk-php/src/Connect/ConnectClient.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/SageMaker/SageMakerClient.php](upload/system/storage/vendor/aws/aws-sdk-php/src/SageMaker/SageMakerClient.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/Sdk.php](upload/system/storage/vendor/aws/aws-sdk-php/src/Sdk.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/bedrock-runtime/2023-09-30/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/bedrock-runtime/2023-09-30/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/codebuild/2016-10-06/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/codebuild/2016-10-06/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/cognito-idp/2016-04-18/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/cognito-idp/2016-04-18/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/connect/2017-08-08/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/connect/2017-08-08/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/connect/2017-08-08/paginators-1.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/connect/2017-08-08/paginators-1.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/ec2/2016-11-15/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/ec2/2016-11-15/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/endpoints.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/endpoints.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/fms/2018-01-01/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/fms/2018-01-01/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/fsx/2018-03-01/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/fsx/2018-03-01/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/glue/2017-03-31/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/glue/2017-03-31/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/opensearch/2021-01-01/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/opensearch/2021-01-01/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/s3/2006-03-01/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/s3/2006-03-01/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/sagemaker/2017-07-24/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/sagemaker/2017-07-24/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/sagemaker/2017-07-24/paginators-1.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/sagemaker/2017-07-24/paginators-1.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/securityhub/2018-10-26/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/securityhub/2018-10-26/api-2.json.php)
- [upload/system/storage/vendor/bin/pscss](upload/system/storage/vendor/bin/pscss)
- [upload/system/storage/vendor/composer/autoload_static.php](upload/system/storage/vendor/composer/autoload_static.php)
- [upload/system/storage/vendor/composer/installed.json](upload/system/storage/vendor/composer/installed.json)
- [upload/system/storage/vendor/composer/installed.php](upload/system/storage/vendor/composer/installed.php)

</details>



This section provides an overview of key developer-facing aspects of the OpenCart platform. It covers the client-side JavaScript framework, the REST API for headless integrations, the reporting extension system, and integrations with the OpenBay marketplace. Each topic is introduced at a high level, with links to dedicated child pages for in-depth technical details.

## JavaScript Framework and Web Components

OpenCart utilizes a client-side JavaScript framework located in `upload/assets/framework/` to manage various frontend functionalities. This framework includes several core libraries that handle common tasks such as templating, data loading, and state management.

The `Loader` class (`upload/assets/framework/library/loader.js` [7-84]()) acts as a central point for asynchronously loading other framework libraries and resources like configurations, languages, and templates. For instance, it can fetch configuration files using the `config()` method [upload/assets/framework/library/loader.js:87-95]() or render templates via the `template()` method [upload/assets/framework/library/loader.js:59-67]().

The `template` library, which uses `curlytag` [upload/assets/framework/library/template.js:1](), provides a Twig-like templating engine for client-side rendering, supporting various control structures like `if`, `for`, and `switch`, as well as filters for data manipulation.

Other essential libraries within this framework include:
- `Config`: Manages configuration data, allowing for dynamic loading of JSON configuration files [upload/assets/framework/library/config.js:1-65]().
- `Language`: Handles language string loading from JSON files [upload/assets/framework/library/language.js:1-65]().
- `Storage`: Provides a mechanism for fetching and caching data, often used for localization data like currencies and tax rates [upload/assets/framework/library/storage.js:1-65]().
- `Cart`: Manages shopping cart logic, including adding and removing items [upload/assets/framework/library/cart.js:12-20](). It interacts with other libraries like `session` and `tax` [upload/assets/framework/library/cart.js:3-5]().
- `Currency`: Provides functionality for formatting and converting currency values [upload/assets/framework/library/currency.js:5-61]().
- `Tax`: Handles tax calculations based on geo-zones and tax classes [upload/assets/framework/library/tax.js:11-109]().
- `Session`: Manages client-side session data [upload/assets/framework/library/session.js]().

Additionally, the admin interface uses `common.js` for AJAX patterns and custom HTML elements like `<x-switch>`, `<x-currency>`, and `<x-country>` to enhance user interaction. These custom elements extend the `WebComponent` class [upload/assets/framework/library/webcomponent.js:1](), providing reactive behavior.

For details, see [JavaScript Framework and Web Components](#14.1).

### JavaScript Framework Core Libraries
```mermaid
graph TD
    Loader["Loader (loader.js)"] --> Config["Config (config.js)"]
    Loader --> Event["Event (event.js)"]
    Loader --> Language["Language (language.js)"]
    Loader --> Storage["Storage (storage.js)"]
    Loader --> Template["Template (template.js)"]
    Loader --> Session["Session (session.js)"]
    Loader --> Cart["Cart (cart.js)"]
    Loader --> Tax["Tax (tax.js)"]

    Template -- "Uses" --> Curlytag["curlytag (curlytag.js)"]
    Cart -- "Uses" --> Session
    Cart -- "Uses" --> Tax
    Tax -- "Loads data from" --> Storage
    Currency["Currency (currency.js)"] -- "Loads data from" --> Storage
    WebComponent["WebComponent (webcomponent.js)"] -- "Extended by" --> XSwitch["x-switch"]
    WebComponent -- "Extended by" --> XCurrency["x-currency (component/currency.js)"]
    WebComponent -- "Extended by" --> XCountry["x-country"]
```
Sources:
- `upload/assets/framework/library/loader.js`
- `upload/assets/framework/library/config.js`
- `upload/assets/framework/library/language.js`
- `upload/assets/framework/library/storage.js`
- `upload/assets/framework/library/template.js`
- `upload/assets/framework/library/cart.js`
- `upload/assets/framework/library/currency.js`
- `upload/assets/framework/library/tax.js`
- `upload/assets/framework/library/session.js`
- `upload/assets/framework/library/webcomponent.js`
- `upload/assets/framework/component/currency.js`

## REST API

OpenCart provides a RESTful API primarily for headless e-commerce integrations and for the admin order editor. This API allows external applications to interact with the OpenCart catalog data programmatically.

Key aspects of the REST API include:
- **API Authentication**: Secure access to API endpoints.
- **`sale/order`**: Endpoints for managing orders, including creation, retrieval, and updates.
- **`sale/cart`**: Endpoints for managing the shopping cart, allowing additions, removals, and updates to cart contents.
- **`sale/customer`**: Endpoints for customer management, such as registration, login, and retrieving customer details.
- **`sale/shipping`**: Endpoints related to shipping methods and calculations.
- **`sale/payment`**: Endpoints for processing payments and managing payment methods.

This API facilitates building custom storefronts, mobile applications, or integrating OpenCart with other business systems.

For details, see [REST API](#14.2).

## Reporting and Analytics Extensions

OpenCart includes a robust reporting extension system that allows administrators to gain insights into various aspects of their store's performance. The system is designed to be extensible, enabling developers to create custom reports.

Reports are typically implemented as extensions, with dedicated controllers and models. For example, the `ProductViewed` report is handled by `upload/extension/opencart/admin/controller/report/product_viewed.php` [1-229]() and its corresponding model. Similarly, `SaleOrder` report is managed by `upload/extension/opencart/admin/controller/report/sale_order.php` [1-219]().

The core reporting areas include:
- **Sales Reports**: Such as `SaleOrder` [upload/extension/opencart/admin/controller/report/sale_order.php](), `SaleTax` [upload/extension/opencart/admin/controller/report/sale_tax.php](), `SaleShipping` [upload/extension/opencart/admin/controller/report/sale_shipping.php](), and `SaleCoupon` [upload/extension/opencart/admin/controller/report/sale_coupon.php]().
- **Customer Reports**: Including `CustomerOrder` [upload/extension/opencart/admin/controller/report/customer_order.php](), `CustomerActivity` [upload/extension/opencart/admin/controller/report/customer_activity.php](), `CustomerSearch` [upload/extension/opencart/admin/controller/report/customer_search.php](), and `CustomerTransaction` [upload/extension/opencart/admin/controller/report/customer_transaction.php]().
- **Product Reports**: Such as `ProductViewed` [upload/extension/opencart/admin/controller/report/product_viewed.php]() and `ProductPurchased` [upload/extension/opencart/admin/controller/report/product_purchased.php]().
- **Marketing Reports**: For tracking marketing campaign effectiveness, like the `Marketing` report [upload/extension/opencart/admin/controller/report/marketing.php]().
- **Subscription Reports**: For recurring payment and subscription analytics.

Developers can create new report extensions by following the existing structure of controllers and models, registering them within the OpenCart extension system.

For details, see [Reporting and Analytics Extensions](#14.3).

### Reporting Extension Structure
```mermaid
graph TD
    A[Admin Panel] --> B{Report Extension Controller}
    B --> C[Model (e.g., model_extension_opencart_report_product_viewed)]
    C --> D[Database]
    B --> E[View (e.g., product_viewed_form.twig)]

    subgraph "Example: Product Viewed Report"
        B_PV["Controller: ProductViewed (extension/opencart/admin/controller/report/product_viewed.php)"]
        C_PV["Model: model_extension_opencart_report_product_viewed"]
        E_PV["View: product_viewed_form.twig"]
    end

    B_PV -- "Loads language, sets title, breadcrumbs" --> A
    B_PV -- "Calls model methods (e.g., getTotal(), getViewed())" --> C_PV
    C_PV -- "Queries product data" --> D
    B_PV -- "Renders report data" --> E_PV
```
Sources:
- `upload/extension/opencart/admin/controller/report/product_viewed.php`
- `upload/extension/opencart/admin/controller/report/sale_order.php`
- `upload/extension/opencart/admin/controller/report/sale_coupon.php`
- `upload/extension/opencart/admin/controller/report/sale_return.php`
- `upload/extension/opencart/admin/controller/report/customer_order.php`
- `upload/extension/opencart/admin/controller/report/product_purchased.php`
- `upload/extension/opencart/admin/controller/report/sale_shipping.php`
- `upload/extension/opencart/admin/controller/report/sale_tax.php`
- `upload/extension/opencart/admin/controller/report/marketing.php`
- `upload/extension/opencart/admin/controller/report/customer_transaction.php`
- `upload/extension/opencart/admin/controller/report/customer_search.php`
- `upload/extension/opencart/admin/controller/report/customer_activity.php`

---

# Page: JavaScript Framework and Web Components

# JavaScript Framework and Web Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/header.php](upload/admin/controller/common/header.php)
- [upload/admin/view/javascript/common.js](upload/admin/view/javascript/common.js)
- [upload/admin/view/javascript/index.js](upload/admin/view/javascript/index.js)
- [upload/admin/view/sass/stylesheet.scss](upload/admin/view/sass/stylesheet.scss)
- [upload/admin/view/stylesheet/stylesheet.css](upload/admin/view/stylesheet/stylesheet.css)
- [upload/admin/view/template/common/header.twig](upload/admin/view/template/common/header.twig)
- [upload/assets/framework/component/currency.js](upload/assets/framework/component/currency.js)
- [upload/assets/framework/component/include.js](upload/assets/framework/component/include.js)
- [upload/assets/framework/component/modal.js](upload/assets/framework/component/modal.js)
- [upload/assets/framework/component/pagination.js](upload/assets/framework/component/pagination.js)
- [upload/assets/framework/component/weight.js](upload/assets/framework/component/weight.js)
- [upload/assets/framework/input/switch.js](upload/assets/framework/input/switch.js)
- [upload/assets/framework/library/cart.js](upload/assets/framework/library/cart.js)
- [upload/assets/framework/library/config.js](upload/assets/framework/library/config.js)
- [upload/assets/framework/library/controller.js](upload/assets/framework/library/controller.js)
- [upload/assets/framework/library/currency.js](upload/assets/framework/library/currency.js)
- [upload/assets/framework/library/element.js](upload/assets/framework/library/element.js)
- [upload/assets/framework/library/language.js](upload/assets/framework/library/language.js)
- [upload/assets/framework/library/loader.js](upload/assets/framework/library/loader.js)
- [upload/assets/framework/library/local.js](upload/assets/framework/library/local.js)
- [upload/assets/framework/library/session.js](upload/assets/framework/library/session.js)
- [upload/assets/framework/library/storage.js](upload/assets/framework/library/storage.js)
- [upload/assets/framework/library/tax.js](upload/assets/framework/library/tax.js)
- [upload/assets/framework/library/template.js](upload/assets/framework/library/template.js)
- [upload/assets/framework/library/webcomponent.js](upload/assets/framework/library/webcomponent.js)
- [upload/catalog/controller/account/wishlist.php](upload/catalog/controller/account/wishlist.php)
- [upload/catalog/controller/checkout/cart.php](upload/catalog/controller/checkout/cart.php)
- [upload/catalog/controller/checkout/confirm.php](upload/catalog/controller/checkout/confirm.php)
- [upload/catalog/controller/common/cart.php](upload/catalog/controller/common/cart.php)
- [upload/catalog/controller/common/header.php](upload/catalog/controller/common/header.php)
- [upload/catalog/model/checkout/cart.php](upload/catalog/model/checkout/cart.php)
- [upload/catalog/view/javascript/account/affiliate.js](upload/catalog/view/javascript/account/affiliate.js)
- [upload/catalog/view/javascript/account/order.js](upload/catalog/view/javascript/account/order.js)
- [upload/catalog/view/javascript/account/register.js](upload/catalog/view/javascript/account/register.js)
- [upload/catalog/view/javascript/account/subscription.js](upload/catalog/view/javascript/account/subscription.js)
- [upload/catalog/view/javascript/common.js](upload/catalog/view/javascript/common.js)
- [upload/catalog/view/javascript/common/currency.js](upload/catalog/view/javascript/common/currency.js)
- [upload/catalog/view/javascript/common/footer.js](upload/catalog/view/javascript/common/footer.js)
- [upload/catalog/view/javascript/common/header.js](upload/catalog/view/javascript/common/header.js)
- [upload/catalog/view/javascript/common/home.js](upload/catalog/view/javascript/common/home.js)
- [upload/catalog/view/javascript/common/language.js](upload/catalog/view/javascript/common/language.js)
- [upload/catalog/view/javascript/common/menu.js](upload/catalog/view/javascript/common/menu.js)
- [upload/catalog/view/javascript/common/search.js](upload/catalog/view/javascript/common/search.js)
- [upload/catalog/view/javascript/index.js](upload/catalog/view/javascript/index.js)
- [upload/index.html](upload/index.html)

</details>



The OpenCart client-side architecture utilizes a modular JavaScript framework located in `upload/assets/framework`. This framework provides essential services such as a custom template engine, state management, and localized formatting. In the administrative interface, these libraries are integrated via `common.js` to handle asynchronous form submissions and UI interactions using standardized AJAX patterns and custom HTML elements.

## Framework Core Libraries

The framework is organized into specialized libraries that mirror server-side logic, ensuring consistency in data handling between the PHP backend and the JavaScript frontend.

### Template Engine (CurlyTag)
The `CurlyTag` class is a custom implementation of a template engine inspired by Twig, Django, and Nunjucks syntax `[upload/assets/framework/library/template.js:1-2]()`. It supports a wide range of tags including conditionals (`if`, `unless`), loops (`for`), and structural components (`block`, `include`, `switch`) `[upload/assets/framework/library/template.js:10-34]()`.

**Key Features:**
*   **Filters:** Includes a robust set of filters for HTML escaping (`e`), string manipulation (`truncate`, `wordcount`), and array operations (`batch`, `sort`, `sum`) `[upload/assets/framework/library/template.js:73-207]()`.
*   **Caching:** Implements a `Map` to cache compiled templates for performance `[upload/assets/framework/library/template.js:8]()`.
*   **Logic Handling:** Supports complex expressions and operators within template tags.

### Localization and Commerce
*   **Currency:** Provides formatting for monetary values based on currency codes, handling decimal places and symbols `[upload/assets/framework/library/currency.js:1-15]()`.
*   **Tax:** Calculates taxes for products, mirroring the server-side `Tax` library logic `[upload/assets/framework/library/tax.js:1-10]()`.
*   **Language:** Manages translation strings and localization settings `[upload/assets/framework/library/language.js:1-10]()`.

### State and Storage
*   **Config:** Provides a client-side key-value store for system settings `[upload/assets/framework/library/config.js:1-10]()`.
*   **Session:** Manages session-persistent data `[upload/assets/framework/library/session.js:1-10]()`.
*   **Storage/Local:** Abstractions for `localStorage` and `sessionStorage` to persist data across browser refreshes `[upload/assets/framework/library/storage.js:1-10](), [upload/assets/framework/library/local.js:1-10]()`.

### Data Flow: Library Interaction
The following diagram illustrates how the framework libraries interact to process and display data.

**Framework Library Interaction Map**
```mermaid
graph TD
    subgraph "Framework_Core"
        "Registry[registry]" --> "Loader[loader]"
        "Loader[loader]" --> "Template[CurlyTag]"
    end

    subgraph "Commerce_Logic"
        "Cart[cart]" --> "Tax[tax]"
        "Tax[tax]" --> "Currency[currency]"
    end

    subgraph "Data_Persistence"
        "Config[config]"
        "Session[session]"
        "Storage[storage]"
    end

    "Template[CurlyTag]" -- "Uses Filters" --> "Currency[currency]"
    "Template[CurlyTag]" -- "Reads Settings" --> "Config[config]"
    "Cart[cart]" -- "Stores State" --> "Session[session]"
```
Sources: `[upload/assets/framework/library/template.js:10-34]()`, `[upload/admin/view/javascript/common.js:1]()`, `[upload/catalog/view/javascript/common.js:1]()`.

---

## Admin AJAX Patterns

The Admin interface relies heavily on `common.js` to provide a seamless user experience. It uses jQuery and a custom "Observe" pattern to manage dynamic DOM changes.

### Standardized Form Submission
Forms marked with `data-oc-toggle="ajax"` are automatically intercepted and submitted via AJAX `[upload/admin/view/javascript/common.js:108-123]()`.

**Implementation Details:**
1.  **Loading State:** The submit button is placed in a "loading" state, showing a spinner and disabling input `[upload/admin/view/javascript/common.js:130](), [upload/admin/view/javascript/common.js:41-67]()`.
2.  **Validation:** If the response contains an `error` object, the script automatically applies the `is-invalid` class to corresponding input IDs (e.g., `#input-name`) and populates error feedback containers `[upload/admin/view/javascript/common.js:150-159]()`.
3.  **Success Actions:** Upon success, the script can trigger a redirect or refresh a specific DOM element using `data-oc-load` and `data-oc-target` attributes `[upload/admin/view/javascript/common.js:161-171]()`.

### The Observe Pattern
OpenCart implements a jQuery extension `.observe()` that utilizes the `MutationObserver` API `[upload/admin/view/javascript/common.js:91-101]()`. This is primarily used to handle alerts; when a new alert is prepended to `#alert`, the observer automatically triggers a fade-out and removal after 3 seconds `[upload/admin/view/javascript/common.js:32-38]()`.

**AJAX Request Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant DOM as "Form[data-oc-toggle=ajax]"
    participant JS as "common.js (submit handler)"
    participant S as "Server (Controller)"

    U->>DOM: Clicks Submit
    JS->>JS: "button('loading') [Line 130]"
    JS->>S: "$.ajax(action, method, data) [Line 123]"
    S-->>JS: "JSON Response {error, success, redirect}"
    alt has error
        JS->>DOM: "Add .is-invalid to inputs [Line 156]"
    else has success
        JS->>JS: "prepend alert [Line 162]"
        JS->>DOM: "load(data-oc-load) into target [Line 169]"
    end
    JS->>JS: "button('reset') [Line 133]"
```
Sources: `[upload/admin/view/javascript/common.js:104-183]()`.

---

## Web Components and Custom Elements

OpenCart 4 introduced custom HTML elements to standardize complex UI widgets. These elements encapsulate logic for currency selection, country/zone filtering, and toggle switches. The base class for these components is `WebComponent` `[upload/assets/framework/library/webcomponent.js:1-96]()`.

### WebComponent Base Class
The `WebComponent` class extends `HTMLElement` and provides lifecycle callbacks and reactive attribute handling `[upload/assets/framework/library/webcomponent.js:1-96]()`.
*   **`constructor()`**: Attaches event listeners for attribute changes to trigger `update()` `[upload/assets/framework/library/webcomponent.js:3-8]()`.
*   **`connectedCallback()`**: Called when the element is added to the DOM. Calls `connected()` if defined and `update()` to render content `[upload/assets/framework/library/webcomponent.js:11-19]()`.
*   **`update()`**: Asynchronously renders the component's content. It uses `this.render()` to get the HTML output, then processes `data-bind` attributes to create references to child elements and `data-on` attributes to attach event listeners `[upload/assets/framework/library/webcomponent.js:21-61]()`.
*   **`disconnectedCallback()`**: Called when the element is removed from the DOM. Calls `disconnected()` if defined `[upload/assets/framework/library/webcomponent.js:63-67]()`.
*   **`attributeChangedCallback(name, value_old, value_new)`**: Dispatches a custom event `[${name}]` when an observed attribute changes, triggering the `update()` method `[upload/assets/framework/library/webcomponent.js:79-95]()`.

### Custom Element Definitions
| Element | Purpose | Logic Location |
| :--- | :--- | :--- |
| `<x-switch>` | Standardized toggle switch replacing checkboxes. | `upload/assets/framework/input/switch.js` |
| `<x-currency>` | Handles currency formatting and selection. | `upload/assets/framework/component/currency.js` |
| `<x-country>` | Cascading dropdown for Country and Zone selection. | `upload/assets/framework/component/country.js` |

### AJAX Upload Handler
The framework provides a global upload handler triggered by `[data-oc-toggle='upload']` `[upload/admin/view/javascript/common.js:186]()`. It dynamically creates a hidden form and file input, executes the upload to the specified `formaction`, and returns the resulting file code or error `[upload/admin/view/javascript/common.js:190-210]()`.

---

## Catalog Integration

While the Admin uses a heavy AJAX pattern, the Catalog side uses the framework libraries more sparingly for specific features like the shopping cart and currency switching.

### Initialization
The Catalog `common.js` imports the `registry`, `factory`, and `loader` from the framework index `[upload/catalog/view/javascript/index.js:1]()`. It shares the same AJAX form submission logic as the Admin, allowing frontend forms (like the contact page or product reviews) to benefit from standardized validation and success handling `[upload/catalog/view/javascript/common.js:97-185]()`.

### Product Interaction
Product pages often include specific scripts (e.g., `catalog/view/javascript/product.js`) to handle variant selection and dynamic price updates using the `currency` and `tax` libraries `[upload/catalog/controller/product/product.php:37]()`. The cart functionality, including adding, updating, and removing products, is managed by the `cart` library `[upload/assets/framework/library/cart.js:1-10]()` and integrated into the common header and checkout processes `[upload/catalog/controller/common/cart.php:1-142](), [upload/catalog/controller/checkout/cart.php:1-200]()`.

**Catalog JavaScript Dependencies**
```mermaid
graph TD
    subgraph "Catalog_Frontend"
        "common.js" --> "index.js"
        "index.js" --> "registry"
        "index.js" --> "factory"
        "index.js" --> "loader"
    end

    subgraph "Framework_Libraries"
        "registry"
        "factory"
        "loader"
        "cart"
        "tax"
        "currency"
        "session"
        "storage"
        "config"
        "language"
        "template"
    end

    "common.js" -- "AJAX Form Handling" --> "jQuery"
    "common.js" -- "Uses" --> "cart"
    "common.js" -- "Uses" --> "currency"
    "common.js" -- "Uses" --> "tax"

    "common/header.php" -- "Loads JS" --> "common/header.js"
    "common/cart.php" -- "Loads JS" --> "common/cart.js"
    "checkout/cart.php" -- "Loads JS" --> "checkout/cart.js"
    "account/wishlist.php" -- "Loads JS" --> "account/wishlist.js"

    "common/header.js" --> "currency"
    "common/header.js" --> "language"
    "common/header.js" --> "cart"
    "common/header.js" --> "search"
```
Sources:
*   `upload/assets/framework/library/template.js`
*   `upload/admin/view/javascript/common.js`
*   `upload/catalog/view/javascript/common.js`
*   `upload/assets/framework/library/currency.js`
*   `upload/assets/framework/library/tax.js`
*   `upload/assets/framework/library/webcomponent.js`
*   `upload/assets/framework/input/switch.js`
*   `upload/assets/framework/component/currency.js`
*   `upload/assets/framework/component/country.js`
*   `upload/catalog/view/javascript/index.js`
*   `upload/assets/framework/library/cart.js`
*   `upload/catalog/controller/common/cart.php`
*   `upload/catalog/controller/checkout/cart.php`
*   `upload/catalog/controller/common/header.php`
*   `upload/catalog/controller/account/wishlist.php`

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/sale/order.php](upload/admin/controller/sale/order.php)
- [upload/admin/controller/sale/subscription.php](upload/admin/controller/sale/subscription.php)
- [upload/admin/language/en-gb/marketplace/cron.php](upload/admin/language/en-gb/marketplace/cron.php)
- [upload/admin/language/en-gb/sale/order.php](upload/admin/language/en-gb/sale/order.php)
- [upload/admin/language/en-gb/sale/subscription.php](upload/admin/language/en-gb/sale/subscription.php)
- [upload/admin/model/sale/order.php](upload/admin/model/sale/order.php)
- [upload/admin/model/sale/returns.php](upload/admin/model/sale/returns.php)
- [upload/admin/model/sale/subscription.php](upload/admin/model/sale/subscription.php)
- [upload/admin/model/setting/cron.php](upload/admin/model/setting/cron.php)
- [upload/admin/model/setting/event.php](upload/admin/model/setting/event.php)
- [upload/admin/model/setting/module.php](upload/admin/model/setting/module.php)
- [upload/admin/model/setting/setting.php](upload/admin/model/setting/setting.php)
- [upload/admin/model/setting/startup.php](upload/admin/model/setting/startup.php)
- [upload/admin/model/tool/notification.php](upload/admin/model/tool/notification.php)
- [upload/admin/model/tool/upload.php](upload/admin/model/tool/upload.php)
- [upload/admin/model/user/api.php](upload/admin/model/user/api.php)
- [upload/admin/model/user/user_group.php](upload/admin/model/user/user_group.php)
- [upload/admin/view/template/sale/order_info.twig](upload/admin/view/template/sale/order_info.twig)
- [upload/admin/view/template/sale/order_invoice.twig](upload/admin/view/template/sale/order_invoice.twig)
- [upload/admin/view/template/sale/order_shipping.twig](upload/admin/view/template/sale/order_shipping.twig)
- [upload/admin/view/template/sale/subscription_info.twig](upload/admin/view/template/sale/subscription_info.twig)
- [upload/catalog/controller/api/cart.php](upload/catalog/controller/api/cart.php)
- [upload/catalog/controller/api/customer.php](upload/catalog/controller/api/customer.php)
- [upload/catalog/controller/api/order.php](upload/catalog/controller/api/order.php)
- [upload/catalog/controller/api/payment_address.php](upload/catalog/controller/api/payment_address.php)
- [upload/catalog/controller/api/payment_method.php](upload/catalog/controller/api/payment_method.php)
- [upload/catalog/controller/api/shipping_address.php](upload/catalog/controller/api/shipping_address.php)
- [upload/catalog/controller/api/shipping_method.php](upload/catalog/controller/api/shipping_method.php)
- [upload/catalog/controller/api/subscription.php](upload/catalog/controller/api/subscription.php)
- [upload/catalog/language/en-gb/api/payment_method.php](upload/catalog/language/en-gb/api/payment_method.php)
- [upload/catalog/language/en-gb/api/shipping_method.php](upload/catalog/language/en-gb/api/shipping_method.php)
- [upload/catalog/model/checkout/order.php](upload/catalog/model/checkout/order.php)
- [upload/catalog/model/checkout/subscription.php](upload/catalog/model/checkout/subscription.php)
- [upload/catalog/model/tool/upload.php](upload/catalog/model/tool/upload.php)
- [upload/system/helper/db_schema.php](upload/system/helper/db_schema.php)

</details>



The OpenCart REST API provides a set of endpoints on the catalog side primarily designed for headless integrations and to power the admin-side order editor. It allows external applications or the admin panel to manipulate the shopping cart, set customer details, calculate shipping/payment methods, and confirm orders by interacting with the same underlying business logic as the frontend checkout.

## API Authentication and Session Flow

The API operates within the `catalog` context. Authentication is handled via a session-based approach where an API user must first be authenticated to receive a session ID. This session ID is then passed in subsequent requests to maintain the state of the cart, customer, and addresses.

The `Opencart\System\Library\Session` class manages the lifecycle of these sessions [upload/system/library/session.php:15-116](). When an API call is made, the session stores temporary data such as `customer` [upload/catalog/controller/api/customer.php:94-102](), `shipping_address` [upload/catalog/controller/api/shipping_address.php:131-149](), and `payment_method` [upload/catalog/controller/api/payment_method.php:55-58]().

### API Execution Diagram
This diagram illustrates how the `api/order` controller acts as a facade, routing specific "calls" to internal sub-controllers to build an order state.

Title: API Request Dispatch Flow
```mermaid
graph TD
    subgraph "Request Handling"
        A["Request to api/order"] --> B["Opencart\Catalog\Controller\Api\Order::index()"]
    end

    subgraph "Dispatcher Logic"
        B --> C{get['call']?}
        C -- "customer" --> D["api/customer"]
        C -- "cart" --> E["api/cart"]
        C -- "shipping_methods" --> F["api/shipping_method::getShippingMethods"]
        C -- "confirm" --> G["api/order::confirm()"]
    end

    subgraph "State Management"
        D --> H[("Session Data")]
        E --> H
        F --> H
    end

    subgraph "Response"
        H --> I["JSON Response"]
    end
```
Sources: [upload/catalog/controller/api/order.php:16-73](), [upload/system/library/session.php:77-80]()

---

## Order Management (`api/order`)

The `Order` controller is the main entry point for constructing an order. It uses a `switch` mechanism on the `call` parameter to delegate tasks [upload/catalog/controller/api/order.php:26-69]().

### Key Dispatch Actions:
| Call | Method | Description |
| :--- | :--- | :--- |
| `customer` | `setCustomer()` | Loads `api/customer` to validate and store customer info in session [upload/catalog/controller/api/order.php:80-82](). |
| `cart` | `getCart()` | Retrieves current cart products and totals [upload/catalog/controller/api/order.php:272-276](). |
| `shipping_methods` | `getShippingMethods()` | Aggregates customer, cart, and address data to fetch available shipping rates [upload/catalog/controller/api/order.php:113-126](). |
| `confirm` | `confirm()` | Finalizes the order, creates the record in the database, and returns the order ID [upload/catalog/controller/api/order.php:60-62](). |

Sources: [upload/catalog/controller/api/order.php:10-73]()

---

## Cart Management (`api/cart`)

The `Cart` API handles product validation and manipulation. It ensures that products added via the API meet requirements like stock availability and mandatory options.

### Product Validation Logic
When products are added via `index()` or `addProduct()`, the system:
1.  **Variant Resolution**: If a product is a variant, it retrieves the master product ID [upload/catalog/controller/api/cart.php:187-189]().
2.  **Option Validation**: Checks if provided options exist for the product and if they are required [upload/catalog/controller/api/cart.php:64-99]().
3.  **Stock Check**: Validates if `config_stock_checkout` allows the purchase given the current `quantity` [upload/catalog/controller/api/cart.php:110-112]().
4.  **Subscription Check**: Ensures the `subscription_plan_id` is valid for the product [upload/catalog/controller/api/cart.php:120-124]().

Title: Cart API Internal Entity Mapping
```mermaid
graph LR
    subgraph "Controller: Opencart\Catalog\Controller\Api\Cart"
        API_ADD["addProduct()"]
        API_IDX["index()"]
    end

    subgraph "Model: Opencart\Catalog\Model\Catalog\Product"
        M_GET_P["getProduct(product_id)"]
        M_GET_O["getOptions(product_id)"]
    end

    subgraph "Library: Opencart\System\Library\Cart\Cart"
        L_ADD["add(id, qty, opt, sub)"]
    end

    API_IDX --> M_GET_P
    API_IDX --> M_GET_O
    API_IDX --> L_ADD
    API_ADD --> L_ADD
```
Sources: [upload/catalog/controller/api/cart.php:10-141](), [upload/catalog/controller/api/cart.php:150-210]()

---

## Customer and Address Endpoints

These endpoints populate the session with the necessary identity and location data required for tax and shipping calculations.

### Customer (`api/customer`)
Validates names, email, and telephone. If valid, it invokes `$this->customer->login()` with a bypass flag to initialize the customer object in the registry [upload/catalog/controller/api/customer.php:92]().
*   **Data stored**: `customer_id`, `customer_group_id`, `firstname`, `lastname`, `email`, `telephone`, `custom_field` [upload/catalog/controller/api/customer.php:94-102]().

### Payment & Shipping Address (`api/payment_address`, `api/shipping_address`)
Both controllers perform similar validations:
1.  Verify field lengths (firstname, lastname, address_1, city) [upload/catalog/controller/api/payment_address.php:36-50]().
2.  Validate `country_id` and `zone_id` against the `localisation` models [upload/catalog/controller/api/payment_address.php:53-73]().
3.  Store a formatted address array in `this->session->data['payment_address']` or `['shipping_address']` [upload/catalog/controller/api/payment_address.php:127-145]().

Sources: [upload/catalog/controller/api/customer.php:16-108](), [upload/catalog/controller/api/payment_address.php:16-151](), [upload/catalog/controller/api/shipping_address.php:16-155]()

---

## Shipping and Payment Methods

These endpoints calculate available options based on the current session state.

### Shipping Method (`api/shipping_method`)
*   **getShippingMethods**: Calls `Opencart\Catalog\Model\Checkout\ShippingMethod::getMethods` using the address stored in session [upload/catalog/controller/api/shipping_method.php:94-96]().
*   **index (Set Method)**: Validates that the selected method contains `name`, `code`, `cost`, and `tax_class_id` before saving to session [upload/catalog/controller/api/shipping_method.php:35-60]().

### Payment Method (`api/payment_method`)
*   **getPaymentMethods**: Requires a valid customer and products in the cart [upload/catalog/controller/api/payment_method.php:77-84](). It retrieves methods via the `checkout/payment_method` model [upload/catalog/controller/api/payment_method.php:110-112]().
*   **index (Set Method)**: Stores the selected `name` and `code` in `this->session->data['payment_method']` [upload/catalog/controller/api/payment_method.php:55-58]().

Sources: [upload/catalog/controller/api/shipping_method.php:16-106](), [upload/catalog/controller/api/payment_method.php:16-122]()

---

## Subscription API (`api/subscription`)

The Subscription API mirrors the Order API logic but is specialized for recurring profiles. It includes calls for `cart`, `product_add`, `shipping_methods`, and `confirm` [upload/catalog/controller/api/subscription.php:26-47]().

It enforces strict customer and address requirements by calling internal helper methods like `setCustomer()`, `setPaymentAddress()`, and `setShippingAddress()` before executing any action [upload/catalog/controller/api/subscription.php:168-178]().

Title: Subscription API Flow
```mermaid
graph TD
    A["Request to api/subscription"] --> B["Opencart\Catalog\Controller\Api\Subscription::index()"]

    subgraph "Subscription Dispatcher"
        B --> C{get['call']?}
        C -- "customer" --> D["setCustomer()"]
        C -- "cart" --> E["getCart()"]
        C -- "product_add" --> F["addProduct()"]
        C -- "payment_address" --> G["setPaymentAddress()"]
        C -- "shipping_address" --> H["setShippingAddress()"]
        C -- "shipping_method" --> I["setShippingMethod()"]
        C -- "shipping_methods" --> J["getShippingMethods()"]
        C -- "payment_method" --> K["setPaymentMethod()"]
        C -- "payment_methods" --> L["getPaymentMethods()"]
        C -- "confirm" --> M["confirm()"]
        C -- "history_add" --> N["addHistory()"]
    end

    subgraph "Internal API Calls"
        D --> API_C["api/customer"]
        E --> API_CART["api/cart"]
        F --> API_CART
        G --> API_PA["api/payment_address"]
        H --> API_SA["api/shipping_address"]
        I --> API_SM["api/shipping_method"]
        J --> API_SM
        K --> API_PM["api/payment_method"]
        L --> API_PM
    end

    subgraph "Order Confirmation"
        M --> O["Opencart\Catalog\Model\Checkout\Subscription::addSubscription()"]
        M --> P["Opencart\Catalog\Model\Checkout\Subscription::addHistory()"]
    end

    API_C --> SessionData[("Session Data")]
    API_CART --> SessionData
    API_PA --> SessionData
    API_SA --> SessionData
    API_SM --> SessionData
    API_PM --> SessionData

    O --> DB_Subscription["DB: `oc_subscription`"]
    P --> DB_Subscription_History["DB: `oc_subscription_history`"]

    N --> DB_Subscription_History

    B --> Q["JSON Response"]
```
Sources: [upload/catalog/controller/api/subscription.php:10-55](), [upload/catalog/controller/api/subscription.php:168-178](), [upload/catalog/model/checkout/subscription.php:58-84](), [upload/catalog/model/checkout/subscription.php:250-259]()

---

# Page: Reporting and Analytics Extensions

# Reporting and Analytics Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/extension/opencart/admin/controller/report/customer_activity.php](upload/extension/opencart/admin/controller/report/customer_activity.php)
- [upload/extension/opencart/admin/controller/report/customer_order.php](upload/extension/opencart/admin/controller/report/customer_order.php)
- [upload/extension/opencart/admin/controller/report/customer_search.php](upload/extension/opencart/admin/controller/report/customer_search.php)
- [upload/extension/opencart/admin/controller/report/customer_transaction.php](upload/extension/opencart/admin/controller/report/customer_transaction.php)
- [upload/extension/opencart/admin/controller/report/marketing.php](upload/extension/opencart/admin/controller/report/marketing.php)
- [upload/extension/opencart/admin/controller/report/product_purchased.php](upload/extension/opencart/admin/controller/report/product_purchased.php)
- [upload/extension/opencart/admin/controller/report/product_viewed.php](upload/extension/opencart/admin/controller/report/product_viewed.php)
- [upload/extension/opencart/admin/controller/report/sale_coupon.php](upload/extension/opencart/admin/controller/report/sale_coupon.php)
- [upload/extension/opencart/admin/controller/report/sale_order.php](upload/extension/opencart/admin/controller/report/sale_order.php)
- [upload/extension/opencart/admin/controller/report/sale_return.php](upload/extension/opencart/admin/controller/report/sale_return.php)
- [upload/extension/opencart/admin/controller/report/sale_shipping.php](upload/extension/opencart/admin/controller/report/sale_shipping.php)
- [upload/extension/opencart/admin/controller/report/sale_tax.php](upload/extension/opencart/admin/controller/report/sale_tax.php)
- [upload/extension/opencart/admin/model/dashboard/map.php](upload/extension/opencart/admin/model/dashboard/map.php)
- [upload/extension/opencart/admin/model/fraud/ip.php](upload/extension/opencart/admin/model/fraud/ip.php)
- [upload/extension/opencart/admin/model/module/bestseller.php](upload/extension/opencart/admin/model/module/bestseller.php)
- [upload/extension/opencart/admin/model/report/activity.php](upload/extension/opencart/admin/model/report/activity.php)
- [upload/extension/opencart/admin/model/report/coupon.php](upload/extension/opencart/admin/model/report/coupon.php)
- [upload/extension/opencart/admin/model/report/customer.php](upload/extension/opencart/admin/model/report/customer.php)
- [upload/extension/opencart/admin/model/report/customer_transaction.php](upload/extension/opencart/admin/model/report/customer_transaction.php)
- [upload/extension/opencart/admin/model/report/marketing.php](upload/extension/opencart/admin/model/report/marketing.php)
- [upload/extension/opencart/admin/model/report/product_purchased.php](upload/extension/opencart/admin/model/report/product_purchased.php)
- [upload/extension/opencart/admin/model/report/product_viewed.php](upload/extension/opencart/admin/model/report/product_viewed.php)
- [upload/extension/opencart/admin/model/report/returns.php](upload/extension/opencart/admin/model/report/returns.php)
- [upload/extension/opencart/admin/model/report/sale.php](upload/extension/opencart/admin/model/report/sale.php)
- [upload/extension/opencart/admin/view/template/report/customer_activity.twig](upload/extension/opencart/admin/view/template/report/customer_activity.twig)
- [upload/extension/opencart/admin/view/template/report/customer_order.twig](upload/extension/opencart/admin/view/template/report/customer_order.twig)
- [upload/extension/opencart/admin/view/template/report/customer_reward.twig](upload/extension/opencart/admin/view/template/report/customer_reward.twig)
- [upload/extension/opencart/admin/view/template/report/customer_search.twig](upload/extension/opencart/admin/view/template/report/customer_search.twig)
- [upload/extension/opencart/admin/view/template/report/customer_transaction.twig](upload/extension/opencart/admin/view/template/report/customer_transaction.twig)
- [upload/extension/opencart/admin/view/template/report/marketing.twig](upload/extension/opencart/admin/view/template/report/marketing.twig)
- [upload/extension/opencart/admin/view/template/report/product_purchased.twig](upload/extension/opencart/admin/view/template/report/product_purchased.twig)
- [upload/extension/opencart/admin/view/template/report/sale_coupon.twig](upload/extension/opencart/admin/view/template/report/sale_coupon.twig)
- [upload/extension/opencart/admin/view/template/report/sale_order.twig](upload/extension/opencart/admin/view/template/report/sale_order.twig)
- [upload/extension/opencart/admin/view/template/report/sale_return.twig](upload/extension/opencart/admin/view/template/report/sale_return.twig)
- [upload/extension/opencart/admin/view/template/report/sale_shipping.twig](upload/extension/opencart/admin/view/template/report/sale_shipping.twig)
- [upload/extension/opencart/admin/view/template/report/sale_tax.twig](upload/extension/opencart/admin/view/template/report/sale_tax.twig)

</details>



OpenCart provides a robust reporting and analytics system within the administration panel, allowing store owners to gain insights into various aspects of their business, including sales, customer behavior, product performance, and marketing effectiveness. This page details the built-in reporting extension system, covering the controllers and models responsible for generating these reports, and explains how to create custom report extensions.

## Overview of the Reporting System

The reporting system in OpenCart is designed as an extension type. This means that each report is essentially an extension that can be installed, enabled, and configured independently. This modular approach allows for flexibility and extensibility, enabling developers to add new reports without modifying core system files.

Reports are accessed via the "Reports" menu in the admin panel, which is dynamically populated based on installed and enabled report extensions [upload/admin/controller/common/column_left.php:97-102]().

### Key Components

*   **Report Controllers**: Handle the display logic, data filtering, and interaction with report models. They are located under `extension/opencart/admin/controller/report/`.
*   **Report Models**: Interact with the database to fetch and process raw data for reports. They are located under `extension/opencart/admin/model/report/`.
*   **Views**: Twig templates (`.twig` files) are used to render the report data in the admin interface.

## Built-in Report Categories and Extensions

OpenCart categorizes its reports into several areas:

*   **Sales Reports**: Focus on order-related data.
*   **Customer Reports**: Provide insights into customer activity and demographics.
*   **Product Reports**: Track product performance.
*   **Marketing Reports**: Evaluate marketing campaign effectiveness.
*   **Subscription Reports**: (If applicable) Monitor recurring payment subscriptions.

### Sales Reports

Sales reports provide detailed information about orders, returns, coupons, and shipping.

#### Sale Order Report

This report provides an overview of sales based on various criteria like date range and order status.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\SaleOrder` [upload/extension/opencart/admin/controller/report/sale_order.php:3-8]()
    *   `index()`: Displays the report configuration form [upload/extension/opencart/admin/controller/report/sale_order.php:14-47]().
    *   `save()`: Handles saving the report's configuration settings [upload/extension/opencart/admin/controller/report/sale_order.php:54-74]().
    *   `report()`: Renders the report interface, including filters and the list of orders [upload/extension/opencart/admin/controller/report/sale_order.php:81-116]().
    *   `list()`: Fetches and displays the paginated list of sales orders [upload/extension/opencart/admin/controller/report/sale_order.php:123-127]().
    *   `getReport()`: Retrieves the filtered sales order data from the model and prepares it for display [upload/extension/opencart/admin/controller/report/sale_order.php:134-219]().
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\Sale` [upload/extension/opencart/admin/model/report/sale.php:3-8]()
    *   `getTotalSales()`: Calculates the total sales amount based on filters [upload/extension/opencart/admin/model/report/sale.php:11-32]().
    *   `getOrders()`: Retrieves a list of orders based on date range, group (day, week, month, year), and order status [upload/extension/opencart/admin/model/report/sale.php:203-214]().
    *   `getTotalOrders()`: Counts the total number of orders matching the filters [upload/extension/opencart/admin/model/report/sale.php:260-271]().

#### Sale Return Report

This report tracks product returns over time.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\SaleReturn` [upload/extension/opencart/admin/controller/report/sale_return.php:3-8]()
    *   `index()`: Displays the report configuration form [upload/extension/opencart/admin/controller/report/sale_return.php:14-47]().
    *   `save()`: Handles saving the report's configuration settings [upload/extension/opencart/admin/controller/report/sale_return.php:54-74]().
    *   `report()`: Renders the report interface, including filters and the list of returns [upload/extension/opencart/admin/controller/report/sale_return.php:81-117]().
    *   `list()`: Fetches and displays the paginated list of returns [upload/extension/opencart/admin/controller/report/sale_return.php:124-128]().
    *   `getReport()`: Retrieves the filtered return data from the model and prepares it for display [upload/extension/opencart/admin/controller/report/sale_return.php:135-219]().
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\Returns` [upload/extension/opencart/admin/model/report/returns.php:3-8]()
    *   `getReturns()`: Retrieves a list of returns based on date range, group, and return status [upload/extension/opencart/admin/model/report/returns.php:11-76]().
    *   `getTotalReturns()`: Counts the total number of returns matching the filters [upload/extension/opencart/admin/model/report/returns.php:81-129]().

#### Sale Coupon Report

This report shows the usage and value generated by coupons.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\SaleCoupon` [upload/extension/opencart/admin/controller/report/sale_coupon.php:3-8]()
    *   `index()`: Displays the report configuration form [upload/extension/opencart/admin/controller/report/sale_coupon.php:14-47]().
    *   `save()`: Handles saving the report's configuration settings [upload/extension/opencart/admin/controller/report/sale_coupon.php:54-74]().
    *   `report()`: Renders the report interface, including filters and the list of coupons [upload/extension/opencart/admin/controller/report/sale_coupon.php:81-89]().
    *   `list()`: Fetches and displays the paginated list of coupon usage [upload/extension/opencart/admin/controller/report/sale_coupon.php:96-100]().
    *   `getReport()`: Retrieves the filtered coupon data from the model and prepares it for display [upload/extension/opencart/admin/controller/report/sale_coupon.php:107-179]().
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\Coupon`
    *   `getCoupons()`: Retrieves a list of coupons with their usage statistics.
    *   `getTotalCoupons()`: Counts the total number of coupons matching the filters.

#### Sale Shipping Report

This report details shipping costs and methods used.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\SaleShipping` [upload/extension/opencart/admin/controller/report/sale_shipping.php:3-8]()
    *   Similar structure to other sale reports, providing `index()`, `save()`, `report()`, `list()`, and `getReport()` methods.
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\Sale` [upload/extension/opencart/admin/model/report/sale.php:3-8]()
    *   `getShipping()`: Retrieves shipping data [upload/extension/opencart/admin/model/report/sale.php:317-373]().
    *   `getTotalShipping()`: Counts total shipping records [upload/extension/opencart/admin/model/report/sale.php:378-426]().

#### Sale Tax Report

This report provides an overview of collected taxes.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\SaleTax` [upload/extension/opencart/admin/controller/report/sale_tax.php]()
    *   Similar structure to other sale reports, providing `index()`, `save()`, `report()`, `list()`, and `getReport()` methods.
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\Sale` [upload/extension/opencart/admin/model/report/sale.php:3-8]()
    *   `getTaxes()`: Retrieves tax data [upload/extension/opencart/admin/model/report/sale.php:431-487]().
    *   `getTotalTaxes()`: Counts total tax records [upload/extension/opencart/admin/model/report/sale.php:492-540]().

Sources:
- [upload/extension/opencart/admin/controller/report/sale_order.php:3-8]()
- [upload/extension/opencart/admin/controller/report/sale_order.php:14-47]()
- [upload/extension/opencart/admin/controller/report/sale_order.php:54-74]()
- [upload/extension/opencart/admin/controller/report/sale_order.php:81-116]()
- [upload/extension/opencart/admin/controller/report/sale_order.php:123-127]()
- [upload/extension/opencart/admin/controller/report/sale_order.php:134-219]()
- [upload/extension/opencart/admin/model/report/sale.php:3-8]()
- [upload/extension/opencart/admin/model/report/sale.php:11-32]()
- [upload/extension/opencart/admin/model/report/sale.php:203-214]()
- [upload/extension/opencart/admin/model/report/sale.php:260-271]()
- [upload/extension/opencart/admin/controller/report/sale_return.php:3-8]()
- [upload/extension/opencart/admin/controller/report/sale_return.php:14-47]()
- [upload/extension/opencart/admin/controller/report/sale_return.php:54-74]()
- [upload/extension/opencart/admin/controller/report/sale_return.php:81-117]()
- [upload/extension/opencart/admin/controller/report/sale_return.php:124-128]()
- [upload/extension/opencart/admin/controller/report/sale_return.php:135-219]()
- [upload/extension/opencart/admin/model/report/returns.php:3-8]()
- [upload/extension/opencart/admin/model/report/returns.php:11-76]()
- [upload/extension/opencart/admin/model/report/returns.php:81-129]()
- [upload/extension/opencart/admin/controller/report/sale_coupon.php:3-8]()
- [upload/extension/opencart/admin/controller/report/sale_coupon.php:14-47]()
- [upload/extension/opencart/admin/controller/report/sale_coupon.php:54-74]()
- [upload/extension/opencart/admin/controller/report/sale_coupon.php:81-89]()
- [upload/extension/opencart/admin/controller/report/sale_coupon.php:96-100]()
- [upload/extension/opencart/admin/controller/report/sale_coupon.php:107-179]()
- [upload/extension/opencart/admin/controller/report/sale_shipping.php:3-8]()
- [upload/extension/opencart/admin/model/report/sale.php:317-373]()
- [upload/extension/opencart/admin/model/report/sale.php:378-426]()
- [upload/extension/opencart/admin/controller/report/sale_tax.php]()
- [upload/extension/opencart/admin/model/report/sale.php:431-487]()
- [upload/extension/opencart/admin/model/report/sale.php:492-540]()
- [upload/admin/controller/common/column_left.php:97-102]()

### Customer Reports

Customer reports help understand customer demographics and activity.

#### Customer Order Report

This report shows customer orders.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\CustomerOrder` [upload/extension/opencart/admin/controller/report/customer_order.php:3-8]()
    *   Similar structure to sale reports, with `index()`, `save()`, `report()`, `list()`, and `getReport()` methods.
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\Customer` [upload/extension/opencart/admin/model/report/customer.php:3-8]()
    *   `getCustomers()`: Retrieves customer data, including order totals, based on filters [upload/extension/opencart/admin/model/report/customer.php:142-206]().
    *   `getTotalCustomers()`: Counts total customers matching filters [upload/extension/opencart/admin/model/report/customer.php:217-240]().

#### Customer Activity Report

This report logs various customer actions, such as registration, login, password changes, and transactions. This data is often captured via the event system.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\CustomerActivity` [upload/extension/opencart/admin/controller/report/customer_activity.php]()
    *   Similar structure to other reports.
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\Activity` [upload/extension/opencart/admin/model/report/activity.php]()
    *   `getActivities()`: Retrieves customer activity logs.
    *   `getTotalActivities()`: Counts total activity records.
*   **Event Listener**: `Opencart\Catalog\Controller\Event\Activity` [upload/catalog/controller/event/activity.php:8-10]()
    *   This event controller listens for various customer-related events (e.g., `catalog/model/account/customer/addCustomer/after` [upload/catalog/controller/event/activity.php:12-20](), `catalog/model/account/customer/editCustomer/after` [upload/catalog/controller/event/activity.php:36-44](), `catalog/model/account/customer/deleteLoginAttempts/after` [upload/catalog/controller/event/activity.php:99-108]()) and records them using `model_account_activity->addActivity()`.

#### Customer Search Report

This report tracks customer search terms.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\CustomerSearch` [upload/extension/opencart/admin/controller/report/customer_search.php]()
    *   Similar structure to other reports.
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\Customer` [upload/extension/opencart/admin/model/report/customer.php:3-8]()
    *   `getSearches()`: Retrieves customer search terms [upload/extension/opencart/admin/model/report/customer.php:245-299]().
    *   `getTotalSearches()`: Counts total search records [upload/extension/opencart/admin/model/report/customer.php:304-329]().

#### Customer Transaction Report

This report details customer transactions (e.g., store credit).

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\CustomerTransaction` [upload/extension/opencart/admin/controller/report/customer_transaction.php]()
    *   Similar structure to other reports.
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\CustomerTransaction` [upload/extension/opencart/admin/model/report/customer_transaction.php]()
    *   `getTransactions()`: Retrieves customer transaction data.
    *   `getTotalTransactions()`: Counts total transaction records.

Sources:
- [upload/extension/opencart/admin/controller/report/customer_order.php:3-8]()
- [upload/extension/opencart/admin/model/report/customer.php:3-8]()
- [upload/extension/opencart/admin/model/report/customer.php:142-206]()
- [upload/extension/opencart/admin/model/report/customer.php:217-240]()
- [upload/extension/opencart/admin/controller/report/customer_activity.php]()
- [upload/extension/opencart/admin/model/report/activity.php]()
- [upload/catalog/controller/event/activity.php:8-10]()
- [upload/catalog/controller/event/activity.php:12-20]()
- [upload/catalog/controller/event/activity.php:36-44]()
- [upload/catalog/controller/event/activity.php:99-108]()
- [upload/extension/opencart/admin/controller/report/customer_search.php]()
- [upload/extension/opencart/admin/model/report/customer.php:245-299]()
- [upload/extension/opencart/admin/model/report/customer.php:304-329]()
- [upload/extension/opencart/admin/controller/report/customer_transaction.php]()
- [upload/extension/opencart/admin/model/report/customer_transaction.php]()

### Product Reports

Product reports help analyze product popularity and sales.

#### Product Viewed Report

This report lists products by the number of times they have been viewed.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\ProductViewed` [upload/extension/opencart/admin/controller/report/product_viewed.php:3-8]()
    *   `index()`: Displays the report configuration form [upload/extension/opencart/admin/controller/report/product_viewed.php:14-47]().
    *   `save()`: Handles saving the report's configuration settings [upload/extension/opencart/admin/controller/report/product_viewed.php:54-74]().
    *   `install()`: Installs the report, potentially setting up database tables or initial configuration [upload/extension/opencart/admin/controller/report/product_viewed.php:78-87]().
    *   `uninstall()`: Uninstalls the report [upload/extension/opencart/admin/controller/report/product_viewed.php:91-102]().
    *   `report()`: Renders the report interface [upload/extension/opencart/admin/controller/report/product_viewed.php:109-117]().
    *   `list()`: Fetches and displays the paginated list of viewed products [upload/extension/opencart/admin/controller/report/product_viewed.php:124-128]().
    *   `getReport()`: Retrieves the filtered product viewed data from the model and prepares it for display [upload/extension/opencart/admin/controller/report/product_viewed.php:135-194]().
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\ProductViewed` [upload/extension/opencart/admin/model/report/product_viewed.php:3-8]()
    *   `install()`: Creates the `product_viewed` database table [upload/extension/opencart/admin/model/report/product_viewed.php:12-26]().
    *   `uninstall()`: Drops the `product_viewed` database table [upload/extension/opencart/admin/model/report/product_viewed.php:29-39]().
    *   `getViewed()`: Retrieves a list of products and their view counts [upload/extension/opencart/admin/model/report/product_viewed.php:59-81]().
    *   `getTotalViewed()`: Counts the total number of product views [upload/extension/opencart/admin/model/report/product_viewed.php:86-96]().
    *   `getTotal()`: Gets the total number of unique products viewed [upload/extension/opencart/admin/model/report/product_viewed.php:101-111]().

#### Product Purchased Report

This report lists products by the number of times they have been purchased.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\ProductPurchased` [upload/extension/opencart/admin/controller/report/product_purchased.php:3-8]()
    *   Similar structure to other reports.
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\ProductPurchased` [upload/extension/opencart/admin/model/report/product_purchased.php]()
    *   `getPurchased()`: Retrieves a list of products and their purchase counts.
    *   `getTotalPurchased()`: Counts the total number of product purchases.

Sources:
- [upload/extension/opencart/admin/controller/report/product_viewed.php:3-8]()
- [upload/extension/opencart/admin/controller/report/product_viewed.php:14-47]()
- [upload/extension/opencart/admin/controller/report/product_viewed.php:54-74]()
- [upload/extension/opencart/admin/controller/report/product_viewed.php:78-87]()
- [upload/extension/opencart/admin/controller/report/product_viewed.php:91-102]()
- [upload/extension/opencart/admin/controller/report/product_viewed.php:109-117]()
- [upload/extension/opencart/admin/controller/report/product_viewed.php:124-128]()
- [upload/extension/opencart/admin/controller/report/product_viewed.php:135-194]()
- [upload/extension/opencart/admin/model/report/product_viewed.php:3-8]()
- [upload/extension/opencart/admin/model/report/product_viewed.php:12-26]()
- [upload/extension/opencart/admin/model/report/product_viewed.php:29-39]()
- [upload/extension/opencart/admin/model/report/product_viewed.php:59-81]()
- [upload/extension/opencart/admin/model/report/product_viewed.php:86-96]()
- [upload/extension/opencart/admin/model/report/product_viewed.php:101-111]()
- [upload/extension/opencart/admin/controller/report/product_purchased.php:3-8]()
- [upload/extension/opencart/admin/model/report/product_purchased.php]()

### Marketing Reports

Marketing reports help track marketing campaign performance.

#### Marketing Report

This report provides data on marketing campaigns and their effectiveness.

*   **Controller**: `Opencart\Admin\Controller\Extension\Opencart\Report\Marketing` [upload/extension/opencart/admin/controller/report/marketing.php]()
    *   Similar structure to other reports.
*   **Model**: `Opencart\Admin\Model\Extension\Opencart\Report\Marketing` [upload/extension/opencart/admin/model/report/marketing.php]()
    *   `getMarketing()`: Retrieves marketing campaign data.
    *   `getTotalMarketing()`: Counts total marketing records.

Sources:
- [upload/extension/opencart/admin/controller/report/marketing.php]()
- [upload/extension/opencart/admin/model/report/marketing.php]()

### Subscription Reports

(Not explicitly detailed in provided files, but implied by the extension system)
If a subscription system is enabled, there would typically be reports to track recurring payments, active subscriptions, and churn rates. These would follow the same extension pattern.

### Statistics Model

The `Opencart\Admin\Model\Report\Statistics` model [upload/admin/model/report/statistics.php]() and `Opencart\Catalog\Controller\Event\Statistics` event controller [upload/catalog/controller/event/statistics.php:3-8]() are crucial for collecting real-time statistics.

*   The `Statistics` event controller in the catalog listens to various events (e.g., `catalog/model/catalog/review.addReview/after` [upload/catalog/controller/event/statistics.php:11-27](), `catalog/model/account/returns.addReturn/after` [upload/catalog/controller/event/statistics.php:30-46](), `catalog/model/checkout/order.addHistory/before` [upload/catalog/controller/event/statistics.php:54-60]()) and updates statistical counters in the database.
*   For example, when an order status changes, `addHistory()` [upload/catalog/controller/event/statistics.php:61-108]() updates `order_sale`, `order_processing`, and `order_complete` statistics using `model_report_statistics->addValue()` or `removeValue()`.
*   These statistics are then used in the admin dashboard's "Stats" section [upload/admin/controller/common/column_left.php:173-201]() to display progress bars for order statuses [upload/admin/view/template/common/column_left.twig:53-76]().

Sources:
- [upload/admin/model/report/statistics.php]()
- [upload/catalog/controller/event/statistics.php:3-8]()
- [upload/catalog/controller/event/statistics.php:11-27]()
- [upload/catalog/controller/event/statistics.php:30-46]()
- [upload/catalog/controller/event/statistics.php:54-60]()
- [upload/catalog/controller/event/statistics.php:61-108]()
- [upload/admin/controller/common/column_left.php:173-201]()
- [upload/admin/view/template/common/column_left.twig:53-76]()

## Implementation Details

### Admin Panel Integration

Reports are listed under the "Reports" menu in the admin panel. The `Opencart\Admin\Controller\Common\ColumnLeft` controller [upload/admin/controller/common/column_left.php:10-15]() is responsible for building this menu. It dynamically fetches installed reports and creates menu items for them [upload/admin/controller/common/column_left.php:97-102]().

The main report page is handled by `Opencart\Admin\Controller\Report\Report` [upload/admin/controller/report/report.php:3-8](). This controller loads the available reports and displays a dropdown for selecting them [upload/admin/view/template/report/report.twig:23-26](). When a report is selected, an AJAX request is made to load the specific report's content into the `#report` div [upload/admin/view/template/report/report.twig:38-44]().

### Data Flow for a Report

The typical data flow for a report in the admin panel is as follows:

1.  **User navigates to Reports**: The `common/column_left` controller generates the left menu, including the "Reports" section.
2.  **Report Selection**: The user selects a specific report (e.g., "Sales Order Report") from the dropdown on the main report page (`admin/controller/report/report`).
3.  **AJAX Request**: A JavaScript event triggers an AJAX request to the `report()` or `list()` method of the selected report's controller (e.g., `extension/opencart/report/sale_order.report` or `extension/opencart/report/sale_order.list`) [upload/admin/view/template/report/report.twig:38-44]().
4.  **Controller Processing**:
    *   The report controller loads its language file and sets the document title.
    *   It retrieves any filter parameters from the request (e.g., `filter_date_start`, `filter_group`, `page`).
    *   It loads the corresponding report model (e.g., `model_extension_opencart_report_sale`).
    *   It calls methods on the model to fetch the report data (e.g., `getOrders()`, `getTotalOrders()`).
    *   It processes the raw data, formats it, and prepares it for the view. This often includes pagination logic.
    *   It loads the appropriate Twig template (e.g., `extension/opencart/report/sale_order_list`) and passes the prepared data to it.
5.  **View Rendering**: The Twig template renders the report data in an HTML table or chart.
6.  **Response**: The rendered HTML is returned as the AJAX response and injected into the `#report` div on the main report page.

### Diagram: Report Generation Flow

```mermaid
graph TD
    A[Admin User] --> B{Select Report from Menu};
    B --> C[common/column_left.php];
    C --> D[admin/view/template/common/column_left.twig];
    D --> E[admin/controller/report/report.php];
    E --> F[admin/view/template/report/report.twig];
    F -- AJAX Request --> G[Report Controller (e.g., extension/opencart/report/sale_order.php)];
    G -- load->language() --> H[Report Language File];
    G -- load->model() --> I[Report Model (e.g., extension/opencart/report/sale.php)];
    I -- SQL Query --> J[OpenCart Database];
    J -- Query Results --> I;
    I -- Processed Data --> G;
    G -- load->view() --> K[Report View (e.g., extension/opencart/report/sale_order_list.twig)];
    K -- Rendered HTML --> F;
    F -- Display Report --> A;
```

Sources:
- [upload/admin/controller/common/column_left.php:10-15]()
- [upload/admin/controller/common/column_left.php:97-102]()
- [upload/admin/controller/report/report.php:3-8]()
- [upload/admin/view/template/report/report.twig:23-26]()
- [upload/admin/view/template/report/report.twig:38-44]()

### Diagram: Core Report Model Interactions

```mermaid
classDiagram
    direction LR

    class "Opencart\System\Engine\Model" as Model {
        +DB $db
        +Config $config
        +Loader $load
    }

    class "Opencart\Admin\Model\Extension\Opencart\Report\Sale" as SaleReportModel {
        +getTotalSales(data): float
        +getTotalOrdersByCountry(): array
        +getTotalOrdersByDay(): array
        +getTotalOrdersByWeek(): array
        +getTotalOrdersByMonth(): array
        +getTotalOrdersByYear(): array
        +getOrders(data): array
        +getTotalOrders(data): int
        +getShipping(data): array
        +getTotalShipping(data): int
        +getTaxes(data): array
        +getTotalTaxes(data): int
    }

    class "Opencart\Admin\Model\Extension\Opencart\Report\Customer" as CustomerReportModel {
        +getTotalCustomersByDay(): array
        +getTotalCustomersByWeek(): array
        +getTotalCustomersByMonth(): array
        +getTotalCustomersByYear(): array
        +getCustomers(data): array
        +getTotalCustomers(data): int
        +getSearches(data): array
        +getTotalSearches(data): int
    }

    class "Opencart\Admin\Model\Extension\Opencart\Report\ProductViewed" as ProductViewedReportModel {
        +getViewed(start, limit): array
        +getTotalViewed(): int
        +getTotal(): int
        +install(): void
        +uninstall(): void
    }

    class "Opencart\Admin\Model\Extension\Opencart\Report\Returns" as ReturnsReportModel {
        +getReturns(data): array
        +getTotalReturns(data): int
    }

    class "Opencart\Admin\Model\Extension\Opencart\Report\Coupon" as CouponReportModel {
        +getCoupons(data): array
        +getTotalCoupons(data): int
    }

    class "Opencart\Admin\Model\Extension\Opencart\Report\Marketing" as MarketingReportModel {
        +getMarketing(data): array
        +getTotalMarketing(data): int
    }

    class "Opencart\Admin\Model\Extension\Opencart\Report\ProductPurchased" as ProductPurchasedReportModel {
        +getPurchased(data): array
        +getTotalPurchased(data): int
    }

    class "Opencart\Admin\Model\Report\Statistics" as StatisticsModel {
        +addValue(key, value): void
        +removeValue(key, value): void
        +getValue(key): float
    }

    Model <|-- SaleReportModel
    Model <|-- CustomerReportModel
    Model <|-- ProductViewedReportModel
    Model <|-- ReturnsReportModel
    Model <|-- CouponReportModel
    Model <|-- MarketingReportModel
    Model <|-- ProductPurchasedReportModel
    Model <|-- StatisticsModel

    SaleReportModel ..> "DB_PREFIX . order" : Queries
    SaleReportModel ..> "DB_PREFIX . order_product" : Queries
    SaleReportModel ..> "DB_PREFIX . order_total" : Queries
    SaleReportModel ..> "DB_PREFIX . country" : Queries

    CustomerReportModel ..> "DB_PREFIX . customer" : Queries
    CustomerReportModel ..> "DB_PREFIX . customer_search" : Queries

    ProductViewedReportModel ..> "DB_PREFIX . product_viewed" : Queries/Updates
    ProductViewedReportModel ..> "DB_PREFIX . product" : Queries
    ProductViewedReportModel ..> "DB_PREFIX . product_description" : Queries

    ReturnsReportModel ..> "DB_PREFIX . return" : Queries

    CouponReportModel ..> "DB_PREFIX . coupon_history" : Queries
    CouponReportModel ..> "DB_PREFIX . coupon" : Queries

    MarketingReportModel ..> "DB_PREFIX . marketing" : Queries
    MarketingReportModel ..> "DB_PREFIX . order" : Queries

    ProductPurchasedReportModel ..> "DB_PREFIX . order_product" : Queries
    ProductPurchasedReportModel ..> "DB_PREFIX . order" : Queries

    StatisticsModel ..> "DB_PREFIX . statistics" : Updates/Queries
```

Sources:
- [upload/extension/opencart/admin/model/report/sale.php]()
- [upload/extension/opencart/admin/model/report/customer.php]()
- [upload/extension/opencart/admin/model/report/product_viewed.php]()
- [upload/extension/opencart/admin/model/report/returns.php]()
- [upload/extension/opencart/admin/model/report/coupon.php]()
- [upload/extension/opencart/admin/model/report/marketing.php]()
- [upload/extension/opencart/admin/model/report/product_purchased.php]()
- [upload/admin/model/report/statistics.php]()

## Creating Custom Report Extensions

To create a custom report extension, you generally need to follow these steps:

1.  **Create Controller**:
    *   Create a new PHP file for your report controller in `extension/<your_extension_code>/admin/controller/report/your_report_name.php`.
    *   Extend `\Opencart\System\Engine\Controller`.
    *   Implement `index()`, `save()`, `report()`, `list()`, and `getReport()` methods similar to existing reports.
    *   The `index()` method will display the configuration form for your report.
    *   The `report()` method will render the main report view, including any filters.
    *   The `list()` method will be called via AJAX to fetch and display the paginated report data.
    *   The `getReport()` method will contain the core logic for fetching and processing data.

2.  **Create Model**:
    *   Create a new PHP file for your report model in `extension/<your_extension_code>/admin/model/report/your_report_name.php`.
    *   Extend `\Opencart\System\Engine\Model`.
    *   Implement methods to query the database and retrieve the necessary data for your report. These methods should accept filter parameters and pagination limits.

3.  **Create Views**:
    *   Create Twig files for your report's configuration form (e.g., `extension/<your_extension_code>/admin/view/template/report/your_report_name_form.twig`) and the report data list (e.g., `extension/<your_extension_code>/admin/view/template/report/your_report_name_list.twig`).
    *   The `_form.twig` will be rendered by the `index()` method.
    *   The `_list.twig` will be rendered by the `getReport()` method and injected into the main report page.

4.  **Create Language Files**:
    *   Create language files for your report in `extension/<your_extension_code>/admin/language/en-gb/report/your_report_name.php`.

5.  **Installation and Uninstallation Methods**:
    *   In your report controller, implement `install()` and `uninstall()` methods. These methods are called when the extension is installed or uninstalled from the Extensions marketplace.
    *   The `install()` method can be used to create any necessary database tables or set default configuration values.
    *   The `uninstall()` method should clean up any resources created by the report.

6.  **Register as an Extension**:
    *   Ensure your extension is properly registered in the OpenCart system so it appears in the Extensions list and the Reports menu. This typically involves an `install.json` file for the extension installer.

### Example: Custom Product Sales Report

Let's imagine creating a custom report to show product sales by category.

**1. Controller: `extension/myextension/admin/controller/report/product_category_sales.php`**

```php
<?php
namespace Opencart\Admin\Controller\Extension\Myextension\Report;

class ProductCategorySales extends \Opencart\System\Engine\Controller {
    public function index(): void {
        $this->load->language('extension/myextension/report/product_category_sales');
        $this->document->setTitle($this->language->get('heading_title'));

        $data['breadcrumbs'] = [];
        $data['breadcrumbs'][] = [
            'text' => $this->language->get('text_home'),
            'href' => $this->url->link('common/dashboard', 'user_token=' . $this->session->data['user_token'])
        ];
        $data['breadcrumbs'][] = [
            'text' => $this->language->get('text_extension'),
            'href' => $this->url->link('marketplace/extension', 'user_token=' . $this->session->data['user_token'] . '&type=report')
        ];
        $data['breadcrumbs'][] = [
            'text' => $this->language->get('heading_title'),
            'href' => $this->url->link('extension/myextension/report/product_category_sales', 'user_token=' . $this->session->data['user_token'])
        ];

        $data['save'] = $this->url->link('extension/myextension/report/product_category_sales.save', 'user_token=' . $this->session->data['user_token']);
        $data['back'] = $this->url->link('marketplace/extension', 'user_token=' . $this->session->data['user_token'] . '&type=report');

        $data['report_product_category_sales_status'] = $this->config->get('report_product_category_sales_status');
        $data['report_product_category_sales_sort_order'] = $this->config->get('report_product_category_sales_sort_order');

        $data['header'] = $this->load->controller('common/header');
        $data['column_left'] = $this->load->controller('common/column_left');
        $data['footer'] = $this->load->controller('common/footer');

        $this->response->setOutput($this->load->view('extension/myextension/report/product_category_sales_form', $data));
    }

    public function save(): void {
        $this->load->language('extension/myextension/report/product_category_sales');
        $json = [];

        if (!$this->user->hasPermission('modify', 'extension/myextension/report/product_category_sales')) {
            $json['error'] = $this->language->get('error_permission');
        }

        if (!$json) {
            $this->load->model('setting/setting');
            $this->model_setting_setting->editSetting('report_product_category_sales', $this->request->post);
            $json['success'] = $this->language->get('text_success');
        }

        $this->response->addHeader('Content-Type: application/json');
        $this->response->setOutput(json_encode($json));
    }

    public function report(): void {
        $this->load->language('extension/myextension/report/product_category_sales');
        $data['list'] = $this->getReport();
        $data['user_token'] = $this->session->data['user_token'];
        $this->response->setOutput($this->load->view('extension/myextension/report/product_category_sales', $data));
    }

    public function list(): void {
        $this->load->language('extension/myextension/report/product_category_sales');
        $this->response->setOutput($this->getReport());
    }

    public function getReport(): string {
        if (isset($this->request->get['filter_date_start'])) {
            $filter_date_start = $this->request->get['filter_date_start'];
        } else {
            $filter_date_start = '';
        }

        if (isset($this->request->get['filter_date_end'])) {
            $filter_date_end = '';
        } else {
            $filter_date_end = '';
        }

        if (isset($this->request->get['page'])) {
            $page = (int)$this->request->get['page'];
        } else {
            $page = 1;
        }

        $data['categories'] = [];

        $filter_data = [
            'filter_date_start' => $filter_date_start,
            'filter_date_end'   => $filter_date_end,
            'start'             => ($page - 1) * $this->config->get('config_pagination'),
            'limit'             => $this->config->get('config_pagination')
        ];

        $this->load->model('extension/myextension/report/product_category_sales');

        $category_total = $this->model_extension_myextension_report_product_category_sales->getTotalCategorySales($filter_data);
        $results = $this->model_extension_myextension_report_product_category_sales->getCategorySales($filter_data);

        foreach ($results as $result) {
            $data['categories'][] = [
                'name'  => $result['name'],
                'total' => $this->currency->format($result['total'], $this->config->get('config_currency'))
            ];
        }

        $remove = [
            'route',
            'user_token',
            'code',
            'page'
        ];

        $url = http_build_query(array_diff_key($this->request->get, array_flip($remove)));

        $data['total'] = $category_total;
        $data['page'] = $page;
        $data['limit'] = $this->config->get('config_pagination_admin');
        $data['pagination'] = $this->url->link('extension/myextension/report/product_category_sales.list', 'user_token=' . $this->session->data['user_token'] . '&code=product_category_sales' . $url . '&page={page}');

        $data['results'] = sprintf($this->language->get('text_pagination'), ($category_total) ? (($page - 1) * $this->config->get('config_pagination')) + 1 : 0, ((($page - 1) * $this->config->get('config_pagination')) > ($category_total - $this->config->get('config_pagination'))) ? $category_total : ((($page - 1) * $this->config->get('config_pagination')) + $this->config->get('config_pagination')), $category_total, ceil($category_total / $this->config->get('config_pagination')));

        $data['filter_date_start'] = $filter_date_start;
        $data['filter_date_end'] = $filter_date_end;

        $data['user_token'] = $this->session->data['user_token'];

        return $this->load->view('extension/myextension/report/product_category_sales_list', $data);
    }

    public function install(): void {
        $this->db->query("CREATE TABLE IF NOT EXISTS `" . DB_PREFIX . "product_category_sales_report` (`report_id` INT(11) NOT NULL AUTO_INCREMENT, `category_id` INT(11) NOT NULL, `total_sales` DECIMAL(15,4) NOT NULL, `date_added` DATETIME NOT NULL, PRIMARY KEY (`report_id`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;");
    }

    public function uninstall(): void {
        $this->db->query("DROP TABLE IF EXISTS `" . DB_PREFIX . "product_category_sales_report`;");
    }
}
```

**2. Model: `extension/myextension/admin/model/report/product_category_sales.php`**

```php
<?php
namespace Opencart\Admin\Model\Extension\Myextension\Report;

class ProductCategorySales extends \Opencart\System\Engine\Model {
    public function getCategorySales(array $data = []): array {
        $sql = "SELECT cd.name, SUM(op.total) AS total FROM `" . DB_PREFIX . "order_product` op LEFT JOIN `" . DB_PREFIX . "order` o ON (op.order_id = o.order_id) LEFT JOIN `" . DB_PREFIX . "product_to_category` p2c ON (op.product_id = p2c.product_id) LEFT JOIN `" . DB_PREFIX . "category_description` cd ON (p2c.category_id = cd.category_id) WHERE o.order_status_id > '0' AND cd.language_id = '" . (int)$this->config->get('config_language_id') . "'";

        if (!empty($data['filter_date_start'])) {
            $sql .= " AND DATE(o.date_added) >= DATE('" . $this->db->escape((string)$data['filter_date_start']) . "')";
        }

        if (!empty($data['filter_date_end'])) {
            $sql .= " AND DATE(o.date_added) <= DATE('" . $this->db->escape((string)$data['filter_date_end']) . "')";
        }

        $sql .= " GROUP BY cd.name ORDER BY total DESC";

        if (isset($data['start']) || isset($data['limit'])) {
            if ($data['start'] < 0) {
                $data['start'] = 0;
            }

            if ($data['limit'] < 1) {
                $data['limit'] = 20;
            }

            $sql .= " LIMIT " . (int)$data['start'] . "," . (int)$data['limit'];
        }

        $query = $this->db->query($sql);

        return $query->rows;
    }

    public function getTotalCategorySales(array $data = []): int {
        $sql = "SELECT COUNT(DISTINCT cd.name) AS total FROM `" . DB_PREFIX . "order_product` op LEFT JOIN `" . DB_PREFIX . "order` o ON (op.order_id = o.order_id) LEFT JOIN `" . DB_PREFIX . "product_to_category` p2c ON (op.product_id = p2c.product_id) LEFT JOIN `" . DB_PREFIX . "category_description` cd ON (p2c.category_id = cd.category_id) WHERE o.order_status_id > '0' AND cd.language_id = '" . (int)$this->config->get('config_language_id') . "'";

        if (!empty($data['filter_date_start'])) {
            $sql .= " AND DATE(o.date_added) >= DATE('" . $this->db->escape((string)$data['filter_date_start']) . "')";
        }

        if (!empty($data['filter_date_end'])) {
            $sql .= " AND DATE(o.date_added) <= DATE('" . $this->db->escape((string)$data['filter_date_end']) . "')";
        }

        $query = $this->db->query($sql);

        return (int)$query->row['total'];
    }
}
```

**3. View: `extension/myextension/admin/view/template/report/product_category_sales_list.twig`**

```twig
<div class="table-responsive">
  <table class="table table-bordered">
    <thead>
      <tr>
        <td class="text-start">{{ column_category }}</td>
        <td class="text-end">{{ column_total }}</td>
      </tr>
    </thead>
    <tbody>
      {% if categories %}
        {% for category in categories %}
          <tr>
            <td class="text-start">{{ category.name }}</td>
            <td class="text-end">{{ category.total }}</td>
          </tr>
        {% endfor %}
      {% else %}
        <tr>
          <td class="text-center" colspan="2">{{ text_no_results }}</td>
        </tr>
      {% endif %}
    </tbody>
  </table>
</div>
<div class="row">
  <div class="col-sm-6 text-start">{{ pagination }}</div>
  <div class="col-sm-6 text-end">{{ results }}</div>
</div>
```

**4. Language File: `extension/myextension/admin/language/en-gb/report/product_category_sales.php`**

```php
<?php
$_['heading_title'] = 'Product Category Sales Report';

// Text
$_['text_extension'] = 'Extensions';
$_['text_success'] = 'Success: You have modified product category sales report!';
$_['text_filter'] = 'Filter';
$_['text_no_results'] = 'No results!';
$_['text_pagination'] = 'Showing %d to %d of %d (%d Pages)';

// Column
$_['column_category'] = 'Category Name';
$_['column_total'] = 'Total Sales';

// Entry
$_['entry_date_start'] = 'Date Start';
$_['entry_date_end'] = 'Date End';
$_['entry_status'] = 'Status';
$_['entry_sort_order'] = 'Sort Order';

// Error
$_['error_permission'] = 'Warning: You do not have permission to modify product category sales report!';
```

This example demonstrates the basic structure and interaction between the controller, model, and view for a custom report. The `install()` and `uninstall()` methods in the controller are crucial for managing any database schema changes required by the report.

---

# Page: Docker and Development Environment

# Docker and Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.editorconfig](.editorconfig)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/Lint.yml](.github/workflows/Lint.yml)
- [.gitignore](.gitignore)
- [.php-cs-fixer.php](.php-cs-fixer.php)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [composer.json](composer.json)
- [docker-compose.yml](docker-compose.yml)
- [docker/.env.docker.example](docker/.env.docker.example)
- [docker/apache/Dockerfile](docker/apache/Dockerfile)
- [docker/apache/conf/httpd.conf](docker/apache/conf/httpd.conf)
- [docker/apache/conf/opencart.conf](docker/apache/conf/opencart.conf)
- [docker/nginx/Dockerfile](docker/nginx/Dockerfile)
- [docker/nginx/conf/default.conf](docker/nginx/conf/default.conf)
- [docker/nginx/conf/nginx.conf](docker/nginx/conf/nginx.conf)
- [docker/php/Dockerfile](docker/php/Dockerfile)
- [docker/php/cron/crontab](docker/php/cron/crontab)
- [docker/php/docker-opencart-entrypoint](docker/php/docker-opencart-entrypoint)
- [docker/php/supervisor/services/cron.conf](docker/php/supervisor/services/cron.conf)
- [docker/php/supervisor/services/php-fpm.conf](docker/php/supervisor/services/php-fpm.conf)
- [docker/php/supervisor/supervisord.conf](docker/php/supervisor/supervisord.conf)
- [phpstan.neon](phpstan.neon)
- [tools/Dockerfile](tools/Dockerfile)
- [tools/php-cs-fixer.phar](tools/php-cs-fixer.phar)
- [tools/phpstan.phar](tools/phpstan.phar)
- [tools/phpstan/LoadedProperty.php](tools/phpstan/LoadedProperty.php)
- [tools/phpstan/RegistryPropertyReflectionExtension.php](tools/phpstan/RegistryPropertyReflectionExtension.php)
- [upload/system/library/session/redis.php](upload/system/library/session/redis.php)
- [upload/system/storage/vendor/autoload.php](upload/system/storage/vendor/autoload.php)
- [upload/system/storage/vendor/bin/pscss](upload/system/storage/vendor/bin/pscss)
- [upload/system/storage/vendor/composer/autoload_static.php](upload/system/storage/vendor/composer/autoload_static.php)

</details>



OpenCart provides a standardized, containerized development environment using Docker and Docker Compose. This environment is designed to streamline the onboarding process by automating system requirement checks, database initialization, and web server configuration.

## Overview and Architecture

The development environment is orchestrated via `docker-compose.yml` and managed through a `Makefile` for ease of use. It supports multiple PHP versions and various web server configurations (Apache or Nginx).

### System Components
The environment consists of several core and optional services:
*   **PHP/Apache/Nginx**: The application layer, supporting PHP 8.0+ as required by the core [composer.json:25]().
*   **MySQL**: The default database engine, using MariaDB image [docker-compose.yml:117]().
*   **Optional Services**: Adminer (DB management), Redis/Memcached (caching), and PostgreSQL (alternative DB). These are enabled via Docker Compose profiles [README.md:123-141]().

### Code-to-Service Mapping
The following diagram maps the high-level system names used in the documentation to the specific Docker entities and entrypoint scripts.

**Service and Entity Mapping**
```mermaid
graph TD
    subgraph "Host Machine"
        M["Makefile"]
    end

    subgraph "Docker Compose Space"
        subgraph "App Container (PHP-FPM/Apache)"
            EP["docker-opencart-entrypoint"]
            CRON["Cron Service"]
            CLI["cli_install.php"]
        end

        subgraph "DB Container"
            MYSQL["MySQL Server"]
        end
    end

    M -- "make up" --> EP
    EP -- "Executes" --> CLI
    CLI -- "Initializes" --> MYSQL
    CRON -- "Runs Tasks" --> CLI
```
Sources: [README.md:72-83](), [docker/php/docker-opencart-entrypoint:1-50](), [docker/php/docker-opencart-entrypoint:81-96]()

## Configuration and Environment Variables

The environment configuration is primarily managed through `docker/.env.docker`. Note that OpenCart itself does not use `.env` files for application logic; this file is strictly for the Docker Compose orchestration [README.md:63-68]().

### Key Environment Variables
| Variable | Description | Default |
| :--- | :--- | :--- |
| `PHP_VERSION` | Sets the PHP version for the build | `8.4` |
| `DB_DRIVER` | Database driver for installation | `mysqli` |
| `OPENCART_HTTP_SERVER` | The base URL for the local site | `http://localhost/` |
| `OPENCART_USERNAME` | Default admin username | `admin` |
| `OPENCART_PASSWORD` | Default admin password | `admin` |
| `OPENCART_ADMIN_EMAIL` | Default admin email | `admin@example.com` |

Sources: [README.md:106-115](), [docker-compose.yml:76-89](), [docker/php/docker-opencart-entrypoint:82-92]()

## Automated Installation (Entrypoint)

The PHP container utilizes a custom entrypoint script, `docker-opencart-entrypoint` [docker/php/docker-opencart-entrypoint:1-150](), to handle the "cold start" of the application.

### Data Flow: Auto-Installation
When the container starts, the entrypoint script checks for the existence of `install.lock` [docker/php/docker-opencart-entrypoint:66](). If `install.lock` is not found and `install/cli_install.php` exists, it triggers the CLI installer to bootstrap the system. It also syncs database-related environment variables to `config.php` and `admin/config.php` if these files already exist [docker/php/docker-opencart-entrypoint:41-60]().

```mermaid
sequenceDiagram
    participant D as Docker Engine
    participant E as docker-opencart-entrypoint
    participant CLI as cli_install.php
    participant DB as MySQL
    participant FS as File System

    D->>E: Start Container (docker-opencart-entrypoint)
    E->>FS: Check for config.php and admin/config.php
    alt config.php or admin/config.php exists
        E->>E: Sync DB_DRIVER, DB_HOSTNAME, etc. from ENV to config files
    end
    E->>FS: Check for install.lock
    alt install.lock not found AND cli_install.php exists
        E->>FS: Copy config-dist.php to config.php (if not exists)
        E->>FS: Copy admin/config-dist.php to admin/config.php (if not exists)
        E->>CLI: php install/cli_install.php install --username ...
        CLI->>DB: Create database schema and import data
        CLI->>FS: Create install.lock
        E->>FS: Copy .htaccess.txt to .htaccess (if not exists)
        E->>FS: Fix file permissions (chown, chmod)
        E->>E: Setup cron
    end
    E->>D: Start Supervisord (PHP-FPM, Cron)
```
Sources: [docker/php/docker-opencart-entrypoint:1-150](), [docker/php/docker-opencart-entrypoint:66-96]()

## The CLI Installer

The `cli_install.php` script [docker/php/docker-opencart-entrypoint:81]() is the engine behind the automated setup. It bypasses the web-based wizard to perform:
1.  **Requirement Validation**: Checks for PHP version, `gd`, `curl`, `openssl`, and `mysqli` extensions.
2.  **Database Schema Creation**: Loads `db_schema.php` and executes `CREATE TABLE` statements.
3.  **Data Seeding**: Imports default data from `opencart.sql` and sets the initial admin user.

Sources: [docker/php/docker-opencart-entrypoint:81-92]()

## Task System and Cron Setup

The Docker environment includes a pre-configured cron service to handle background tasks introduced in OpenCart 4.x.

*   **Configuration**: The crontab is defined in `docker/php/cron/crontab` [docker/php/cron/crontab:1-5](). This file is copied to `/etc/cron.d/opencart` by the entrypoint script [docker/php/docker-opencart-entrypoint:128]().
*   **Execution**: It typically invokes the OpenCart task runner via CLI to process mail queues and scheduled tasks.
*   **Process Management**: In the PHP container, `supervisord` is used to manage both the PHP-FPM process and the `cron` daemon simultaneously [docker/php/supervisor/supervisord.conf:1-15](), [docker/php/supervisor/services/cron.conf:1-5](), [docker/php/supervisor/services/php-fpm.conf:1-5]().

Sources: [docker/php/supervisor/supervisord.conf:1-15](), [docker/php/cron/crontab:1-5](), [docker/php/docker-opencart-entrypoint:126-139]()

## Makefile Targets

The `Makefile` provides a high-level interface for common development tasks, abstracting complex Docker commands.

| Target | Command | Purpose |
| :--- | :--- | :--- |
| `make init` | `cp docker/.env.docker.example docker/.env.docker` | Initializes the local env file [README.md:74](). |
| `make build` | `docker-compose build` | Builds the PHP and Web server images [README.md:78](). |
| `make up` | `docker-compose up -d` | Starts the environment [README.md:82](). |
| `make down` | `docker-compose down` | Stops and removes containers [README.md:91](). |
| `make php` | `docker-compose exec php bash` | Opens a shell inside the PHP container [README.md:99](). |
| `make logs` | `docker-compose logs -f` | Follows logs from all services [README.md:95](). |
| `make help` | `grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \| sort \| awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'` | Displays all available commands [README.md:103-104](). |

Sources: [README.md:87-104](), [Makefile:1-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/marketplace/api.php](upload/admin/controller/marketplace/api.php)
- [upload/admin/controller/marketplace/installer.php](upload/admin/controller/marketplace/installer.php)
- [upload/admin/controller/marketplace/marketplace.php](upload/admin/controller/marketplace/marketplace.php)
- [upload/admin/controller/sale/order.php](upload/admin/controller/sale/order.php)
- [upload/admin/controller/sale/subscription.php](upload/admin/controller/sale/subscription.php)
- [upload/admin/controller/startup/error.php](upload/admin/controller/startup/error.php)
- [upload/admin/controller/startup/extension.php](upload/admin/controller/startup/extension.php)
- [upload/admin/controller/task/catalog/Information.php](upload/admin/controller/task/catalog/Information.php)
- [upload/admin/controller/task/catalog/article.php](upload/admin/controller/task/catalog/article.php)
- [upload/admin/controller/task/catalog/banner.php](upload/admin/controller/task/catalog/banner.php)
- [upload/admin/controller/task/catalog/category.php](upload/admin/controller/task/catalog/category.php)
- [upload/admin/controller/task/catalog/country.php](upload/admin/controller/task/catalog/country.php)
- [upload/admin/controller/task/catalog/currency.php](upload/admin/controller/task/catalog/currency.php)
- [upload/admin/controller/task/catalog/customer_group.php](upload/admin/controller/task/catalog/customer_group.php)
- [upload/admin/controller/task/catalog/language.php](upload/admin/controller/task/catalog/language.php)
- [upload/admin/controller/task/catalog/location.php](upload/admin/controller/task/catalog/location.php)
- [upload/admin/controller/task/catalog/manufacturer.php](upload/admin/controller/task/catalog/manufacturer.php)
- [upload/admin/controller/task/catalog/product.php](upload/admin/controller/task/catalog/product.php)
- [upload/admin/controller/task/catalog/return_reason.php](upload/admin/controller/task/catalog/return_reason.php)
- [upload/admin/controller/task/catalog/review.php](upload/admin/controller/task/catalog/review.php)
- [upload/admin/controller/task/catalog/store.php](upload/admin/controller/task/catalog/store.php)
- [upload/admin/controller/task/catalog/template.php](upload/admin/controller/task/catalog/template.php)
- [upload/admin/controller/task/catalog/topic.php](upload/admin/controller/task/catalog/topic.php)
- [upload/admin/controller/task/catalog/translation.php](upload/admin/controller/task/catalog/translation.php)
- [upload/admin/index.php](upload/admin/index.php)
- [upload/admin/language/en-gb/marketplace/api.php](upload/admin/language/en-gb/marketplace/api.php)
- [upload/admin/language/en-gb/marketplace/installer.php](upload/admin/language/en-gb/marketplace/installer.php)
- [upload/admin/language/en-gb/marketplace/marketplace.php](upload/admin/language/en-gb/marketplace/marketplace.php)
- [upload/admin/language/en-gb/sale/order.php](upload/admin/language/en-gb/sale/order.php)
- [upload/admin/language/en-gb/sale/subscription.php](upload/admin/language/en-gb/sale/subscription.php)
- [upload/admin/model/sale/order.php](upload/admin/model/sale/order.php)
- [upload/admin/model/sale/returns.php](upload/admin/model/sale/returns.php)
- [upload/admin/model/sale/subscription.php](upload/admin/model/sale/subscription.php)
- [upload/admin/model/setting/extension.php](upload/admin/model/setting/extension.php)
- [upload/admin/view/template/marketplace/api.twig](upload/admin/view/template/marketplace/api.twig)
- [upload/admin/view/template/marketplace/installer.twig](upload/admin/view/template/marketplace/installer.twig)
- [upload/admin/view/template/marketplace/installer_extension.twig](upload/admin/view/template/marketplace/installer_extension.twig)
- [upload/admin/view/template/marketplace/marketplace_comment.twig](upload/admin/view/template/marketplace/marketplace_comment.twig)
- [upload/admin/view/template/marketplace/marketplace_info.twig](upload/admin/view/template/marketplace/marketplace_info.twig)
- [upload/admin/view/template/marketplace/marketplace_list.twig](upload/admin/view/template/marketplace/marketplace_list.twig)
- [upload/admin/view/template/sale/order_info.twig](upload/admin/view/template/sale/order_info.twig)
- [upload/admin/view/template/sale/order_invoice.twig](upload/admin/view/template/sale/order_invoice.twig)
- [upload/admin/view/template/sale/order_shipping.twig](upload/admin/view/template/sale/order_shipping.twig)
- [upload/admin/view/template/sale/subscription_info.twig](upload/admin/view/template/sale/subscription_info.twig)
- [upload/catalog/controller/api/cart.php](upload/catalog/controller/api/cart.php)
- [upload/catalog/controller/api/customer.php](upload/catalog/controller/api/customer.php)
- [upload/catalog/controller/api/order.php](upload/catalog/controller/api/order.php)
- [upload/catalog/controller/event/debug.php](upload/catalog/controller/event/debug.php)
- [upload/catalog/controller/event/translation.php](upload/catalog/controller/event/translation.php)
- [upload/catalog/controller/startup/error.php](upload/catalog/controller/startup/error.php)
- [upload/catalog/controller/startup/extension.php](upload/catalog/controller/startup/extension.php)
- [upload/catalog/model/checkout/order.php](upload/catalog/model/checkout/order.php)
- [upload/catalog/model/checkout/subscription.php](upload/catalog/model/checkout/subscription.php)
- [upload/index.php](upload/index.php)
- [upload/system/config/admin.php](upload/system/config/admin.php)
- [upload/system/config/catalog.php](upload/system/config/catalog.php)
- [upload/system/config/default.php](upload/system/config/default.php)
- [upload/system/config/install.php](upload/system/config/install.php)
- [upload/system/engine/action.php](upload/system/engine/action.php)
- [upload/system/engine/controller.php](upload/system/engine/controller.php)
- [upload/system/engine/event.php](upload/system/engine/event.php)
- [upload/system/engine/factory.php](upload/system/engine/factory.php)
- [upload/system/engine/loader.php](upload/system/engine/loader.php)
- [upload/system/engine/model.php](upload/system/engine/model.php)
- [upload/system/engine/proxy.php](upload/system/engine/proxy.php)
- [upload/system/engine/registry.php](upload/system/engine/registry.php)
- [upload/system/framework.php](upload/system/framework.php)
- [upload/system/helper/db_schema.php](upload/system/helper/db_schema.php)
- [upload/system/library/cart/currency.php](upload/system/library/cart/currency.php)
- [upload/system/library/cart/customer.php](upload/system/library/cart/customer.php)
- [upload/system/library/cart/length.php](upload/system/library/cart/length.php)
- [upload/system/library/cart/tax.php](upload/system/library/cart/tax.php)
- [upload/system/library/cart/user.php](upload/system/library/cart/user.php)
- [upload/system/library/cart/weight.php](upload/system/library/cart/weight.php)
- [upload/system/library/request.php](upload/system/library/request.php)
- [upload/system/library/session.php](upload/system/library/session.php)
- [upload/system/library/session/db.php](upload/system/library/session/db.php)
- [upload/system/library/session/file.php](upload/system/library/session/file.php)
- [upload/system/startup.php](upload/system/startup.php)
- [upload/system/storage/marketplace/oc_language_example.ocmod.zip](upload/system/storage/marketplace/oc_language_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip](upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_payment_example.ocmod.zip](upload/system/storage/marketplace/oc_payment_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_theme_example.ocmod.zip](upload/system/storage/marketplace/oc_theme_example.ocmod.zip)
- [upload/system/storage/marketplace/opencart.ocmod.zip](upload/system/storage/marketplace/opencart.ocmod.zip)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the OpenCart codebase. It is intended for onboarding engineers to understand the internal nomenclature and the code entities associated with these concepts.

## Core Framework Concepts

### Action
An `Action` represents a command or a route to be executed. It parses a route string (e.g., `account/login`) into a class and method call.
*   **Implementation:** The `Action` class handles the resolution of routes to specific controller files and methods.
*   **Code Pointers:** Defined in `upload/system/engine/action.php`.

### Registry
A central dependency injection container used throughout the application. Almost all core objects (Database, Session, Config, Loader) are stored in and retrieved from the Registry.
*   **Implementation:** Objects are accessed via `$this->registry->get('name')`.
*   **Code Pointers:** Referenced as a mixin in `upload/system/engine/loader.php:15-17()`.

### Loader
The primary utility for loading controllers, models, views, and libraries into the Registry.
*   **Key Functions:**
    *   `controller()`: Loads and executes a controller method [upload/system/engine/loader.php:69-122()]().
    *   `model()`: Loads a model class and creates a proxy for it [upload/system/engine/loader.php:131-161()]().
    *   `view()`: Renders a Twig template [upload/system/engine/loader.php:174-194()]().
    *   `language()`: Loads language files [upload/system/engine/loader.php:198-220()]().
    *   `library()`: Loads a system library [upload/system/engine/loader.php:230-251()]().
    *   `config()`: Loads configuration files [upload/system/engine/loader.php:255-275()]().

Sources:
- `upload/system/engine/loader.php`

### Event (Hooks)
A system that allows developers to intercept execution before or after specific actions (Controllers, Models, Views, Config, Languages).
*   **Implementation:** Triggered within the Loader using `$this->event->trigger()`.
*   **Code Pointers:** Example of controller triggers in `upload/system/engine/loader.php:110-115()`.

Sources:
- `upload/system/engine/loader.php`

## Domain Concepts

### Order Status
A numerical ID representing the current state of an order (e.g., Pending, Shipped, Complete).
*   **Implementation:** Managed via the `localisation/order_status` model.
*   **Code Pointers:** Fetched in the Admin Order controller [upload/admin/controller/sale/order.php:136-138()]().

Sources:
- `upload/admin/controller/sale/order.php`

### Subscription (Recurring)
A billing plan where customers are charged on a cycle (day, week, month, year).
*   **Implementation:** Managed via `Opencart\Admin\Controller\Sale\Subscription` and stored in the `subscription` table.
*   **Code Pointers:** `upload/admin/controller/sale/subscription.php:2-8()`.

Sources:
- `upload/admin/controller/sale/subscription.php`

### OCMOD / Extension Installer
The system for installing third-party modifications. Packages are uploaded as `.ocmod.zip` files containing an `install.json` manifest.
*   **Implementation:** Handled by the Installer controller which unzips and processes the manifest. The `oc_directory_read` helper function is used to find `.ocmod.zip` files in the marketplace storage directory.
*   **Code Pointers:** `upload/admin/controller/marketplace/installer.php:90-139()`.

Sources:
- `upload/admin/controller/marketplace/installer.php`

## Technical Mapping Diagrams

### Request to Code Entity Mapping
The following diagram bridges the natural language concept of a "Request" to the specific classes and methods that handle it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Web Request / Route"]
        TPL["HTML Template"]
        DBA["Database Query"]
    end

    subgraph "Code Entity Space"
        Action["Opencart\System\Engine\Action"]
        Loader["Opencart\System\Engine\Loader"]
        Template["Opencart\System\Library\Template"]
        DB["Opencart\System\Library\DB"]
        Controller["Opencart\System\Engine\Controller"]
        Registry["Opencart\System\Engine\Registry"]
        Event["Opencart\System\Engine\Event"]
    end

    REQ -- "Initial Route" --> Action
    Action -- "Execute" --> Loader
    Loader -- "Loads Controller" --> Controller
    Controller -- "Uses Registry" --> Registry
    Controller -- "Loads Model/View/Library" --> Loader
    Loader -- "Renders View" --> Template
    Template -- "Outputs HTML" --> TPL
    Controller -- "Performs DB Ops" --> DB
    DB -- "Executes SQL" --> DBA
    Loader -- "Triggers Events" --> Event
    Controller -- "Triggers Events" --> Event
```
Sources:
- `upload/system/engine/loader.php:17-21()`
- `upload/system/engine/action.php:1-10()`
- `upload/system/library/db.php:1-10()`
- `upload/system/framework.php:13-15()`
- `upload/system/framework.php:61-64()`

### Checkout Flow Mapping
Mapping the "Checkout" domain concept to the specific controllers and models involved in the transaction lifecycle.

```mermaid
graph LR
    subgraph "Natural Language: Checkout Process"
        AddCart["Add to Cart"]
        SetCustomer["Set Customer Details"]
        SetPaymentAddress["Set Payment Address"]
        SetShippingAddress["Set Shipping Address"]
        SetShippingMethod["Set Shipping Method"]
        SetPaymentMethod["Set Payment Method"]
        ConfirmOrder["Confirm Order"]
    end

    subgraph "Code Entity Space"
        ApiCartCtrl["Opencart\Catalog\Controller\Api\Cart"]
        ApiCustomerCtrl["Opencart\Catalog\Controller\Api\Customer"]
        ApiPaymentAddressCtrl["Opencart\Catalog\Controller\Api\Payment_Address"]
        ApiShippingAddressCtrl["Opencart\Catalog\Controller\Api\Shipping_Address"]
        ApiShippingMethodCtrl["Opencart\Catalog\Controller\Api\Shipping_Method"]
        ApiPaymentMethodCtrl["Opencart\Catalog\Controller\Api\Payment_Method"]
        ApiOrderCtrl["Opencart\Catalog\Controller\Api\Order"]
        CheckoutOrderModel["Opencart\Catalog\Model\Checkout\Order"]
    end

    AddCart --> ApiCartCtrl
    SetCustomer --> ApiCustomerCtrl
    SetPaymentAddress --> ApiPaymentAddressCtrl
    SetShippingAddress --> ApiShippingAddressCtrl
    SetShippingMethod --> ApiShippingMethodCtrl
    SetPaymentMethod --> ApiPaymentMethodCtrl
    ConfirmOrder --> ApiOrderCtrl
    ApiOrderCtrl -- "Calls addOrder()" --> CheckoutOrderModel
    CheckoutOrderModel -- "INSERT INTO `order`" --> DB[("Database")]

    ApiOrderCtrl -- "Handles API calls" --> ApiCustomerCtrl
    ApiOrderCtrl -- "Handles API calls" --> ApiCartCtrl
    ApiOrderCtrl -- "Handles API calls" --> ApiPaymentAddressCtrl
    ApiOrderCtrl -- "Handles API calls" --> ApiShippingAddressCtrl
    ApiOrderCtrl -- "Handles API calls" --> ApiShippingMethodCtrl
    ApiOrderCtrl -- "Handles API calls" --> ApiPaymentMethodCtrl
```
Sources:
- `upload/catalog/controller/api/order.php:26-69()`
- `upload/catalog/controller/api/order.php:80-82()`
- `upload/catalog/controller/api/order.php:89-91()`
- `upload/catalog/controller/api/order.php:96-106()`
- `upload/catalog/controller/api/order.php:113-126()`
- `upload/catalog/controller/api/order.php:168-182()`
- `upload/catalog/controller/api/order.php:225-233()`
- `upload/catalog/model/checkout/order.php:92-95()`

## Terminology Table

| Term | Definition | Code Entity / Pointer |
| :--- | :--- | :--- |
| **User Token** | A security hash used in the Admin panel to prevent CSRF and unauthorized access. | `$this->session->data['user_token']` [upload/admin/controller/sale/order.php:108-113()]() |
| **Route** | The path to a controller method, e.g., `catalog/product.list`. | `$this->request->get['route']` [upload/system/engine/loader.php:71-79()]() |
| **DB_PREFIX** | A string prepended to all database table names (defined in `config.php`). | `DB_PREFIX` [upload/catalog/model/checkout/order.php:93()]() |
| **OC_DB_SCHEMA** | The function defining the core database structure during installation. | `oc_db_schema()` [upload/system/helper/db_schema.php:78-81()]() |
| **Breadcrumbs** | Navigation links displayed at the top of pages. | `$data['breadcrumbs']` [upload/admin/controller/sale/order.php:104-114()]() |
| **Filter** | URL parameters used to narrow down lists in the admin. | `filter_order_id`, `filter_customer` [upload/admin/controller/sale/order.php:17-81()]() |
| **Custom Field** | User-defined fields for customers or addresses. | `custom_field` [upload/catalog/model/checkout/order.php:93()]() |
| **Invoice Prefix** | A prefix added to invoice numbers, configured in settings. | `invoice_prefix` [upload/catalog/model/checkout/order.php:93()]() |
| **APPLICATION** | A constant defining the current application context (e.g., `Admin`, `Catalog`, `Install`). | `APPLICATION` [upload/index.php:1-3()](), [upload/admin/index.php:1-3()]() |
| **Registry** | The central container for storing and retrieving core objects. | `\Opencart\System\Engine\Registry` [upload/system/framework.php:13-15()]() |
| **Loader** | The class responsible for loading controllers, models, views, and libraries. | `\Opencart\System\Engine\Loader` [upload/system/framework.php:78-80()]() |
| **Session** | Manages user session data, with various storage engines. | `\Opencart\System\Library\Session` [upload/system/framework.php:119-142()]() |
| **OCMOD.zip** | The file format for OpenCart modifications, containing an `install.json` manifest. | `/.+\.ocmod\.zip$/` [upload/admin/controller/marketplace/installer.php:90-91()]() |

Sources:
- `upload/admin/controller/sale/order.php`
- `upload/catalog/model/checkout/order.php`
- `upload/system/helper/db_schema.php`
- `upload/system/engine/loader.php`
- `upload/index.php`
- `upload/admin/index.php`
- `upload/system/framework.php`
- `upload/admin/controller/marketplace/installer.php`
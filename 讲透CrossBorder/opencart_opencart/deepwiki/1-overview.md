<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 1 Overview · fetched 2026-11-17 -->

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


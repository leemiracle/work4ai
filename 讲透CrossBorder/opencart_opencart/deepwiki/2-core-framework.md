<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 2 Core Framework · fetched 2026-11-17 -->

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


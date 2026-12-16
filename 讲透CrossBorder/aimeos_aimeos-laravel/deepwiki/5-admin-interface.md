<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 5 Admin Interface · fetched 2026-11-17 -->

# Admin Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [routes/aimeos.php](routes/aimeos.php)
- [src/Base/Shop.php](src/Base/Shop.php)
- [src/Controller/JqadmController.php](src/Controller/JqadmController.php)
- [src/Controller/ResolveController.php](src/Controller/ResolveController.php)
- [tests/Base/AimeosTest.php](tests/Base/AimeosTest.php)
- [tests/Base/ContextTest.php](tests/Base/ContextTest.php)
- [tests/Controller/JqadmControllerTest.php](tests/Controller/JqadmControllerTest.php)
- [tests/Controller/JsonadmControllerTest.php](tests/Controller/JsonadmControllerTest.php)
- [tests/Controller/ResolveControllerTest.php](tests/Controller/ResolveControllerTest.php)
- [views/jqadm/index.blade.php](views/jqadm/index.blade.php)

</details>



The Admin Interface in Aimeos Laravel provides a comprehensive backend management system for e-commerce operations. This documentation describes the architecture, components, and functionality of the administrative interface, which includes a jQuery-based user interface (JQAdm), a JSON REST API (JSONAdm), and a GraphQL API.

For information about the frontend shop functionality, see [Frontend Shop](#4). For API integration details, see [API Layer](#6).

## 1. Overview and Architecture

The Aimeos administrative interface provides tools for managing all aspects of an e-commerce system, including:

- Product catalog management
- Order processing
- Customer management
- Content management
- System configuration
- Analytics and reporting

```mermaid
flowchart TB
    subgraph "Admin Interface Components"
        direction TB
        AdminUI["Admin UI (JQAdm)"]
        JSONAPI["JSON REST API (JSONAdm)"]
        GraphQLAPI["GraphQL API"]
    end

    subgraph "Middleware"
        direction TB
        Auth["Authentication"]
        Authorization["Authorization"]
    end

    subgraph "Controllers"
        direction TB
        JqadmController["JqadmController"]
        JsonadmController["JsonadmController"]
        GraphqlController["GraphqlController"]
    end

    subgraph "Context System"
        direction TB
        ContextManager["Context Service"]
        I18n["Internationalization"]
        Config["Configuration"]
        View["View Rendering"]
    end

    subgraph "Data Access"
        direction TB
        Managers["Domain Managers"]
        Database[(Database)]
    end

    Browser["Administrator Browser"] --> Auth
    Auth --> Authorization
    Authorization --> Controllers

    JqadmController --> AdminUI
    JsonadmController --> JSONAPI
    GraphqlController --> GraphQLAPI

    Controllers --> ContextManager
    ContextManager --> Managers
    Managers --> Database

    ContextManager --> I18n
    ContextManager --> Config
    ContextManager --> View
```

Sources: [src/Controller/JqadmController.php:20-300](), [routes/aimeos.php:1-84]()

The Admin Interface follows a layered architecture:

1. **Routes and Middleware** - Define URL endpoints and apply authentication/authorization
2. **Controllers** - Process requests and coordinate between components
3. **Admin Clients** - Implement business logic and interface rendering
4. **Context System** - Provides access to configuration, database, and other resources
5. **Domain Managers** - Handle data persistence and business rules

This separation of concerns allows for flexible customization while maintaining a clean architecture.

## 2. Authentication and Authorization

The Admin Interface is protected by:

1. **Authentication** - Using Laravel's built-in authentication system
2. **Role-based authorization** - Configurable roles control access to admin functions

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant Router as "Laravel Router"
    participant Auth as "Auth Middleware"
    participant JQAdm as "JQAdm Controller"
    participant Policy as "Authorization Policy"
    participant Admin_Client as "Admin Client"

    Admin->>Router: Access admin URL
    Router->>Auth: Check authentication
    
    alt Not authenticated
        Auth->>Admin: Redirect to login
    else Is authenticated
        Auth->>JQAdm: Forward request
        JQAdm->>Policy: authorize('admin', [roles])
        
        alt Not authorized
            Policy->>JQAdm: Throw AuthorizationException
            JQAdm->>Admin: 403 Forbidden
        else Is authorized
            Policy->>JQAdm: Allow access
            JQAdm->>Admin_Client: Create admin client
            Admin_Client->>JQAdm: Return HTML content
            JQAdm->>Admin: Display admin interface
        end
    end
```

Sources: [src/Controller/JqadmController.php:30-36](), [src/Controller/JqadmController.php:65-69](), [routes/aimeos.php:16-18]()

Authorization is implemented in the controller methods, checking if the user has the required roles:

```php
if( config( 'shop.authorize', true ) ) {
    $this->authorize( 'admin', [JqadmController::class, config( 'shop.roles', ['admin', 'editor'] )] );
}
```

Routes are configured with the 'auth' middleware to enforce authentication:

```php
if( ( $conf = config( 'shop.routes.jqadm', ['prefix' => 'admin/{site}/jqadm', 'middleware' => ['web', 'auth']] ) ) !== false ) {
    Route::group( $conf, function() {
        // Admin routes...
    });
}
```

## 3. jQuery Admin Interface (JQAdm)

The jQuery-based admin interface (JQAdm) provides a feature-rich web UI for administration. It is the primary interface for human administrators.

### 3.1 JQAdm Controller

The JQAdm controller handles HTTP requests for the admin interface and maps them to appropriate operations:

| Action | HTTP Method | Purpose |
|--------|-------------|---------|
| fileAction | GET | Serves CSS and JS assets for the admin interface |
| batchAction | POST | Performs operations on multiple items at once |
| copyAction | GET/POST | Creates a copy of an existing item |
| createAction | GET/POST | Creates a new item |
| deleteAction | POST | Removes one or more items |
| exportAction | GET/POST | Exports data for reporting or integration |
| getAction | GET | Retrieves a single item |
| importAction | POST | Imports data from external sources |
| saveAction | POST | Updates an existing item |
| searchAction | GET/POST | Searches for items based on criteria |

Sources: [src/Controller/JqadmController.php:30-245](), [tests/Controller/JqadmControllerTest.php:5-119]()

### 3.2 JQAdm Routes

The admin interface routes follow a RESTful pattern:

```mermaid
graph LR
    subgraph "JQAdm Routes"
        direction LR
        root["admin/{site}/jqadm"] --> file["file/{name}/{locale}"]
        root --> batch["batch/{resource}"]
        root --> copy["copy/{resource}/{id}"]
        root --> create["create/{resource}"]
        root --> delete["delete/{resource}/{id?}"]
        root --> export["export/{resource}"]
        root --> get["get/{resource}/{id}"]
        root --> import["import/{resource}"]
        root --> save["save/{resource}"]
        root --> search["search/{resource}"]
    end

    subgraph "Route Parameters"
        direction TB
        site["site - Shop site code"]
        resource["resource - Entity type (product, order, etc.)"]
        id["id - Entity identifier"]
        locale["locale - Language code"]
        name["name - Asset filename"]
    end
```

Sources: [routes/aimeos.php:16-71]()

All routes include a `site` parameter to support multi-site installations.

### 3.3 Admin UI Template

The admin interface uses a main Blade template (`views/jqadm/index.blade.php`) that provides:

1. HTML structure and DOCTYPE
2. CSS and JavaScript imports
3. Meta tags for security and responsiveness
4. Light/dark theme support
5. Content container for dynamic content

Sources: [views/jqadm/index.blade.php:1-49]()

## 4. JSON REST API (JSONAdm)

The JSONAdm component provides a RESTful API for programmatic administration of the e-commerce system. This can be used for:

- Custom admin tools
- Integration with external systems
- Automation scripts

### 4.1 JSON API Routes

The JSONAdm routes follow standard REST conventions:

| HTTP Method | Route | Action | Purpose |
|-------------|-------|--------|---------|
| DELETE | /jsonadm/{resource}/{id?} | deleteAction | Remove resource(s) |
| GET | /jsonadm/{resource}/{id?} | getAction | Retrieve resource(s) |
| PATCH | /jsonadm/{resource}/{id?} | patchAction | Partially update resource(s) |
| POST | /jsonadm/{resource}/{id?} | postAction | Create new resource(s) |
| PUT | /jsonadm/{resource}/{id?} | putAction | Replace resource(s) |
| OPTIONS | /jsonadm/{resource?} | optionsAction | Get metadata about resources |

Sources: [routes/aimeos.php:87-122](), [tests/Controller/JsonadmControllerTest.php:5-211]()

### 4.2 JSON API Data Format

The JSONAdm API follows a standard format for data exchange:

```
{
  "data": {
    "type": "resource-type",
    "id": "resource-id",
    "attributes": {
      "property1": "value1",
      "property2": "value2"
    }
  },
  "meta": {
    "total": 1
  }
}
```

For bulk operations, multiple items can be included in the `data` array.

Sources: [tests/Controller/JsonadmControllerTest.php:53-55](), [tests/Controller/JsonadmControllerTest.php:115-119]()

## 5. GraphQL API

The GraphQL API provides a modern, query-based approach to accessing and modifying administrative data. This is particularly useful for:

- Complex data requirements with a single request
- Custom admin interfaces with precise data needs
- Mobile admin applications

### 5.1 GraphQL Routes

The GraphQL API is exposed through a single endpoint:

```
POST /admin/{site}/graphql
```

All GraphQL operations (queries, mutations, and subscriptions) are handled through this single endpoint with POST requests.

Sources: [routes/aimeos.php:74-84]()

### 5.2 GraphQL Authentication

Like the other admin interfaces, the GraphQL API is protected by authentication and authorization:

```php
if( ( $conf = config( 'shop.routes.graphql', ['prefix' => 'admin/{site}/graphql', 'middleware' => ['web', 'auth']] ) ) !== false ) {
    // GraphQL route definition...
}
```

Sources: [routes/aimeos.php:74-76]()

## 6. Creating Admin Context

A key aspect of the admin interface is the creation of a proper context for operations. The context encapsulates:

- Site configuration
- User permissions
- Locale settings
- Resource access

```mermaid
sequenceDiagram
    participant Controller as "JqadmController"
    participant ContextSvc as "Context Service"
    participant I18n as "I18n Service"
    participant Locale as "Locale Service"
    participant SiteManager as "Site Manager"
    participant View as "View Service"
    participant AdminClient as "Admin Client"

    Controller->>ContextSvc: get(false, 'backend')
    ContextSvc->>Controller: context
    Controller->>I18n: get([lang, 'en'])
    I18n->>Controller: i18n objects
    Controller->>context: setI18n(i18n objects)
    Controller->>Locale: getBackend(context, site)
    Locale->>Controller: locale
    Controller->>context: setLocale(locale)
    Controller->>SiteManager: find(site)
    SiteManager->>Controller: siteItem
    Controller->>context: config()->apply(siteConfig)
    Controller->>View: create(context, paths, lang)
    View->>Controller: view
    Controller->>context: setView(view)
    Controller->>AdminClient: create(context, aimeos, resource)
    AdminClient->>Controller: client
```

Sources: [src/Controller/JqadmController.php:253-278]()

The controller's `createAdmin()` method creates this context with proper configuration:

1. Gets the context from the service
2. Sets internationalization objects
3. Sets locale with site and language
4. Applies site-specific configuration
5. Creates and sets the view with proper templates
6. Creates the admin client with the configured context

## 7. Customization

The Admin Interface can be customized in several ways:

1. **Route Configuration** - Adjusting route prefixes, middleware, etc. in your Laravel configuration
2. **Templates** - Overriding the admin templates in your Laravel views
3. **Themes** - Creating custom themes for the admin interface
4. **Authorization** - Configuring custom roles and permissions

Example route configuration in `config/shop.php`:

```php
'routes' => [
    'jqadm' => [
        'prefix' => 'custom-admin/{site}/jqadm',
        'middleware' => ['web', 'auth', 'custom.admin.middleware'],
    ],
],
```

## 8. Admin Interface Components

The admin interface is composed of various components for different resources:

| Resource | Purpose |
|----------|---------|
| product | Manage products, variants, and attributes |
| catalog | Manage categories and navigation |
| attribute | Manage product attributes and types |
| customer | Manage customer accounts |
| order | Process and manage orders |
| stock | Track inventory levels |
| service | Configure payment and delivery methods |
| supplier | Manage suppliers and manufacturers |
| coupon | Create and manage discount codes |
| locale | Configure languages, currencies, and sites |
| plugin | Manage system plugins and extensions |
| dashboard | Overview and reports |

Each resource has its own set of views and controllers for list, detail, and configuration operations.

## Summary

The Aimeos Laravel Admin Interface provides a comprehensive set of tools for managing an e-commerce system:

1. A user-friendly jQuery-based UI for human administrators
2. A RESTful JSON API for system integration
3. A GraphQL API for complex data operations
4. Proper authentication and authorization
5. Customizable routes, templates, and behavior

Understanding the admin interface architecture helps both users and developers effectively utilize and extend the Aimeos e-commerce framework.

---


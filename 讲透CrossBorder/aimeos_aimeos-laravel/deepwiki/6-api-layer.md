<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 6 API Layer · fetched 2026-11-17 -->

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/shop.php](config/shop.php)
- [src/Controller/AdminController.php](src/Controller/AdminController.php)
- [src/Controller/GraphqlController.php](src/Controller/GraphqlController.php)
- [src/Controller/JsonadmController.php](src/Controller/JsonadmController.php)
- [tests/Controller/JsonapiControllerTest.php](tests/Controller/JsonapiControllerTest.php)

</details>



The API Layer in Aimeos provides interfaces for programmatic access to the e-commerce system. This documentation explains the available API components, their architecture, and integration points. For detailed information about specific APIs, see the [JSON REST API](#6.1), [GraphQL API](#6.2), or [API Authorization](#6.3) pages.

## API Components Overview

Aimeos provides three primary API types for different use cases:

| API Type | Purpose | Access Level | Primary Use Cases |
|----------|---------|--------------|-------------------|
| JSON REST API | Frontend operations | Public/Customer | Product browsing, basket management, checkout |
| JSON Admin API | Backend operations (REST) | Administrative | Resource management, configuration |
| GraphQL API | Backend operations (Query) | Administrative | Flexible data retrieval and manipulation |

### API Component Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        FrontendApp["Frontend Applications"]
        AdminApp["Admin Applications"]
        IntegrationSystems["Integration Systems"]
    end
    
    subgraph "Aimeos API Layer"
        JsonapiController["JsonapiController"]
        JsonadmController["JsonadmController"]
        GraphqlController["GraphqlController"]
    end
    
    subgraph "Core Services"
        ContextService["Context Service"]
        I18nService["I18n Service"]
        LocaleService["Locale Service"]
        ViewService["View Service"]
    end
    
    subgraph "Aimeos Core"
        CoreComponents["Shop Components"]
    end
    
    FrontendApp --> JsonapiController
    AdminApp --> JsonadmController
    AdminApp --> GraphqlController
    IntegrationSystems --> JsonapiController
    IntegrationSystems --> JsonadmController
    
    JsonapiController --> ContextService
    JsonadmController --> ContextService
    GraphqlController --> ContextService
    
    ContextService --> I18nService
    ContextService --> LocaleService
    ContextService --> ViewService
    
    ContextService --> CoreComponents
```

Sources: 
- [src/Controller/JsonadmController.php]()
- [src/Controller/GraphqlController.php]()
- [config/shop.php]()

## API Controllers and Implementation

The API layer consists of controller classes that handle HTTP requests and delegate processing to core implementations:

```mermaid
classDiagram
    class Controller {
        <<Laravel Base Controller>>
    }
    
    class AuthorizesRequests {
        <<Laravel Trait>>
    }
    
    class JsonapiController {
        +getAction(ServerRequestInterface): ResponseInterface
        +postAction(ServerRequestInterface): ResponseInterface
        +patchAction(ServerRequestInterface): ResponseInterface
        +putAction(ServerRequestInterface): ResponseInterface
        +deleteAction(ServerRequestInterface): ResponseInterface
        +optionsAction(ServerRequestInterface): ResponseInterface
    }
    
    class JsonadmController {
        +getAction(ServerRequestInterface): ResponseInterface
        +postAction(ServerRequestInterface): ResponseInterface
        +patchAction(ServerRequestInterface): ResponseInterface
        +putAction(ServerRequestInterface): ResponseInterface
        +deleteAction(ServerRequestInterface): ResponseInterface
        +optionsAction(ServerRequestInterface): ResponseInterface
        #createAdmin(): \Aimeos\Admin\JsonAdm\Iface
    }
    
    class GraphqlController {
        +indexAction(ServerRequestInterface): ResponseInterface
    }
    
    Controller <|-- JsonapiController
    Controller <|-- JsonadmController
    Controller <|-- GraphqlController
    
    AuthorizesRequests -- JsonapiController
    AuthorizesRequests -- JsonadmController
    AuthorizesRequests -- GraphqlController
```

Sources:
- [src/Controller/JsonadmController.php]()
- [src/Controller/GraphqlController.php]()
- [tests/Controller/JsonapiControllerTest.php]()

## API Request Flow

The following diagram shows how API requests are processed:

```mermaid
sequenceDiagram
    participant Client as API Client
    participant Router as Laravel Router
    participant Controller as Aimeos Controller
    participant Auth as Authorization
    participant Context as Context Service
    participant Core as Aimeos Core
    
    Client->>Router: HTTP Request (GET/POST/etc.)
    Router->>Controller: Route to controller action
    
    Controller->>Auth: authorize('admin', roles)
    alt Authorization enabled
        Auth-->>Controller: User authorized
    else Authorization disabled
        Auth-->>Controller: Skip authorization
    end
    
    Controller->>Context: app('aimeos.context')->get()
    Controller->>Context: setI18n(app('aimeos.i18n')->get())
    Controller->>Context: setLocale(app('aimeos.locale')->getBackend())
    Controller->>Context: setView(app('aimeos.view')->create())
    
    Controller->>Core: Execute API operation
    Core-->>Controller: Result data
    Controller-->>Client: HTTP Response
```

Sources:
- [src/Controller/JsonadmController.php:33-41]()
- [src/Controller/JsonadmController.php:128-143]()
- [src/Controller/GraphqlController.php:32-46]()

## JSON REST API (Frontend)

The JSON REST API provides access to frontend shop functionality:

- **Resource Access**: Products, categories, attributes, etc.
- **Basket Operations**: Add, modify, remove items
- **Customer Management**: Registration, profile management
- **Order Processing**: Checkout, order history

### HTTP Methods Mapping

| HTTP Method | Action | Purpose |
|-------------|--------|---------|
| GET | getAction | Retrieve resources |
| POST | postAction | Create new resources |
| PATCH | patchAction | Update parts of existing resources |
| PUT | putAction | Replace existing resources |
| DELETE | deleteAction | Delete resources |
| OPTIONS | optionsAction | Discover available resources and methods |

Sources:
- [tests/Controller/JsonapiControllerTest.php]()

## JSON Admin API (Backend)

The JSON Admin API provides administrative access to the system, following RESTful principles with the same HTTP method mapping as the JSON REST API, but targeting administrative resources.

The backend API is created using the `createAdmin()` method in `JsonadmController`:

```php
protected function createAdmin() : \Aimeos\Admin\JsonAdm\Iface
{
    $site = Route::input( 'site', Request::get( 'site', config( 'shop.mshop.locale.site', 'default' ) ) );
    $lang = Request::get( 'locale', config( 'app.locale', 'en' ) );
    $resource = Route::input( 'resource', '' );

    $aimeos = app( 'aimeos' )->get();
    $templatePaths = $aimeos->getTemplatePaths( 'admin/jsonadm/templates' );

    $context = app( 'aimeos.context' )->get( false, 'backend' );
    $context->setI18n( app( 'aimeos.i18n' )->get( array( $lang, 'en' ) ) );
    $context->setLocale( app( 'aimeos.locale' )->getBackend( $context, $site ) );
    $context->setView( app( 'aimeos.view' )->create( $context, $templatePaths, $lang ) );

    return \Aimeos\Admin\JsonAdm::create( $context, $aimeos, $resource );
}
```

Sources:
- [src/Controller/JsonadmController.php:128-143]()

## GraphQL API (Backend)

The GraphQL API provides a modern approach to querying the system:

- **Single Endpoint**: All operations through one endpoint (`/admin/{site}/graphql`)
- **Flexible Queries**: Request exactly the data you need
- **Reduced Overhead**: No over-fetching or under-fetching

The controller implementation is streamlined:

```php
public function indexAction( ServerRequestInterface $request )
{
    if( config( 'shop.authorize', true ) ) {
        $this->authorize( 'admin', [GraphqlController::class, array_merge( config( 'shop.roles', ['admin', 'editor'] ), ['api'] )] );
    }

    $site = Route::input( 'site', Request::get( 'site', config( 'shop.mshop.locale.site', 'default' ) ) );
    $lang = Request::get( 'locale', config( 'app.locale', 'en' ) );

    $context = app( 'aimeos.context' )->get( false, 'backend' );
    $context->setI18n( app( 'aimeos.i18n' )->get( array( $lang, 'en' ) ) );
    $context->setLocale( app( 'aimeos.locale' )->getBackend( $context, $site ) );
    $context->setView( app( 'aimeos.view' )->create( $context, [], $lang ) );

    return \Aimeos\Admin\Graphql::execute( $context, $request );
}
```

Sources:
- [src/Controller/GraphqlController.php]()

## API Route Configuration

API routes are configured in the `shop.php` configuration file:

```php
'routes' => [
    // 'jsonapi' => ['prefix' => 'jsonapi', 'middleware' => ['web', 'api']],
    // 'jsonadm' => ['prefix' => 'admin/{site}/jsonadm', 'middleware' => ['web', 'auth']],
    // 'graphql' => ['prefix' => 'admin/{site}/graphql', 'middleware' => ['web', 'auth']],
    // other routes...
]
```

This configuration defines:
- URL prefix for each API
- Middleware for authentication and request processing
- Route parameters (like `{site}` for multi-site support)

Sources:
- [config/shop.php:13-30]()

## Authentication and Authorization

API endpoints use Laravel's authorization mechanisms to control access:

```mermaid
flowchart TD
    A["API Request"] --> B{"shop.authorize\nenabled?"}
    B -- "Yes" --> C["Check user roles"]
    B -- "No" --> E["Process Request"]
    
    C --> D{"User has\nrequired role?"}
    D -- "Yes" --> E
    D -- "No" --> F["Return 403\nForbidden"]
    
    E --> G["Return Response"]
```

The roles required for API access are configured in `shop.php`:

```php
'roles' => ['admin', 'editor'], // user groups allowed to access the admin backend
```

For API calls, these roles are augmented with the 'api' role:

```php
$this->authorize( 'admin', [JsonadmController::class, array_merge( config( 'shop.roles', ['admin', 'editor'] ), ['api'] )] );
```

Sources:
- [src/Controller/JsonadmController.php:35-37]()
- [src/Controller/GraphqlController.php:34-36]()
- [config/shop.php:10]()

## API Usage Examples

### JSON REST API Example

```mermaid
sequenceDiagram
    participant Client
    participant API as JsonapiController
    
    Client->>API: GET /jsonapi/product?filter[f_search]=Cafe&sort=product.code
    API-->>Client: {"data":[{"id":"123","attributes":{"product.code":"CNC",...}},...]}
    
    Client->>API: POST /jsonapi/basket/default/product
    Note right of API: {"data":{"attributes":{"product.id":"123"}}}
    API-->>Client: {"data":{"attributes":{...}},"included":[{"attributes":{"order.product.prodcode":"CNC"}}]}
    
    Client->>API: PATCH /jsonapi/basket/default/product/0
    Note right of API: {"data":{"attributes":{"quantity":2}}}
    API-->>Client: {"data":{"attributes":{...}},"included":[{"attributes":{"order.product.quantity":2}}]}
    
    Client->>API: DELETE /jsonapi/basket/default/product/0
    API-->>Client: {"data":{"attributes":{...}},"included":[]}
```

Sources:
- [tests/Controller/JsonapiControllerTest.php:54-92]()

## Summary

The Aimeos API Layer provides comprehensive interfaces for integrating with the e-commerce system:

1. **JSON REST API**: Frontend-focused operations (browsing products, managing baskets)
2. **JSON Admin API**: RESTful administrative operations 
3. **GraphQL API**: Flexible query-based administrative access

Each API leverages the same underlying context infrastructure but targets different use cases and access patterns. For more detailed information about each specific API, refer to the dedicated pages linked at the beginning of this document.

---


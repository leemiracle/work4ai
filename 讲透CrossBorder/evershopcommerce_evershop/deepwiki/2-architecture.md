<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



This document provides a comprehensive overview of the EverShop e-commerce platform architecture, explaining its core components, how they interact, and the underlying design principles. EverShop is built as a modular, GraphQL-based e-commerce platform with React frontend, PostgreSQL database, and a TypeScript/JavaScript codebase organized in a monorepo structure.

## Monorepo Structure

EverShop uses an npm/yarn workspaces-based monorepo architecture. The repository is organized into packages and extensions that can be independently versioned while sharing a unified development environment.

| Package/Directory | Purpose |
|-------------------|---------|
| `packages/evershop` | Main platform package containing core modules and services |
| `packages/create-evershop-app` | Scaffolding tool for creating new EverShop applications |
| `packages/postgres-query-builder` | Custom PostgreSQL query builder utility used across packages |
| `extensions/*` | Independent extension modules (payment gateways, file storage, email services, etc.) |
| `themes/*` | Theme packages for customizing storefront appearance |

Sources:
- [package.json:1-60]()
- [packages/evershop/package.json:1-247]()
- [packages/create-evershop-app/package.json:1-36]()

## High-Level Architecture Overview

EverShop follows a client-server architecture with a clear separation between server-side (Node.js/Express) and client-side (React) code. The system uses a build process that compiles TypeScript to JavaScript and bundles client code with Webpack.

**System Architecture Diagram**

```mermaid
flowchart TD
    subgraph Client["Client Layer"]
        Browser["Browser/React SPA"]
        AdminUI["Admin Panel/React"]
    end

    subgraph Server["Server Layer - Express"]
        Router["lib/router"]
        Middleware["Middleware Pipeline"]
        
        subgraph API["API Layer"]
            GraphQLServer["GraphQL Server<br/>modules/graphql"]
            RESTEndpoints["REST APIs<br/>modules/*/api"]
        end
        
        subgraph Modules["Core Modules"]
            Base["base"]
            Auth["auth"]
            GraphQLModule["graphql"]
            Catalog["catalog"]
            Checkout["checkout"]
            OMS["oms"]
            Customer["customer"]
            CMS["cms"]
            Promotion["promotion"]
            Tax["tax"]
        end
        
        subgraph Services["Data Services"]
            QB["@evershop/postgres-query-builder"]
            EventEmitter["lib/event/emitter"]
            EventManager["lib/event/event-manager"]
        end
    end
    
    DB[("PostgreSQL<br/>Database")]
    EventTable[("event table")]
    
    Browser <-->|"HTTP/GraphQL"| Router
    AdminUI <-->|"HTTP/GraphQL"| Router
    Router --> Middleware
    Middleware --> GraphQLServer
    Middleware --> RESTEndpoints
    GraphQLServer --> Modules
    RESTEndpoints --> Modules
    Modules --> QB
    Modules --> EventEmitter
    QB --> DB
    EventEmitter --> EventTable
    EventManager -.->|"Poll & Process"| EventTable
```

Sources: 
- [packages/evershop/package.json:1-247]()
- [packages/evershop/src/lib/router/index.js:1-100]()
- [packages/evershop/src/lib/event/emitter.js:1-11]()
- [packages/evershop/src/lib/event/event-manager.js:1-113]()

## Module System Architecture

EverShop is built with a modular architecture where functionality is organized into discrete modules located in `packages/evershop/src/modules/`. Each module encapsulates a specific business domain. The following modules are the core of the platform:

| Module | Path | Primary Responsibility |
|--------|------|------------------------|
| `base` | `src/modules/base` | Foundation services (routing, middleware, configuration) |
| `auth` | `src/modules/auth` | Authentication and session management |
| `graphql` | `src/modules/graphql` | Unified GraphQL API layer |
| `catalog` | `src/modules/catalog` | Products, categories, collections, attributes |
| `checkout` | `src/modules/checkout` | Shopping cart, cart items, checkout flow |
| `oms` | `src/modules/oms` | Order management, shipments, fulfillment |
| `customer` | `src/modules/customer` | Customer accounts, addresses |
| `promotion` | `src/modules/promotion` | Coupons, discounts, promotions |
| `tax` | `src/modules/tax` | Tax calculation |
| `cms` | `src/modules/cms` | Content management, pages, widgets |

**Module Dependencies and Data Flow**

```mermaid
flowchart LR
    Base["base<br/>(Foundation)"] --> Auth["auth"]
    Base --> GraphQL["graphql<br/>(API Layer)"]
    Base --> Catalog["catalog"]
    Base --> Checkout["checkout"]
    Base --> CMS["cms"]
    
    GraphQL --> Catalog
    GraphQL --> Checkout
    GraphQL --> OMS["oms"]
    GraphQL --> Customer["customer"]
    GraphQL --> CMS
    
    Catalog --> Checkout
    Customer --> Checkout
    Customer --> OMS
    
    Checkout --> Promotion["promotion"]
    Checkout --> Tax["tax"]
    Checkout --> OMS
    Checkout --> PaymentGateways["Payment<br/>Gateways"]
    
    subgraph Extensions["Extension Modules"]
        Stripe["stripe"]
        PayPal["paypal"]
        COD["cod"]
    end
    
    PaymentGateways --> Stripe
    PaymentGateways --> PayPal
    PaymentGateways --> COD
```

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:1-240]()
- [packages/evershop/src/modules/catalog/bootstrap.js:1-158]()

### Module Structure

Each module follows a consistent directory structure:

1. **bootstrap.js** - Entry point that registers configuration schemas, hooks, processors, and widgets
2. **pages/** - UI components organized by area (admin/frontStore/storeFront) and route
3. **graphql/** - GraphQL schema definitions (`.graphql`) and resolvers (`.resolvers.js`)
4. **services/** - Business logic services and helper functions
5. **api/** - REST API endpoint handlers
6. **migration/** - Database migration scripts
7. **subscribers/** - Event subscriber functions

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:1-240]()
- [packages/evershop/src/modules/catalog/bootstrap.js:1-158]()

## Request Processing Flow

The following diagram illustrates how a request flows through the EverShop system:

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant Server as "Express Server"
    participant Router as "Router"
    participant Middleware as "Middleware Pipeline"
    participant GraphQL as "GraphQL Layer"
    participant ModuleServices as "Module Services"
    participant DB as "PostgreSQL Database"
    
    Client->>Server: HTTP Request
    Server->>Router: Route Request
    Router->>Middleware: Process Through Middleware
    
    Note over Middleware: Middleware examples:<br/>publicStatic<br/>bodyParser<br/>sessionMiddleware

    alt GraphQL Request
        Middleware->>GraphQL: Parse and Execute Query
        GraphQL->>ModuleServices: Call Resolvers
        ModuleServices->>DB: Query Data
        DB->>ModuleServices: Return Data
        ModuleServices->>GraphQL: Return Results
        GraphQL->>Middleware: Return Response
    else REST API Request
        Middleware->>ModuleServices: Process Request
        ModuleServices->>DB: Query/Update Data
        DB->>ModuleServices: Return Data
        ModuleServices->>Middleware: Return Response
    end
    
    Middleware->>Client: Send Response
```

Sources:
- [packages/evershop/bin/lib/addDefaultMiddlewareFuncs.js:38-341]()
- [packages/evershop/src/modules/graphql/pages/global/[bodyParser]buildQuery[graphql].js:1-352]()

## Middleware System

EverShop implements a sophisticated middleware system that processes HTTP requests in a pipeline. Middleware functions are named using a special convention that indicates their execution order.

```mermaid
flowchart TD
    Request["HTTP Request"] --> MW1["publicStatic Middleware"]
    MW1 --> MW2["themePublicStatic Middleware"]
    MW2 --> MW3["Cookie Parser"]
    MW3 --> MW4["Session Middleware"]
    MW4 --> MW5["Body Parser"]
    MW5 --> MW6["[bodyParser]buildQuery[graphql]"]
    MW6 --> MW7["Route-specific Middleware"]
    MW7 --> MW8["[response]errorHandler"]
    MW8 --> Response["HTTP Response"]
    
    subgraph "Middleware Execution Flow"
        MW1
        MW2
        MW3
        MW4
        MW5
        MW6
        MW7
        MW8
    end
```

Middleware functions in EverShop can be either synchronous or asynchronous and are wrapped by helper functions to ensure consistent execution:

- **Synchronous middleware** - Wrapped by `syncMiddlewareWrapper` function
- **Asynchronous middleware** - Wrapped by `asyncMiddlewareWrapper` function

The naming convention `[before]name[after]` indicates that a middleware executes after `before` and before `after`.

Sources:
- [packages/evershop/bin/lib/addDefaultMiddlewareFuncs.js:64-340]()
- [packages/evershop/src/lib/middleware/sync.js:1-42]()
- [packages/evershop/src/lib/middleware/async.js:1-43]()

## Event System

EverShop employs an event-driven architecture to handle asynchronous processes and allow for loose coupling between components. Events are stored in the database, which ensures reliability even if the server is restarted.

```mermaid
flowchart LR
    subgraph "Event Publishing"
        EmitEvent["emit() Function"] --> InsertEvent["Insert to DB"]
        InsertEvent --> EventTable["event Table in PostgreSQL"]
    end
    
    subgraph "Event Loading and Processing"
        EventManager["Event Manager"] --> LoadEvents["Load Pending Events"]
        LoadEvents --> EventTable
        LoadEvents --> EventQueue["In-Memory Event Queue"]
        EventQueue --> ProcessEvent["Process Each Event"]
        ProcessEvent --> FindSubscribers["Find Matching Subscribers"]
        FindSubscribers --> ExecuteSubscribers["Execute Subscriber Functions"]
        ExecuteSubscribers --> MarkComplete["Mark Event as Done"]
        MarkComplete --> CleanupEvents["Remove Completed Events"]
    end
```

Key components of the event system:

1. **Event Table** - Stores events in PostgreSQL with name, data payload, and status
2. **Event Manager** - Loads and processes events at regular intervals
3. **Event Subscribers** - Functions that are registered to respond to specific events
4. **Event Emission** - Functions that publish events to the event table

Sources:
- [packages/evershop/src/lib/event/event-manager.js:1-113]()
- [packages/evershop/src/lib/event/emitter.js:1-11]()
- [packages/evershop/src/lib/event/loadSubscribers.js:1-54]()
- [packages/evershop/src/lib/event/callSubscibers.js:1-22]()
- [packages/evershop/src/modules/base/migration/Version-1.0.1.js:1-16]()

## GraphQL API System

EverShop uses GraphQL as its primary API layer, providing a flexible and efficient way for the frontend to request data.

```mermaid
flowchart TD
    subgraph "GraphQL Request Flow"
        Query["GraphQL Query"] --> BuildQuery["buildQuery Middleware"]
        BuildQuery --> ParseQuery["Parse Query"]
        ParseQuery --> ProcessContextValues["Process Context Values"]
        ProcessContextValues --> ExecuteQuery["Execute GraphQL Query"]
        ExecuteQuery --> ResolverFunctions["Call Resolver Functions"]
        ResolverFunctions --> QueryBuilder["Query Builder"]
        QueryBuilder --> Database["PostgreSQL"]
        Database --> Response["GraphQL Response"]
    end
    
    subgraph "GraphQL Schema Components"
        TypeDefinitions["Type Definitions (.graphql files)"]
        Resolvers["Resolver Functions (.resolvers.js files)"]
        TypeDefinitions --- Resolvers
    end
```

GraphQL implementation details:

1. Each module defines its own GraphQL types in `.graphql` files
2. Resolvers are defined in corresponding `.resolvers.js` files
3. The `[bodyParser]buildQuery[graphql].js` middleware processes GraphQL queries
4. Context values can be injected into queries using `getContextValue` function
5. Widget-specific data can be loaded using `getWidgetSetting` function

Sources:
- [packages/evershop/src/modules/graphql/pages/global/[bodyParser]buildQuery[graphql].js:1-352]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:1-105]()
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.graphql:1-91]()
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:1-142]()

## Widget System

EverShop implements a widget system managed by the `WidgetManager` class that allows for flexible content management and UI customization. Widgets are modular UI components that can be placed in different areas (zones) of the site.

**Widget System Architecture**

```mermaid
flowchart TD
    subgraph Registration["Widget Registration (Bootstrap Phase)"]
        Bootstrap["Module bootstrap.js"] --> RegisterWidget["registerWidget()"]
        RegisterWidget --> WidgetManager["WidgetManager<br/>(lib/widget/widgetManager.ts)"]
    end
    
    subgraph Storage["Widget Storage"]
        WidgetManager --> WidgetMap["Internal Map<br/>widgets: Map<string, Widget>"]
        Database[("widget table<br/>in PostgreSQL")] -.->|"Widget instances"| LoadInstances["loadWidgetInstances()"]
    end
    
    subgraph Retrieval["Widget Retrieval"]
        GetEnabled["getEnabledWidgets()"] --> WidgetManager
        LoadInstances --> WidgetInstances["Widget Instances<br/>(with settings)"]
    end
    
    subgraph Rendering["Widget Rendering"]
        WidgetInstances --> Area["Area Component<br/>(Dynamic Loading)"]
        Area --> Display["Render Widget<br/>Components"]
    end
```

Sources:
- [packages/evershop/src/lib/widget/widgetManager.ts:1-384]()
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:1-50]()

### Widget Manager API

The `WidgetManager` class provides methods for widget lifecycle management:

| Method | Purpose | When to Use |
|--------|---------|-------------|
| `registerWidget(widget)` | Register a new widget type | During module bootstrap |
| `updateWidget(type, updates)` | Update existing widget properties | Extension overriding core widgets |
| `removeWidget(type)` | Remove a widget type | Disabling widgets |
| `getWidget(type)` | Retrieve a specific widget | Querying widget details |
| `getAllWidgets()` | Get all registered widgets | Build/compile time (freezes manager) |
| `getEnabledWidgets()` | Get only enabled widgets | Runtime widget loading |

**Important**: The `WidgetManager` becomes frozen (read-only) after calling `getAllWidgets()` or `getEnabledWidgets()`. All widget registration must occur during the bootstrap phase.

Sources:
- [packages/evershop/src/lib/widget/widgetManager.ts:66-384]()

### Widget Registration Example

Widgets are registered in module bootstrap files using `registerWidget()`:

```javascript
// In cms/bootstrap.js
registerWidget({
  type: 'text_block',
  name: 'Text block',
  description: 'Add rich text content',
  settingComponent: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlockSetting.js'),
  component: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlock.js'),
  defaultSettings: { className: 'page-width' },
  enabled: true
});
```

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:157-173]()
- [packages/evershop/src/modules/catalog/bootstrap.js:139-157]()

### Built-in Widget Types

| Widget Type | Module | Purpose |
|-------------|--------|---------|
| `text_block` | cms | Rich text content blocks |
| `basic_menu` | cms | Navigation menus |
| `banner` | cms | Image banners with call-to-action |
| `simple_slider` | cms | Image carousels/slideshows |
| `collection_products` | catalog | Product listings from collections |

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:157-215]()
- [packages/evershop/src/modules/catalog/bootstrap.js:139-157]()

## Build System and Compilation Pipeline

EverShop uses a multi-tool build pipeline that handles TypeScript compilation and client-side bundling. The build process is managed through npm scripts defined in `package.json`.

| Build Tool | Purpose | Configuration |
|------------|---------|---------------|
| TypeScript Compiler (`tsc`) | Type checking and declaration file generation | `tsconfig.json` |
| SWC (`@swc/core`) | Fast TypeScript/JavaScript compilation | `.swcrc` |
| Webpack | Client-side code bundling and optimization | Webpack config in source |
| Tailwind CSS | CSS framework compilation | `tailwind.config.js` |

**Build and Compilation Flow**

```mermaid
flowchart TD
    subgraph Source["Source Code"]
        TS["TypeScript Files<br/>src/**/*.ts"]
        TSX["React Components<br/>src/**/*.tsx"]
        Assets["Assets<br/>*.graphql, *.scss, *.json"]
    end
    
    subgraph Compilation["Compilation Tools"]
        TSC["tsc<br/>(Type Checking)"]
        SWC["@swc/core<br/>(Fast Compilation)"]
        Webpack["Webpack<br/>(Client Bundling)"]
    end
    
    subgraph Output["Build Output"]
        Dist["dist/<br/>Compiled JS + Types"]
        ClientBundles["Client Bundles:<br/>admin-vendor.js<br/>frontstore-vendor.js<br/>route-*.js"]
    end
    
    subgraph Runtime["Runtime Modes"]
        Dev["Development<br/>(webpack-dev-middleware)"]
        Prod["Production<br/>(Static bundles)"]
    end
    
    TS --> TSC
    TS --> SWC
    TSX --> SWC
    TSX --> Webpack
    Assets --> Webpack
    
    TSC --> Dist
    SWC --> Dist
    Webpack --> ClientBundles
    
    Dist --> Dev
    Dist --> Prod
    ClientBundles --> Dev
    ClientBundles --> Prod
```

Sources:
- [packages/evershop/package.json:108-116]()
- [package.json:10-25]()

### GraphQL Query Extraction

The build system includes a GraphQL query extraction mechanism that processes React components to extract and optimize GraphQL queries at build time.

**GraphQL Processing Pipeline**

```mermaid
flowchart LR
    Component["React Component<br/>with query export"] --> Parse["parseGraphqlByFile"]
    Parse --> Extract["Extract:<br/>- query<br/>- fragments<br/>- variables"]
    Extract --> Transform["Transform:<br/>- Alias generation<br/>- Variable renaming<br/>- Fragment merging"]
    Transform --> Generate["Generate<br/>Query Files"]
    Generate --> Bundle["Include in<br/>Webpack Bundle"]
```

Key functions involved:
- `parseGraphqlByFile()` - Parses GraphQL queries, fragments, and variables from component files
- `getContextValue()` - Injects context values into queries at build time
- `getWidgetSetting()` - Injects widget-specific settings into queries

Sources:
- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:1-224]()

### Build Commands

```bash
# Compile TypeScript to JavaScript
npm run compile          # Uses SWC for fast compilation
npm run compile:tsc      # Uses TypeScript compiler with type checking

# Development mode with hot reloading
npm run dev

# Production build
npm run build

# Start production server
npm run start
```

Sources:
- [package.json:10-25]()
- [packages/evershop/package.json:108-116]()

## Error Handling

EverShop implements a centralized error handling system that processes errors consistently across both API and UI requests.

```mermaid
flowchart TD
    Error["Error Occurs"] --> ErrorMiddleware["Error Handler Middleware"]
    
    ErrorMiddleware --> IsAPI{"Is API Request?"}
    
    IsAPI -- Yes --> APIResponse["Send JSON Error Response"]
    IsAPI -- No --> UIResponse["Send HTML Error Response"]
    
    subgraph "Error Handler Components"
        GlobalErrorHandler["Base Module Error Handler"]
        APIErrorHandler["API Error Handler"]
        LoggingSystem["Logging System"]
    end
    
    ErrorMiddleware --> LoggingSystem
```

The error handling system features:

1. **Middleware-based error handling** - Catches errors from any middleware
2. **Content-type specific responses** - Returns appropriate error formats
3. **Centralized logging** - Logs all errors with winston logger
4. **Error state tracking** - Prevents multiple error handlers from executing

Sources:
- [packages/evershop/src/modules/base/pages/global/[response]errorHandler.js:1-35]()
- [packages/evershop/src/modules/base/api/global/[apiResponse]apiErrorHandler.js:1-38]()
- [packages/evershop/src/lib/log/logger.js:1-158]()

## Database Schema and Relationships

EverShop uses PostgreSQL as its database with a well-defined schema that represents the e-commerce domain model.

```mermaid
erDiagram
    PRODUCT ||--o{ PRODUCT_ATTRIBUTE : has
    PRODUCT ||--o{ PRODUCT_IMAGE : has
    PRODUCT ||--o{ VARIANT : has
    PRODUCT }o--|| CATEGORY : belongs_to
    PRODUCT }o--o{ COLLECTION : belongs_to
    
    CATEGORY ||--o{ CATEGORY : has_children
    
    CART ||--o{ CART_ITEM : contains
    CART_ITEM }o--|| PRODUCT : references
    
    ORDER ||--o{ ORDER_ITEM : contains
    ORDER ||--o{ ORDER_ACTIVITY : logs
    ORDER ||--|| PAYMENT_STATUS : has
    ORDER ||--|| SHIPMENT_STATUS : has
    ORDER ||--|| ORDER_STATUS : has
    
    CUSTOMER ||--o{ ORDER : places
    CUSTOMER ||--o{ CUSTOMER_ADDRESS : has
    
    CMS_PAGE ||--o{ WIDGET : displays
    
    EVENT ||--o{ EVENT_SUBSCRIBER : processed_by
```

Key tables in the database schema:

| Entity | Purpose | Key Fields |
|--------|---------|------------|
| Product | Stores product information | sku, price, status, type |
| Category | Organizes products | name, description, status |
| Collection | Groups products for promotions | name, description |
| Cart | Represents shopping cart | customer_id, items, status |
| Order | Stores customer orders | order_number, status, total |
| Customer | Stores customer information | email, name, status |
| Widget | UI components for CMS | type, area, settings |
| Event | Asynchronous events | name, data, status |

Sources:
- [packages/evershop/src/modules/catalog/migration/Version-1.0.4.js:1-211]()

## Extension and Plugin System

EverShop supports extensions that add new functionality without modifying core code. Extensions are separate packages in the `extensions/` directory that integrate through a registry-based plugin system.

**Extension Integration Architecture**

```mermaid
flowchart TD
    subgraph Bootstrap["Bootstrap Phase"]
        AppStart["Application Start"] --> LoadModules["Load Core Modules"]
        LoadModules --> LoadExt["Load Enabled Extensions<br/>(from config)"]
    end
    
    subgraph Registries["Registry System"]
        ProcessorReg["Processor Registry<br/>addProcessor/getValue"]
        HookReg["Hook Registry<br/>hookBefore/hookAfter"]
        WidgetReg["Widget Registry<br/>registerWidget"]
        PaymentReg["Payment Method Registry<br/>registerPaymentMethod"]
    end
    
    subgraph ExtensionPoints["Extension Points"]
        ConfigSchema["Configuration Schema<br/>Extensions"]
        CollectionFilters["Collection Filters<br/>Custom Queries"]
        CartFields["Cart Fields<br/>Custom Calculations"]
        GraphQLTypes["GraphQL Type<br/>Extensions"]
    end
    
    LoadExt --> ProcessorReg
    LoadExt --> HookReg
    LoadExt --> WidgetReg
    LoadExt --> PaymentReg
    
    ProcessorReg --> ConfigSchema
    ProcessorReg --> CollectionFilters
    ProcessorReg --> CartFields
    ProcessorReg --> GraphQLTypes
    
    HookReg --> CartFields
```

Sources:
- [packages/evershop/src/lib/util/registry.js:1-150]()
- [packages/evershop/src/modules/cms/bootstrap.js:1-240]()
- [packages/evershop/src/modules/catalog/bootstrap.js:1-158]()

### Available Extensions

Sample extensions included in the repository:

| Extension | Purpose | Key Integration |
|-----------|---------|-----------------|
| `stripe` | Stripe payment gateway | Payment method registry, webhooks |
| `paypal` | PayPal payment gateway | Payment method registry, webhooks |
| `cod` | Cash on delivery payment | Payment method registry |
| `s3_file_storage` | AWS S3 file storage | File storage configuration |
| `azure_file_storage` | Azure Blob storage | File storage configuration |
| `sendgrid` | Email via SendGrid | Email service provider |

Sources:
- [package.json:6-8]()

### Extension Capabilities

Extensions can:

1. **Register configuration schemas** using `addProcessor('configurationSchema', ...)`
2. **Add GraphQL types and resolvers** by defining `.graphql` and `.resolvers.js` files
3. **Register widgets** using `registerWidget()`
4. **Hook into cart operations** using `hookBefore()` and `hookAfter()` on cart methods
5. **Subscribe to events** by defining subscriber functions
6. **Add custom fields to cart/items** using processors
7. **Register payment methods** using payment method registry
8. **Extend collection filters** for custom product queries

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:12-133]()
- [packages/evershop/src/modules/catalog/bootstrap.js:16-17]()

## Summary

EverShop's architecture follows modern web development principles with a clear separation of concerns, modular design, and extension capabilities. The key architectural components - middleware system, GraphQL API, event system, widget system, and build system - work together to create a flexible and maintainable e-commerce platform.

The platform uses React for the frontend, Express for the backend, GraphQL for API communication, and PostgreSQL for data storage. This combination provides a solid foundation for building scalable e-commerce applications.

---


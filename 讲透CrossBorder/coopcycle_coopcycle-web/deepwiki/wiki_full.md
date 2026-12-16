# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.dist](.env.dist)
- [.eslintrc.js](.eslintrc.js)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/css/circle.css](assets/css/circle.css)
- [assets/css/styles.scss](assets/css/styles.scss)
- [assets/pattern.svg](assets/pattern.svg)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [docker-compose.yml](docker-compose.yml)
- [docker/nginx/conf.d/default.conf](docker/nginx/conf.d/default.conf)
- [docker/nginx_test/conf.d/default.conf](docker/nginx_test/conf.d/default.conf)
- [docker/osrm/Dockerfile](docker/osrm/Dockerfile)
- [docker/osrm/start.sh](docker/osrm/start.sh)
- [docker/php/Dockerfile](docker/php/Dockerfile)
- [docker/php/enable-xdebug.sh](docker/php/enable-xdebug.sh)
- [docker/php/install-composer.sh](docker/php/install-composer.sh)
- [docker/php/start.sh](docker/php/start.sh)
- [docker/php_worker/Dockerfile](docker/php_worker/Dockerfile)
- [docker/webpack/Dockerfile](docker/webpack/Dockerfile)
- [docker/webpack/start.sh](docker/webpack/start.sh)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [web/.well-known/apple-app-site-association](web/.well-known/apple-app-site-association)
- [web/.well-known/assetlinks.json](web/.well-known/assetlinks.json)
- [webpack.config.js](webpack.config.js)

</details>



This page provides a comprehensive introduction to the CoopCycle platform, a self-hosted cooperative food delivery solution. Here you will find information about the platform's purpose, architecture, and core components. For detailed information about specific subsystems, please refer to the corresponding pages listed in the sections below.

## What is CoopCycle?

CoopCycle is a web-based platform designed to enable food delivery cooperatives to manage their operations. Unlike proprietary platforms like Deliveroo or UberEats, CoopCycle is reserved for cooperative organizations, allowing delivery workers to own and manage the platform they use. The platform provides a complete solution for managing restaurants, orders, deliveries, and payments.

The main functionalities include:
- Restaurant management with menu creation and order processing
- Customer-facing ordering system with payment processing
- Delivery management and real-time task assignment for couriers
- Admin dashboard for cooperative management

Sources: [README.md:1-16](), [composer.json:1-7]()

## System Architecture Overview

CoopCycle follows a modern web application architecture with a clear separation between backend and frontend components. The backend is built on the Symfony PHP framework with API Platform for the REST API, while the frontend uses React and Redux for state management.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        cust["Customer Website/App"]
        rest["Restaurant Dashboard"]
        courier["Courier Interface"]
        admin["Admin Dashboard"]
    end
    
    subgraph "Application Layer"
        symfony["Symfony Framework"]
        apiPlatform["API Platform"]
        react["React Components"]
        redux["Redux State"]
    end
    
    subgraph "Domain Layer"
        restaurant["Restaurant Management"]
        order["Order Management"]
        delivery["Delivery Management"]
        user["User Management"]
        payment["Payment Processing"]
    end
    
    subgraph "Infrastructure"
        doctrine["Doctrine ORM"]
        postgres["PostgreSQL"]
        redis["Redis Cache"]
        osrm["OSRM Routing"]
        s3["MinIO/S3 Storage"]
        typesense["Typesense Search"]
    end
    
    cust --> apiPlatform
    rest --> apiPlatform
    courier --> apiPlatform
    admin --> apiPlatform
    
    apiPlatform --> symfony
    symfony --> domain
    
    domain --> restaurant
    domain --> order
    domain --> delivery
    domain --> user
    domain --> payment
    
    symfony --> doctrine
    symfony --> redis
    delivery --> osrm
    doctrine --> postgres
    symfony --> s3
    symfony --> typesense
```

Sources: [docker-compose.yml:1-342](), [composer.json:34-177](), [package.json:1-183]()

## Technology Stack

CoopCycle uses a modern technology stack that includes:

| Layer | Technology | Purpose |
|-------|------------|---------|
| Backend | Symfony 5.4 | PHP framework for the server-side application |
| API | API Platform | REST API framework built on top of Symfony |
| Database | PostgreSQL with PostGIS | Relational database with geospatial capabilities |
| Frontend | React 18 + Redux | JavaScript library for building user interfaces |
| Cache/Queue | Redis | In-memory data structure store for caching and messaging |
| Search | Typesense | Fast, typo-tolerant search engine |
| Routing | OSRM | Open Source Routing Machine for delivery path optimization |
| Storage | MinIO/S3 | Object storage for images and other files |
| Realtime | Centrifugo | Real-time messaging server for notifications |
| Analytics | Cube.js | Analytics API for business intelligence |

Sources: [docker-compose.yml:1-342](), [composer.json:34-177](), [package.json:20-182]()

## Development Environment

The project uses Docker for containerization, making it easy to set up a development environment. The main containers include:

```mermaid
flowchart LR
    subgraph "Development Environment"
        php["PHP 8.3 Container"]
        webpack["Webpack Dev Server"]
        nginx["Nginx Web Server"]
        postgres["PostgreSQL"]
        redis["Redis"]
        osrm["OSRM Routing"]
        minio["MinIO Storage"]
        typesense["Typesense Search"]
        centrifugo["Centrifugo"]
    end
    
    developer(["Developer"]) --> webpack
    developer --> nginx
    
    nginx --> php
    webpack --> php
    php --> postgres
    php --> redis
    php --> osrm
    php --> minio
    php --> typesense
    php --> centrifugo
```

Sources: [docker-compose.yml:1-342](), [Makefile:1-132](), [docker/php/Dockerfile:1-112](), [docker/webpack/Dockerfile:1-16]()

## Core Domain Model

The CoopCycle platform is built around several core domain entities that represent the business model:

```mermaid
classDiagram
    class User {
        +email
        +password
        +roles[]
        +addresses[]
    }
    
    class Customer {
        +orders[]
    }
    
    class LocalBusiness {
        +name
        +description
        +address
        +enabled
    }
    
    class Restaurant {
        +menu
        +openingHours
        +fulfillmentMethods
        +deliveryPerimeter
    }
    
    class Store {
        +pricingRuleSet
        +packageSet
        +timeSlots
    }
    
    class Order {
        +number
        +items[]
        +customer
        +restaurant
        +state
        +total
        +shippingAddress
    }
    
    class Delivery {
        +tasks[]
        +order
        +price
    }
    
    class Task {
        +type: PICKUP|DROPOFF
        +status: TODO|DOING|DONE|FAILED
        +address
        +doneAfter
        +doneBefore
        +assignedTo
    }
    
    User <|-- Customer
    User <|-- Courier
    
    LocalBusiness <|-- Restaurant
    LocalBusiness <|-- Store
    
    Customer "1" -- "*" Order
    Restaurant "1" -- "*" Order
    Order "1" -- "0..1" Delivery
    Delivery "1" -- "*" Task
    Task "*" -- "0..1" Courier: assignedTo
```

Sources: [composer.json:72-157]()

## Main User Flows

The platform supports four main user roles, each with its own specific flows:

```mermaid
flowchart TD
    subgraph "Customer Flow"
        browse["Browse Restaurants"]
        menu["View Menu"]
        cart["Add to Cart"]
        checkout["Checkout"]
        payment["Payment"]
        track["Track Order"]
    end
    
    subgraph "Restaurant Flow"
        viewOrders["View Orders"]
        accept["Accept/Refuse"]
        prepare["Prepare Order"]
        ready["Mark Ready"]
    end
    
    subgraph "Courier Flow"
        viewTasks["View Tasks"]
        pickup["Pick Up"]
        dropoff["Drop Off"]
        complete["Complete Task"]
    end
    
    subgraph "Admin Flow"
        dispatch["Dispatch"]
        manageUsers["Manage Users"]
        manageRestaurants["Manage Restaurants"]
        reports["View Reports"]
        settings["Configure Settings"]
    end
    
    browse --> menu
    menu --> cart
    cart --> checkout
    checkout --> payment
    payment --> track
    
    viewOrders --> accept
    accept --> prepare
    prepare --> ready
    
    viewTasks --> pickup
    pickup --> dropoff
    dropoff --> complete
    
    ready -.-> viewTasks
    complete -.-> track
```

Sources: [webpack.config.js:20-79]()

## Backend Architecture

The backend is built on Symfony 5.4 and follows a layered architecture pattern:

```mermaid
flowchart TD
    subgraph "API Layer"
        apiRoutes["API Routes"]
        apiControllers["Controllers"]
        apiPlatform["API Platform Resources"]
        normalizers["Serializers/Normalizers"]
    end
    
    subgraph "Business Logic"
        services["Services"]
        repositories["Repositories"]
        entities["Entities"]
        commands["Commands"]
        queries["Queries"]
        eventSubscribers["Event Subscribers"]
    end
    
    subgraph "Data Access"
        doctrine["Doctrine ORM"]
        redis["Redis Cache"]
        typesense["Typesense Search"]
    end
    
    apiRoutes --> apiControllers
    apiRoutes --> apiPlatform
    apiControllers --> services
    apiPlatform --> normalizers
    normalizers --> entities
    services --> repositories
    services --> commands
    services --> queries
    repositories --> doctrine
    doctrine --> postgres[(PostgreSQL)]
    commands --> eventSubscribers
    services --> redis
    services --> typesense
```

Sources: [composer.json:34-177]()

## Frontend Architecture

The frontend is built with React and uses Redux for state management:

```mermaid
flowchart TD
    subgraph "UI Components"
        pages["Page Components"]
        admin["Admin Dashboard"]
        forms["Form Components"]
        mapViews["Map Components"]
        lists["List Components"]
    end
    
    subgraph "State Management"
        redux["Redux Store"]
        actions["Actions"]
        reducers["Reducers"]
        selectors["Selectors"]
        apiSlice["API/Query Slices"]
    end
    
    subgraph "API Communication"
        axios["Axios HTTP Client"]
        apiPlatform["API Platform"]
    end
    
    pages --> forms
    pages --> mapViews
    pages --> lists
    admin --> redux
    
    forms --> redux
    redux --> actions
    actions --> axios
    axios --> apiPlatform
    apiPlatform --> redux
    redux --> reducers
    reducers --> selectors
    selectors --> pages
```

Sources: [package.json:34-182](), [webpack.config.js:20-79]()

## Deployment Architecture

In production, CoopCycle is deployed using Docker containers with the following infrastructure:

```mermaid
flowchart TD
    subgraph "Production Infrastructure"
        webServer["Nginx Web Server"]
        phpFpm["PHP-FPM"]
        database["PostgreSQL"]
        cache["Redis"]
        queue["Message Queue"]
        search["Typesense"]
        objectStorage["MinIO/S3"]
        routing["OSRM"]
        realtime["Centrifugo"]
    end
    
    webServer --> phpFpm
    phpFpm --> database
    phpFpm --> cache
    phpFpm --> queue
    phpFpm --> search
    phpFpm --> objectStorage
    phpFpm --> routing
    phpFpm --> realtime
```

Sources: [docker-compose.yml:1-342](), [.github/workflows/build.yml:1-59]()

## Getting Started

For developers looking to set up and contribute to the CoopCycle platform, please see the [Development Guide](#4) for detailed instructions on local setup, development workflow, and contribution guidelines.

For information on the core functionalities of the platform, refer to the [Core Features](#3) section, which provides details on order management, delivery systems, restaurant management, and more.

Sources: [README.md:17-297](), [Makefile:1-132]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.dist](.env.dist)
- [.eslintrc.js](.eslintrc.js)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/css/circle.css](assets/css/circle.css)
- [assets/css/styles.scss](assets/css/styles.scss)
- [assets/pattern.svg](assets/pattern.svg)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [docker-compose.yml](docker-compose.yml)
- [docker/nginx/conf.d/default.conf](docker/nginx/conf.d/default.conf)
- [docker/nginx_test/conf.d/default.conf](docker/nginx_test/conf.d/default.conf)
- [docker/osrm/Dockerfile](docker/osrm/Dockerfile)
- [docker/osrm/start.sh](docker/osrm/start.sh)
- [docker/php/Dockerfile](docker/php/Dockerfile)
- [docker/php/enable-xdebug.sh](docker/php/enable-xdebug.sh)
- [docker/php/install-composer.sh](docker/php/install-composer.sh)
- [docker/php/start.sh](docker/php/start.sh)
- [docker/php_worker/Dockerfile](docker/php_worker/Dockerfile)
- [docker/webpack/Dockerfile](docker/webpack/Dockerfile)
- [docker/webpack/start.sh](docker/webpack/start.sh)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [web/.well-known/apple-app-site-association](web/.well-known/apple-app-site-association)
- [web/.well-known/assetlinks.json](web/.well-known/assetlinks.json)
- [webpack.config.js](webpack.config.js)

</details>



This page provides an overview of the CoopCycle platform's system architecture, explaining the technology stack, main components, and how they interact with each other. For specific details about backend implementation, see [Backend Architecture](#2.1), and for frontend details, see [Frontend Architecture](#2.2).

## Overview

CoopCycle is a platform for cooperative food delivery services built using a modern technology stack. The application follows a client-server architecture with a Symfony backend providing a RESTful API consumed by a React frontend. The system includes several specialized services for routing, real-time communication, search, and data storage.

```mermaid
flowchart TD
    subgraph "Client Side"
        WebApp["Web Application\n(React/Redux)"]
        MobileApp["Mobile Application\n(React Native)"]
    end

    subgraph "Server Side"
        API["API Layer\n(API Platform)"]
        Core["Core Application\n(Symfony)"]
        
        subgraph "Business Logic"
            OrderMgmt["Order Management"]
            DeliveryMgmt["Delivery & Task Management"]
            RestaurantMgmt["Restaurant Management"]
            UserMgmt["User Management"]
            PaymentMgmt["Payment Processing"]
        end
        
        Core --> Business Logic
    end
    
    subgraph "Infrastructure"
        Postgres["PostgreSQL + PostGIS"]
        Redis["Redis\n(Cache & Queue)"]
        OSRM["OSRM\n(Routing Engine)"]
        MinIO["MinIO/S3\n(Object Storage)"]
        Typesense["Typesense\n(Search)"]
        Centrifugo["Centrifugo\n(Real-time)"]
    end
    
    WebApp <--> API
    MobileApp <--> API
    API <--> Core
    Core <--> Postgres
    Core <--> Redis
    DeliveryMgmt <--> OSRM
    Core <--> MinIO
    Core <--> Typesense
    Core <--> Centrifugo
```

Sources: 
- [docker-compose.yml:1-343]()
- [composer.json:1-284]()
- [package.json:1-184]()

## Technology Stack

CoopCycle employs a diverse technology stack to deliver its functionality:

| Layer | Technologies |
|-------|--------------|
| Backend | Symfony, API Platform, Doctrine ORM, Sylius components |
| Frontend | React, Redux, Webpack |
| Database | PostgreSQL, PostGIS extension |
| Caching & Queue | Redis |
| Search | Typesense |
| Routing | OSRM (Open Source Routing Machine) |
| Storage | MinIO/S3 |
| Real-time Communication | Centrifugo |
| Containerization | Docker, Docker Compose |

Sources:
- [composer.json:34-178]()
- [package.json:21-182]()
- [docker-compose.yml:1-343]()

## Backend Architecture

The backend is built on Symfony, a PHP framework that provides a structured and component-based approach to application development.

```mermaid
flowchart TD
    subgraph "API Layer"
        ApiController["API Controllers"]
        ApiPlatform["API Platform Resources"]
        Normalizers["Serializers/Normalizers"]
    end
    
    subgraph "Domain Layer"
        Services["Services"]
        Entities["Entities"]
        Repositories["Repositories"]
        ValueObjects["Value Objects"]
        EventSystem["Event Subscribers"]
    end
    
    subgraph "Infrastructure Layer"
        Doctrine["Doctrine ORM"]
        Queue["Messenger Component"]
        Cache["Redis Cache"]
        TypesenseClient["Typesense Client"]
        S3Client["S3/MinIO Client"]
    end
    
    ApiController --> Services
    ApiPlatform --> Normalizers
    Normalizers --> Entities
    Services --> Repositories
    Services --> ValueObjects
    Repositories --> Doctrine
    Doctrine --> Postgres[(PostgreSQL)]
    Queue --> Redis[(Redis)]
    Cache --> Redis[(Redis)]
    Services --> TypesenseClient
    Services --> S3Client
    S3Client --> MinIOStorage[(MinIO/S3)]
    TypesenseClient --> TypesenseSearch[(Typesense)]
    Services --> EventSystem
```

Sources:
- [composer.json:56-76]()
- [docker/php/Dockerfile:1-113]()
- [docker-compose.yml:43-94]()

### Key Components

#### Symfony Framework

Symfony serves as the foundation of the backend, providing routing, dependency injection, and the overall MVC architecture.

#### API Platform

API Platform extends Symfony to provide a comprehensive RESTful API framework with automatic documentation, content negotiation, and hypermedia capabilities.

#### Doctrine ORM

Doctrine handles database interactions, providing an object-relational mapping layer that allows the application to work with PHP objects instead of direct SQL queries.

#### Sylius Components

CoopCycle uses several components from Sylius, an e-commerce framework built on Symfony, particularly for:
- Order management
- Payment processing
- Product management
- Taxation

Sources:
- [composer.json:79-100]()

## Frontend Architecture

The frontend is built with React and Redux, using Webpack for asset bundling and management.

```mermaid
flowchart TD
    subgraph "User Interface"
        Pages["Page Components"]
        Forms["Form Components"]
        Maps["Map Components"]
        Dashboard["Dashboard Components"]
    end
    
    subgraph "State Management"
        Redux["Redux Store"]
        Actions["Redux Actions"]
        Reducers["Redux Reducers"]
        Selectors["Selectors"]
        ReactQuery["React Query"]
    end
    
    subgraph "API Communication"
        ApiClient["API Client"]
        WebsocketClient["Centrifugo Client"]
    end
    
    Pages --> Forms
    Pages --> Maps
    Pages --> Dashboard
    Pages --> Redux
    Forms --> Actions
    Actions --> ApiClient
    ApiClient --> API[("API Endpoints")]
    WebsocketClient --> Centrifugo[("Centrifugo")]
    Redux --> Reducers
    Redux --> Selectors
    Selectors --> Pages
    ReactQuery --> ApiClient
```

Sources:
- [package.json:34-182]()
- [webpack.config.js:10-169]()

### Key Components

#### React Components

The frontend is organized into reusable React components, structured by feature:
- Restaurant management
- Order handling
- Delivery tracking
- User management
- Maps and routing

#### Redux State Management

Redux provides centralized state management with actions, reducers, and selectors to maintain application state.

#### API Communication

The frontend communicates with the backend primarily through RESTful API calls, with real-time updates handled by Centrifugo.

Sources:
- [webpack.config.js:20-77]()

## Data Flow and Request Handling

### HTTP Request Flow

```mermaid
sequenceDiagram
    participant Client as "Client (Browser/Mobile)"
    participant Nginx as "Nginx Web Server"
    participant PHP as "PHP-FPM"
    participant Controller as "Symfony Controller"
    participant Service as "Service Layer"
    participant DB as "PostgreSQL Database"
    
    Client->>Nginx: HTTP Request
    Nginx->>PHP: Forward Request
    PHP->>Controller: Process Request
    Controller->>Service: Call Service Methods
    Service->>DB: Query Data
    DB->>Service: Return Data
    Service->>Controller: Return Result
    Controller->>PHP: Generate Response
    PHP->>Nginx: Send Response
    Nginx->>Client: HTTP Response
```

Sources:
- [docker/nginx/conf.d/default.conf:1-97]()
- [docker/php/Dockerfile:1-113]()

### API Request Flow

```mermaid
sequenceDiagram
    participant Client as "Client (Browser/Mobile)"
    participant API as "API Platform"
    participant Resource as "API Resource"
    participant Normalizer as "Normalizer"
    participant Repository as "Repository"
    participant DB as "Database"
    
    Client->>API: API Request
    API->>Resource: Map to Resource
    Resource->>Normalizer: Normalize Input
    Normalizer->>Repository: Execute Operation
    Repository->>DB: Query/Update Data
    DB->>Repository: Return Data
    Repository->>Normalizer: Format Result
    Normalizer->>API: Serialize Response
    API->>Client: API Response
```

Sources:
- [composer.json:56]()

## Infrastructure Components

### Docker Containerization

The entire application is containerized using Docker, with multiple services defined in the Docker Compose configuration:

```mermaid
flowchart TD
    Nginx["nginx\n(Web Server)"]
    PHP["php\n(Application Server)"]
    PhpWorker["php_worker\n(Message Consumer)"]
    Postgres["postgres\n(PostgreSQL + PostGIS)"]
    Redis["redis\n(Cache & Queue)"]
    OSRM["osrm\n(Routing Engine)"]
    Webpack["webpack\n(Asset Builder)"]
    MinIO["minio\n(S3-compatible Storage)"]
    Typesense["typesense\n(Search Engine)"]
    Centrifugo["centrifugo\n(Real-time Server)"]
    
    Nginx --> PHP
    PHP --> Postgres
    PHP --> Redis
    PHP --> OSRM
    PHP --> MinIO
    PHP --> Typesense
    PHP --> Centrifugo
    PhpWorker --> PHP
    PhpWorker --> Redis
    Webpack --> PHP
```

Sources:
- [docker-compose.yml:1-343]()
- [docker/php/Dockerfile:1-113]()
- [docker/webpack/Dockerfile:1-16]()

### Database

PostgreSQL with PostGIS extension provides spatial data capabilities essential for:
- Geographic coordinates for restaurants and delivery addresses
- Delivery zones and perimeters
- Route optimization

### Caching and Message Queue

Redis serves dual purposes:
- Caching frequently accessed data
- Message queue for asynchronous processing (using Symfony Messenger)

### Routing Engine

OSRM (Open Source Routing Machine) calculates optimal delivery routes based on OpenStreetMap data.

Sources:
- [docker-compose.yml:34-42]()
- [docker/osrm/Dockerfile:1-16]()

### File Storage

MinIO provides S3-compatible object storage for:
- Product images
- Restaurant images
- User avatars
- Receipts
- Other media files

Sources:
- [docker-compose.yml:145-187]()

### Search Engine

Typesense powers search functionality for:
- Restaurant search
- Product search
- Address search and geocoding

Sources:
- [docker-compose.yml:259-270]()
- [.env.dist:121-126]()

### Real-time Communication

Centrifugo enables real-time updates for:
- Delivery tracking
- Order status changes
- Notifications

Sources:
- [docker-compose.yml:210-224]()
- [docker/nginx/conf.d/default.conf:1-49]()

## Domain Model

The core business entities and their relationships:

```mermaid
classDiagram
    class User {
        +roles: array
        +email: string
        +username: string
    }
    
    class LocalBusiness {
        +name: string
        +address: Address
        +enabled: boolean
    }
    
    class Restaurant {
        +menu: Menu
        +openingHours: array
        +deliveryPerimeter: Polygon
    }
    
    class Store {
        +pricingRuleSet: PricingRuleSet
        +packageSet: PackageSet
    }
    
    class Order {
        +items: Collection
        +customer: User
        +restaurant: Restaurant
        +state: string
        +total: number
    }
    
    class Delivery {
        +order: Order
        +store: Store
        +tasks: Collection
    }
    
    class Task {
        +type: string
        +status: string
        +address: Address
        +doneAfter: DateTime
        +doneBefore: DateTime
    }
    
    User <|-- Customer
    User <|-- Courier
    LocalBusiness <|-- Restaurant
    LocalBusiness <|-- Store
    Restaurant "1" --> "0..*" Order
    Order "1" --> "0..1" Delivery
    Store "1" --> "0..*" Delivery
    Delivery "1" --> "1..*" Task
    Task "0..*" --> "0..1" Courier
    Customer "1" --> "0..*" Order
```

Sources:
- Both the diagrams from the provided content and the file structure indicate this domain model approach

## Security Architecture

CoopCycle implements security at multiple levels:

1. **Authentication**: JWT (JSON Web Token) based authentication for API access
2. **Authorization**: Role-based access control for different user types (admin, restaurant owner, courier, customer)
3. **API Security**: CORS configuration, rate limiting, and input validation

Sources:
- [composer.json:60]() - Lexik JWT Authentication Bundle
- [.env.dist:144-148]() - JWT configuration

## Internationalization and Localization

The platform supports multiple languages through:
1. Translation files
2. Currency formatting
3. Date/time formatting based on locale

Sources:
- [package.json:100-101]() - i18next library 
- [webpack.config.js:83-87]() - Locale configuration

## Configuration Management

Environment variables control various aspects of the application:

| Category | Examples |
|----------|----------|
| Database | Connection settings, credentials |
| External APIs | API keys, endpoints |
| Infrastructure | Service hostnames, ports |
| Application Behavior | Features toggles, modes |

Sources:
- [.env.dist:1-206]()

## Development Workflow

The development environment is containerized with Docker Compose, providing:
1. Local development server
2. Hot reloading for frontend assets
3. Database migrations
4. Test runners

Sources:
- [Makefile:1-137]()
- [docker-compose.yml:1-343]()
- [webpack.config.js:140-163]()

## Conclusion

CoopCycle's architecture is designed to be modular, scalable, and accessible for cooperative development. The separation of concerns between backend and frontend, along with the use of industry-standard technologies, ensures maintainability and extensibility.

The platform balances the needs of multiple user types (restaurant owners, customers, couriers, administrators) with a robust technical foundation that addresses the complex requirements of a food delivery system.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.dist](.env.dist)
- [.gitignore](.gitignore)
- [app/DoctrineMigrations/Version20201020102523.php](app/DoctrineMigrations/Version20201020102523.php)
- [app/DoctrineMigrations/Version20211028144524.php](app/DoctrineMigrations/Version20211028144524.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [cube/OrderPerVendor.js](cube/OrderPerVendor.js)
- [src/Action/Restaurant/Deliveries.php](src/Action/Restaurant/Deliveries.php)
- [src/Action/Restaurant/Orders.php](src/Action/Restaurant/Orders.php)
- [src/Api/Filter/OrderStoreFilter.php](src/Api/Filter/OrderStoreFilter.php)
- [src/Controller/AdminController.php](src/Controller/AdminController.php)
- [src/Controller/DashboardController.php](src/Controller/DashboardController.php)
- [src/Controller/EmbedController.php](src/Controller/EmbedController.php)
- [src/Controller/OrderController.php](src/Controller/OrderController.php)
- [src/Controller/PublicController.php](src/Controller/PublicController.php)
- [src/Controller/RestaurantController.php](src/Controller/RestaurantController.php)
- [src/Controller/Utils/DeliveryTrait.php](src/Controller/Utils/DeliveryTrait.php)
- [src/Controller/Utils/OrderTrait.php](src/Controller/Utils/OrderTrait.php)
- [src/Controller/Utils/RestaurantTrait.php](src/Controller/Utils/RestaurantTrait.php)
- [src/Controller/Utils/StoreTrait.php](src/Controller/Utils/StoreTrait.php)
- [src/Domain/Order/Reactor/ClearSession.php](src/Domain/Order/Reactor/ClearSession.php)
- [src/Entity/Listener/OrderListener.php](src/Entity/Listener/OrderListener.php)
- [src/Entity/Sylius/Order.php](src/Entity/Sylius/Order.php)
- [src/Entity/Sylius/OrderRepository.php](src/Entity/Sylius/OrderRepository.php)
- [src/Entity/Sylius/OrderView.php](src/Entity/Sylius/OrderView.php)
- [src/EventListener/DeauthenticatedListener.php](src/EventListener/DeauthenticatedListener.php)
- [src/Form/Checkout/CheckoutAddressType.php](src/Form/Checkout/CheckoutAddressType.php)
- [src/Form/Checkout/CheckoutCustomerType.php](src/Form/Checkout/CheckoutCustomerType.php)
- [src/Form/Checkout/CheckoutPayment.php](src/Form/Checkout/CheckoutPayment.php)
- [src/Form/Checkout/CheckoutPaymentType.php](src/Form/Checkout/CheckoutPaymentType.php)
- [src/Form/Checkout/StripePayment.php](src/Form/Checkout/StripePayment.php)
- [src/Form/Order/AdhocOrderType.php](src/Form/Order/AdhocOrderType.php)
- [src/Form/StripePaymentType.php](src/Form/StripePaymentType.php)
- [src/LoopEat/LoopeatAwareInterface.php](src/LoopEat/LoopeatAwareInterface.php)
- [src/Pricing/OrderDuplicate.php](src/Pricing/OrderDuplicate.php)
- [src/Pricing/PricingManager.php](src/Pricing/PricingManager.php)
- [src/Resources/config/doctrine/Sylius.Order.orm.xml](src/Resources/config/doctrine/Sylius.Order.orm.xml)
- [src/Resources/config/routing/admin.yml](src/Resources/config/routing/admin.yml)
- [src/Sylius/Cart/RestaurantCartContext.php](src/Sylius/Cart/RestaurantCartContext.php)
- [src/Sylius/Cart/RestaurantResolver.php](src/Sylius/Cart/RestaurantResolver.php)
- [src/Sylius/Cart/SessionStorage.php](src/Sylius/Cart/SessionStorage.php)
- [src/Sylius/Order/OrderInterface.php](src/Sylius/Order/OrderInterface.php)
- [src/Sylius/OrderProcessing/OrderVendorProcessor.php](src/Sylius/OrderProcessing/OrderVendorProcessor.php)
- [src/Utils/RestaurantStats.php](src/Utils/RestaurantStats.php)
- [templates/embed/delivery/summary.html.twig](templates/embed/delivery/summary.html.twig)
- [templates/form/order.html.twig](templates/form/order.html.twig)
- [templates/order/index.html.twig](templates/order/index.html.twig)
- [templates/order/payment.html.twig](templates/order/payment.html.twig)
- [templates/public/adhoc_order.html.twig](templates/public/adhoc_order.html.twig)
- [templates/public/order.html.twig](templates/public/order.html.twig)
- [templates/restaurant/stats.html.twig](templates/restaurant/stats.html.twig)
- [templates/store/deliveries/beta_new.html.twig](templates/store/deliveries/beta_new.html.twig)
- [templates/store/layout.html.twig](templates/store/layout.html.twig)
- [templates/store/orders_saved.html.twig](templates/store/orders_saved.html.twig)
- [tests/AppBundle/Controller/RestaurantControllerTest.php](tests/AppBundle/Controller/RestaurantControllerTest.php)
- [tests/AppBundle/Sylius/Cart/RestaurantCartContextTest.php](tests/AppBundle/Sylius/Cart/RestaurantCartContextTest.php)
- [tests/AppBundle/Sylius/Cart/RestaurantResolverTest.php](tests/AppBundle/Sylius/Cart/RestaurantResolverTest.php)
- [tests/AppBundle/Sylius/OrderProcessing/OrderVendorProcessorTest.php](tests/AppBundle/Sylius/OrderProcessing/OrderVendorProcessorTest.php)

</details>



This document describes the core backend architecture of CoopCycle, a cooperative food delivery platform. It outlines the architectural patterns, key components, data flows, and technical implementation details that power the platform's server-side functionality.

For information about the frontend architecture, see [Frontend Architecture](#2.2).
For details about the database schema and entity relationships, see [Database Models](#2.3).

## Technology Stack

CoopCycle is built on a modern PHP stack with Symfony as its backbone. The backend utilizes several key frameworks and libraries:

- **Symfony Framework**: Powers the application's MVC architecture, routing, security, and dependency injection
- **API Platform**: Provides RESTful API capabilities with minimal configuration
- **Doctrine ORM**: Handles database interactions and object-relational mapping
- **Sylius Components**: E-commerce functionality for orders, products, and payments
- **Redis**: Used for caching and message transport
- **PostgreSQL**: Primary relational database with PostGIS extension for geospatial features

```mermaid
graph TD
    subgraph "HTTP Layer"
        request["HTTP Request"]
        symfony["Symfony Framework"]
        response["HTTP Response"]
    end
    
    subgraph "API Layer"
        apiPlatform["API Platform"]
        jwtAuth["JWT Authentication"]
    end
    
    subgraph "Application Core"
        controllers["Controllers"]
        services["Services"]
        repositories["Repositories"]
    end
    
    subgraph "Domain Layer"
        entities["Entities"]
        valueObjects["Value Objects"]
        events["Domain Events"]
    end
    
    subgraph "Infrastructure"
        doctrine["Doctrine ORM"]
        redis["Redis Cache/Queue"]
        postgres["PostgreSQL + PostGIS"]
        sylius["Sylius E-commerce"]
        messenger["Symfony Messenger"]
    end
    
    request --> symfony
    symfony --> controllers
    symfony --> apiPlatform
    
    apiPlatform --> jwtAuth
    apiPlatform --> repositories
    
    controllers --> services
    services --> repositories
    services --> events
    
    repositories --> doctrine
    repositories --> entities
    
    doctrine --> postgres
    messenger --> redis
    
    symfony --> response
```

Sources:
- [composer.json:34-179]()
- [.env.dist:1-206]()
- [src/Controller/AdminController.php:1-149]()

## Controller Layer

The controller layer handles HTTP requests, delegates business logic to services, and returns appropriate responses. There are several key controller types:

### Admin Controllers

Handle administrative functionality for managing orders, restaurants, users, and other platform entities.

```php
// Example controller method from AdminController.php
public function orderAction($id, Request $request, OrderManager $orderManager, DeliveryManager $deliveryManager)
{
    $order = $this->orderRepository->find($id);
    // ... handle the request
    return $this->render('order/item.html.twig', [...]);
}
```

### Restaurant/Store Controllers

Manage restaurant and store-related functionality including menus, operating hours, and deliveries.

### Order Controllers

Process customer orders, handle checkout flow, and manage payments.

Controllers often use traits like `AccessControlTrait`, `DeliveryTrait`, and `OrderTrait` to share common functionality.

Sources:
- [src/Controller/AdminController.php:190-394]()
- [src/Controller/OrderController.php:63-146]()
- [src/Controller/RestaurantController.php:63-96]()
- [src/Controller/Utils/RestaurantTrait.php:87-110]()
- [src/Controller/Utils/StoreTrait.php:65-96]()
- [src/Controller/Utils/DeliveryTrait.php:18-152]()

## Request Flow

A typical request in CoopCycle flows through the following layers:

```mermaid
sequenceDiagram
    participant Client
    participant Router as "Symfony Router"
    participant Controller as "Controller"
    participant Service as "Service Layer"
    participant Repository as "Repository"
    participant Entity as "Entity"
    participant DB as "PostgreSQL"
    
    Client->>Router: HTTP Request
    Router->>Controller: Match route & dispatch
    Controller->>Service: Delegate business logic
    Service->>Repository: Query data
    Repository->>DB: Execute SQL
    DB->>Repository: Return result set
    Repository->>Entity: Hydrate entities
    Entity->>Service: Return populated objects
    Service->>Controller: Return processed data
    Controller->>Client: Render response (HTML/JSON)
```

For example, when viewing an order, the request is:
1. Routed to `AdminController::orderAction()`
2. The controller loads the order via `OrderRepository`
3. Order data is passed to a service for processing
4. The controller renders a response using a Twig template

Sources:
- [src/Controller/AdminController.php:285-394]()
- [src/Controller/OrderController.php:83-146]()
- [src/Resources/config/routing/admin.yml:1-63]()

## Core Domain Model

CoopCycle's domain model is centered around several key entities:

```mermaid
classDiagram
    class Order {
        +id: int
        +number: string
        +state: string
        +total: int
        +customer: Customer
        +shippingAddress: Address
        +vendors: Collection
        +payments: Collection
        +getTotal(): int
        +setState(string): void
        +getState(): string
    }
    
    class LocalBusiness {
        +id: int
        +name: string
        +enabled: bool
        +address: Address
    }
    
    class Restaurant {
        +menu: Collection
        +openingHours: array
    }
    
    class Store {
        +pricingRuleSet: PricingRuleSet
        +timeSlots: Collection
    }
    
    class Delivery {
        +id: int
        +tasks: Collection
        +store: Store
        +order: Order
    }
    
    class Task {
        +id: int
        +type: string
        +status: string
        +address: Address
        +doneAfter: DateTime
        +doneBefore: DateTime
    }
    
    class User {
        +id: int
        +username: string
        +roles: array
        +customer: Customer
    }
    
    LocalBusiness <|-- Restaurant
    LocalBusiness <|-- Store
    
    Order "1" -- "0..1" Delivery
    Order "*" -- "1..*" LocalBusiness : vendors
    
    Delivery "1" -- "*" Task
    Delivery "0..1" -- "0..1" Store
    
    Task "0..*" -- "0..1" User : assignedTo
```

### Key Entities

- **Order**: Represents a customer's order with items, pricing, and state
- **LocalBusiness**: Base class for food establishments and stores
- **Delivery**: Represents a delivery with tasks
- **Task**: Individual pickup or dropoff operations
- **User**: Platform user with specific roles (customer, courier, admin)

The Order entity is particularly important, implementing a complex state machine with transitions like new → accepted → fulfilled.

Sources:
- [src/Entity/Sylius/Order.php:98-541]()
- [src/Sylius/Order/OrderInterface.php:26-36]()
- [src/Entity/Sylius/OrderRepository.php:23-71]()

## Service Layer

The service layer encapsulates core business logic and coordinates interactions between controllers and data persistence. Key services include:

### OrderManager

Handles order lifecycle management, state transitions, and customer interactions.

### PricingManager

Calculates prices for deliveries and orders based on configurable rules.

```php
// Example from PricingManager
public function getPrice(Delivery $delivery, ?PricingRuleSet $ruleSet): ?int
{
    // If no PricingRules are defined, default price is 0
    if (null === $ruleSet) {
        return 0;
    }
    
    $output = $this->getPriceCalculation($delivery, $ruleSet);
    return $output->getPrice();
}
```

### DeliveryManager

Creates and manages deliveries, handling task assignment and scheduling.

### RestaurantResolver

Resolves the appropriate restaurant for an order context.

```mermaid
graph TD
    subgraph "Controller Layer"
        AdminController["AdminController"]
        OrderController["OrderController"]
        RestaurantController["RestaurantController"]
    end
    
    subgraph "Service Layer"
        OrderManager["OrderManager"]
        DeliveryManager["DeliveryManager"]
        PricingManager["PricingManager"]
        SettingsManager["SettingsManager"]
        TimingRegistry["TimingRegistry"]
        RestaurantResolver["RestaurantResolver"]
    end
    
    subgraph "Repository Layer"
        OrderRepository["OrderRepository"]
        DeliveryRepository["DeliveryRepository"]
        LocalBusinessRepository["LocalBusinessRepository"]
    end
    
    AdminController --> OrderManager
    AdminController --> DeliveryManager
    OrderController --> OrderManager
    OrderController --> PricingManager
    RestaurantController --> RestaurantResolver
    
    OrderManager --> OrderRepository
    OrderManager --> DeliveryManager
    DeliveryManager --> DeliveryRepository
    DeliveryManager --> PricingManager
    
    RestaurantResolver --> LocalBusinessRepository
    PricingManager --> DeliveryManager
```

Sources:
- [src/Pricing/PricingManager.php:44-104]()
- [src/Controller/OrderController.php:70-79]()
- [src/Utils/RestaurantStats.php:34-104]()
- [src/Sylius/Cart/RestaurantCartContext.php:19-23]()

## Data Access Layer

The data access layer uses Doctrine ORM and custom repositories to interact with the database. Key components include:

### Entity Repositories

Custom repositories extend Doctrine's EntityRepository to provide specialized query methods:

```php
// From OrderRepository.php
public function findOrdersByDate(\DateTime $date)
{
    $qb = $this->createQueryBuilder('o');
    
    return $qb
        ->where('o.shippingTimeRange IS NOT NULL')
        ->andWhere('o.state != :state')
        ->andWhere('OVERLAPS(o.shippingTimeRange, CAST(:date AS tsrange)) = TRUE')
        ->setParameter('state', OrderInterface::STATE_CART)
        ->setParameter('date', sprintf('[%s, %s]', 
            $date->format('Y-m-d 00:00:00'),
            $date->format('Y-m-d 23:59:59')
        ))
        ->orderBy('o.shippingTimeRange', 'ASC')
        ->getQuery()
        ->getResult();
}
```

### Query Optimization

The platform uses optimized query loading with techniques like:
- Eager loading of related entities
- Custom query builders
- Strategic use of indexing
- Batch processing for large datasets

Sources:
- [src/Entity/Sylius/OrderRepository.php:34-56]()
- [src/Controller/AdminController.php:218-248]()

## API Architecture

The API is built using API Platform, providing a RESTful interface for frontend and mobile clients. The architecture follows these principles:

- Resource-oriented design based on entities
- Hypermedia-driven API (HATEOAS)
- JWT-based authentication
- Operation-oriented endpoints for specialized actions

### API Resources

Core entities like Order, Restaurant, and Delivery are exposed as API resources with appropriate operations:

```php
// From Order.php
#[ApiResource(
    types: ['http://schema.org/Order'],
    operations: [
        new Get(security: 'is_granted(\'view\', object)'),
        new Put(
            uriTemplate: '/orders/{id}/pay',
            controller: OrderPay::class,
            openapiContext: ['summary' => 'Pays a Order resource.'],
            security: 'is_granted(\'edit\', object)'
        ),
        // More operations...
    ],
    normalizationContext: ['groups' => ['order', 'address']],
    denormalizationContext: ['groups' => ['order_create']]
)]
```

Each resource defines its available operations, serialization groups, security requirements, and custom controllers.

Sources:
- [src/Entity/Sylius/Order.php:101-439]()

## Order Processing Flow

Order processing is a central workflow in the system:

```mermaid
stateDiagram-v2
    [*] --> cart: Add items to cart
    cart --> new: Checkout completed
    new --> accepted: Restaurant accepts
    new --> refused: Restaurant refuses
    accepted --> ready: Preparation complete
    ready --> delivering: Picked up
    delivering --> fulfilled: Delivered
    fulfilled --> [*]
    
    new --> cancelled: Cancel
    accepted --> cancelled: Cancel
    cancelled --> [*]
```

Orders follow this lifecycle:
1. **Cart Creation**: Items added to cart (STATE_CART)
2. **Checkout**: Customer provides shipping and payment details
3. **New Order**: Order created but not yet accepted (STATE_NEW)
4. **Acceptance**: Restaurant accepts the order (STATE_ACCEPTED)
5. **Preparation**: Food is prepared (STATE_READY)
6. **Delivery**: Food is picked up and delivered (STATE_DELIVERING)
7. **Fulfillment**: Order is completed (STATE_FULFILLED)

Each state transition is managed by the OrderManager service and may trigger events and side effects like delivery creation.

Sources:
- [src/Entity/Sylius/Order.php:449-458]()
- [src/Sylius/Order/OrderInterface.php:37-127]()
- [src/Controller/OrderController.php:83-146]()
- [templates/order/payment.html.twig:1-134]()
- [templates/order/index.html.twig:1-20]()

## Asynchronous Processing

CoopCycle uses asynchronous processing for various operations:

- **Symfony Messenger**: Handles message queuing and processing
- **Redis Transport**: Used as the message queue backend
- **Background Tasks**: Including order notifications, payment processing, and delivery assignment

This ensures the system remains responsive during heavy operations and can scale effectively.

Sources:
- [.env.dist:194-199]()

## Configuration and Environment

The application uses environment variables for configuration, with different settings for development, testing, and production:

- Database connections
- API keys for third-party services
- Feature flags
- Regional settings

```
# Example configuration from .env.dist
COOPCYCLE_DB_HOST=postgres
COOPCYCLE_DB_PORT=5432
COOPCYCLE_DB_NAME=coopcycle
COOPCYCLE_DB_USER=postgres
COOPCYCLE_DB_PASSWORD=ThisPasswordIsNotSoSecretChangeIt
COOPCYCLE_POSTGRES_SSLMODE=disable
```

Sources:
- [.env.dist:1-206]()
- [.gitignore:1-107]()
- [composer.json:225-248]()

## Security Architecture

Security is implemented at multiple levels:

- **Authentication**: JWT tokens for API, session-based for web interface
- **Authorization**: Role-based access control (ROLE_ADMIN, ROLE_COURIER, ROLE_RESTAURANT)
- **API Security**: Endpoints secured with expressions (e.g., `is_granted('edit', object)`)
- **CSRF Protection**: For web forms

```php
// Example security annotation from API Resource
#[Get(security: 'is_granted(\'view\', object)')]
```

Sources:
- [src/Entity/Sylius/Order.php:104-106]()
- [src/Controller/AdminController.php:450-456]()
- [templates/form/order.html.twig:1-16]()

## Form Processing

Forms play a crucial role in the backend, handling data submission and validation:

- **Checkout Forms**: Handling customer information, shipping details, and payment
- **Admin Forms**: Managing restaurants, orders, deliveries, and system settings
- **API Forms**: Processing API data with validation

Forms typically follow this pattern:
1. Create form with appropriate type and data
2. Handle the request
3. Validate the data
4. Process form data if valid
5. Redirect or render response

Sources:
- [src/Form/Checkout/CheckoutAddressType.php:33-64]()
- [src/Form/Checkout/CheckoutPaymentType.php:1-20]()
- [src/Controller/OrderController.php:225-306]()

## Conclusion

CoopCycle's backend architecture follows a well-structured layered approach with clear separation of concerns. The Symfony framework provides a solid foundation, while custom components and services implement the business logic necessary for a cooperative food delivery platform.

The architecture emphasizes:
- Modularity and reusability through services and traits
- Security through proper authentication and authorization
- Scalability through asynchronous processing
- Extensibility through well-defined interfaces and clean architecture

This approach allows the system to evolve while maintaining stability and performance.

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.js](.eslintrc.js)
- [assets/css/styles.scss](assets/css/styles.scss)
- [assets/css/utils.scss](assets/css/utils.scss)
- [assets/react/controllers/Delivery/DeliveryForm.jsx](assets/react/controllers/Delivery/DeliveryForm.jsx)
- [js/app/components/delivery-form/DeliveryForm.scss](js/app/components/delivery-form/DeliveryForm.scss)
- [js/app/components/delivery-form/DeliveryResume.js](js/app/components/delivery-form/DeliveryResume.js)
- [js/app/components/delivery-form/Map.js](js/app/components/delivery-form/Map.js)
- [js/app/dashboard/components/FiltersModalContent.js](js/app/dashboard/components/FiltersModalContent.js)
- [js/app/dashboard/components/LeafletMap.js](js/app/dashboard/components/LeafletMap.js)
- [js/app/dashboard/components/MapLayers.js](js/app/dashboard/components/MapLayers.js)
- [js/app/dashboard/components/MapProxy.js](js/app/dashboard/components/MapProxy.js)
- [js/app/dashboard/components/Navbar.js](js/app/dashboard/components/Navbar.js)
- [js/app/dashboard/components/RecurrenceRuleModalContent.js](js/app/dashboard/components/RecurrenceRuleModalContent.js)
- [js/app/dashboard/components/RightPanel.js](js/app/dashboard/components/RightPanel.js)
- [js/app/dashboard/components/SettingsModalContent.js](js/app/dashboard/components/SettingsModalContent.js)
- [js/app/dashboard/components/Task.js](js/app/dashboard/components/Task.js)
- [js/app/dashboard/components/TaskGroup.js](js/app/dashboard/components/TaskGroup.js)
- [js/app/dashboard/components/TaskList.js](js/app/dashboard/components/TaskList.js)
- [js/app/dashboard/components/TaskLists.js](js/app/dashboard/components/TaskLists.js)
- [js/app/dashboard/components/TaskModalContent.js](js/app/dashboard/components/TaskModalContent.js)
- [js/app/dashboard/components/Tour.js](js/app/dashboard/components/Tour.js)
- [js/app/dashboard/components/UnassignedTasks.js](js/app/dashboard/components/UnassignedTasks.js)
- [js/app/dashboard/components/UnassignedTours.js](js/app/dashboard/components/UnassignedTours.js)
- [js/app/dashboard/components/context-menus/TasksContextMenu.js](js/app/dashboard/components/context-menus/TasksContextMenu.js)
- [js/app/dashboard/dashboard.scss](js/app/dashboard/dashboard.scss)
- [js/app/dashboard/index.js](js/app/dashboard/index.js)
- [js/app/dashboard/redux/__tests__/utils.test.js](js/app/dashboard/redux/__tests__/utils.test.js)
- [js/app/dashboard/redux/actions.js](js/app/dashboard/redux/actions.js)
- [js/app/dashboard/redux/configReducers.js](js/app/dashboard/redux/configReducers.js)
- [js/app/dashboard/redux/handleDrag.js](js/app/dashboard/redux/handleDrag.js)
- [js/app/dashboard/redux/middlewares.js](js/app/dashboard/redux/middlewares.js)
- [js/app/dashboard/redux/reducers.js](js/app/dashboard/redux/reducers.js)
- [js/app/dashboard/redux/selectors.js](js/app/dashboard/redux/selectors.js)
- [js/app/dashboard/redux/settingsReducers.js](js/app/dashboard/redux/settingsReducers.js)
- [js/app/dashboard/redux/store.js](js/app/dashboard/redux/store.js)
- [js/app/dashboard/redux/uiReducers.js](js/app/dashboard/redux/uiReducers.js)
- [js/app/dashboard/redux/utils.js](js/app/dashboard/redux/utils.js)
- [js/app/delivery/AddressBook.js](js/app/delivery/AddressBook.js)
- [js/app/delivery/AddressBook.scss](js/app/delivery/AddressBook.scss)
- [js/app/delivery/SavedAddressBox.js](js/app/delivery/SavedAddressBox.js)
- [js/app/delivery/form.js](js/app/delivery/form.js)
- [js/app/delivery/form.scss](js/app/delivery/form.scss)
- [js/app/forms/delivery.js](js/app/forms/delivery.js)
- [js/shared/src/logistics/redux/actions.js](js/shared/src/logistics/redux/actions.js)
- [js/shared/src/logistics/redux/selectors.js](js/shared/src/logistics/redux/selectors.js)
- [js/shared/src/logistics/redux/uiReducers.js](js/shared/src/logistics/redux/uiReducers.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/Controller/Utils/AdminDashboardTrait.php](src/Controller/Utils/AdminDashboardTrait.php)
- [src/Form/AddressBookType.php](src/Form/AddressBookType.php)
- [src/Form/DeliveryType.php](src/Form/DeliveryType.php)
- [src/Form/TaskType.php](src/Form/TaskType.php)
- [templates/admin/dashboard_iframe.html.twig](templates/admin/dashboard_iframe.html.twig)
- [templates/delivery/form.html.twig](templates/delivery/form.html.twig)
- [templates/form/address_book.html.twig](templates/form/address_book.html.twig)
- [templates/form/delivery.html.twig](templates/form/delivery.html.twig)
- [webpack.config.js](webpack.config.js)

</details>



This page documents the frontend architecture of the CoopCycle platform, explaining how the client-side code is organized, the main technologies used, and the core architectural patterns. For information about the backend architecture, see [Backend Architecture](#2.1).

## Technology Stack

CoopCycle's frontend is built using a modern JavaScript stack:

```mermaid
flowchart TB
    subgraph "Core Technologies"
        react["React 18.x"]
        redux["Redux"]
        webpack["Webpack via Symfony Encore"]
    end
    
    subgraph "UI Components"
        antd["Ant Design"]
        bootstrap["Bootstrap 3.x"]
        custom["Custom Components"]
    end
    
    subgraph "Map Technologies"
        leaflet["Leaflet"]
        leafletPlugins["Leaflet Plugins"]
    end
    
    subgraph "Data Management"
        reduxToolkit["Redux Toolkit"]
        reselect["Reselect"]
        axios["Axios"]
    end
    
    subgraph "Other Libraries"
        i18next["i18next"]
        formik["Formik"]
        moment["Moment.js"]
        dnd["Hello-Pangea DND"]
    end
    
    react --> redux
    redux --> reduxToolkit
    redux --> reselect
    webpack --> react
    
    react --> antd
    react --> bootstrap
    react --> custom
    react --> leaflet
    leaflet --> leafletPlugins
    
    react --> i18next
    react --> formik
    react --> moment
    react --> dnd
    
    redux --> axios
```

Sources: [package.json:30-32](js/app/dashboard/redux/actions.js), [package.json:133-184](package.json)

## Application Structure and Build System

The frontend codebase is organized around features and integrated with Symfony using Webpack Encore.

### Entry Points

The application is divided into multiple entry points, with each representing a specific feature or page. This approach enables code-splitting and modular development.

```mermaid
flowchart LR
    webpack["Webpack Config"]
    app["app.js"]
    dashboard["dashboard/index.js"]
    delivery["delivery/form.js"]
    restaurant["restaurant/form.js"]
    other["Other Entries..."]
    
    webpack --> app
    webpack --> dashboard
    webpack --> delivery
    webpack --> restaurant
    webpack --> other
    
    symfony["Symfony Templates"] --> webpack
```

The entry points are defined in webpack.config.js:

Sources: [webpack.config.js:20-79](webpack.config.js)

### Integration with Symfony

CoopCycle's frontend is tightly integrated with the Symfony backend through several mechanisms:

1. **Symfony UX**: Uses @symfony/ux-react to render React components from Twig templates
2. **Webpack Encore**: Manages asset compilation and provides Symfony integration
3. **Routing**: JavaScript code accesses Symfony routes through window.Routing.generate()
4. **Twig Bridge**: Twig templates set up React component mounting points with data attributes

Sources: [package.json:63-66](package.json), [templates/delivery/form.html.twig:51-54](templates/delivery/form.html.twig)

## Core Architecture Patterns

The frontend follows established architectural patterns for maintainability and scalability.

### React Component Architecture

The application uses a mix of class components and functional components with hooks. For larger features like the dashboard, a component hierarchy is used to organize the UI:

```mermaid
flowchart TD
    subgraph "Dashboard Application"
        index["index.js - App Entry"]
        rightPanel["RightPanel.js"]
        map["LeafletMap.js"]
        modals["Modals.js"]
        navbar["Navbar.js"]
    end
    
    subgraph "Task Management UI"
        taskLists["TaskLists.js"]
        taskList["TaskList.js"]
        task["Task.js"]
        unassignedTasks["UnassignedTasks.js"]
        tour["Tour.js"]
    end
    
    subgraph "Map Components"
        mapProxy["MapProxy.js"]
        mapLayers["MapLayers.js"]
        markers["Custom Markers"]
        polylines["Polylines"]
    end
    
    subgraph "Modal Components"
        taskModal["TaskModalContent.js"]
        filtersModal["FiltersModalContent.js"]
        recurrenceModal["RecurrenceRuleModalContent.js"]
    end
    
    index --> rightPanel
    index --> map
    index --> modals
    index --> navbar
    
    rightPanel --> taskLists
    rightPanel --> unassignedTasks
    taskLists --> taskList
    taskList --> task
    unassignedTasks --> task
    taskList --> tour
    
    map --> mapProxy
    mapProxy --> mapLayers
    mapLayers --> markers
    mapLayers --> polylines
    
    modals --> taskModal
    modals --> filtersModal
    modals --> recurrenceModal
```

Sources: [js/app/dashboard/index.js:142-185](js/app/dashboard/index.js), [js/app/dashboard/components/RightPanel.js](js/app/dashboard/components/RightPanel.js), [js/app/dashboard/components/TaskList.js](js/app/dashboard/components/TaskList.js)

### Redux State Management

The application uses Redux for state management with a well-organized store structure:

```mermaid
flowchart TD
    subgraph "Redux Store"
        store["Store Configuration"]
        
        subgraph "State Slices"
            logistics["logistics"]
            settings["settings"]
            tracking["tracking"]
            rrules["recurrence rules"]
            jwt["authentication"]
            config["configuration"]
        end
        
        subgraph "State Management Patterns"
            actions["Actions"]
            reducers["Reducers"]
            selectors["Selectors"]
            middleware["Middleware"]
        end
    end
    
    subgraph "Entity Adapters"
        taskAdapter["taskAdapter"]
        taskListAdapter["taskListAdapter"]
        tourAdapter["tourAdapter"]
        vehicleAdapter["vehicleAdapter"]
        trailerAdapter["trailerAdapter"]
    end
    
    store --> logistics
    store --> settings
    store --> tracking
    store --> rrules
    store --> jwt
    store --> config
    
    logistics --> taskAdapter
    logistics --> taskListAdapter
    logistics --> tourAdapter
    logistics --> vehicleAdapter
    logistics --> trailerAdapter
    
    store --> actions
    actions --> reducers
    reducers --> store
    store --> selectors
    store --> middleware
    middleware --> actions
```

The Redux store is structured using the Redux Toolkit's `createEntityAdapter` pattern for normalized state management.

Sources: [js/app/dashboard/redux/store.js](js/app/dashboard/redux/store.js), [js/app/dashboard/redux/actions.js:1-135](js/app/dashboard/redux/actions.js), [js/app/dashboard/redux/reducers.js](js/app/dashboard/redux/reducers.js), [js/app/dashboard/redux/selectors.js](js/app/dashboard/redux/selectors.js)

### Key Entities and State Structure

The application's state revolves around these core entities:

- **Tasks**: Delivery tasks with type, address, and status
- **TaskLists**: Collections of tasks assigned to a specific courier
- **Tours**: Predefined routes with multiple tasks
- **Vehicles/Trailers**: Equipment assigned to couriers
- **Settings/Filters**: UI configuration for the dashboard

Sources: [js/shared/src/logistics/redux/selectors.js:1-15](js/shared/src/logistics/redux/selectors.js), [js/app/dashboard/redux/selectors.js:16-37](js/app/dashboard/redux/selectors.js)

## Core UI Components

### Task Management

The task management components form the heart of the delivery management UI:

1. **Task**: Displays a single task with details, status, and actions
2. **TaskList**: Shows tasks assigned to a specific courier
3. **UnassignedTasks**: Displays tasks that haven't been assigned yet
4. **Tour**: Represents a predefined delivery route with multiple tasks

These components support drag-and-drop operations for task assignment and reordering.

```mermaid
classDiagram
    class Task {
        +taskId: string
        +draggableIndex: number
        +onRemove: function
        +render()
    }
    
    class TaskList {
        +username: string
        +distance: number
        +duration: number
        +render()
    }
    
    class UnassignedTasks {
        +groups: Task[][]
        +standaloneTasks: Task[]
        +render()
    }
    
    class Tour {
        +tourId: string
        +draggableIndex: number
        +render()
    }
    
    TaskList --> "many" Task : contains
    UnassignedTasks --> "many" Task : contains
    Tour --> "many" Task : contains
```

Sources: [js/app/dashboard/components/Task.js:179-388](js/app/dashboard/components/Task.js), [js/app/dashboard/components/TaskList.js:123-308](js/app/dashboard/components/TaskList.js), [js/app/dashboard/components/UnassignedTasks.js:81-211](js/app/dashboard/components/UnassignedTasks.js)

### Map Interface

The map interface visualizes tasks and courier positions geographically:

1. **LeafletMap**: The main map component 
2. **MapProxy**: Abstraction over Leaflet for task markers, polylines, etc.
3. **MapLayers**: Specialized layers for different map features

```mermaid
classDiagram
    class LeafletMap {
        +map: Object
        +onLoad: function
        +render()
    }
    
    class MapProxy {
        +map: Object
        +taskMarkers: Map
        +courierMarkers: Map
        +polylineLayerGroups: Map
        +addTask()
        +hideTask()
        +showPolyline()
        +hidePolyline()
    }
    
    class TaskMapLayer {
        +tasks: Array
        +selectedTasks: Array
        +render()
    }
    
    class CourierMapLayer {
        +positions: Array
        +render()
    }
    
    class PolylineMapLayer {
        +polylines: Object
        +render()
    }
    
    LeafletMap --> MapProxy : uses
    LeafletMap --> TaskMapLayer : contains
    LeafletMap --> CourierMapLayer : contains
    LeafletMap --> PolylineMapLayer : contains
```

Sources: [js/app/dashboard/components/LeafletMap.js](js/app/dashboard/components/LeafletMap.js), [js/app/dashboard/components/MapProxy.js:68-368](js/app/dashboard/components/MapProxy.js)

## Forms and Data Entry

The application includes several form components for data entry:

1. **DeliveryForm**: For creating and editing deliveries
2. **TaskModalContent**: For editing task details
3. **AddressBook**: Reusable component for address selection and management

These forms leverage Formik for validation and state management, along with custom UI components for specific inputs like address selection, date ranges, and tag selection.

Sources: [js/app/forms/delivery.js:43-736](js/app/forms/delivery.js), [js/app/dashboard/components/TaskModalContent.js:57-183](js/app/dashboard/components/TaskModalContent.js), [js/app/delivery/AddressBook.js:33-61](js/app/delivery/AddressBook.js)

## State Management Patterns

The application uses several state management patterns:

### Redux Actions and Reducers

Actions and reducers follow a standard Redux pattern, with actions defined as constants or using Redux Toolkit's createAction, and reducers handling state transitions.

```mermaid
flowchart LR
    component["React Component"] -- "dispatch(action)" --> store["Redux Store"]
    store -- "state" --> component
    store -- "action" --> reducers["Reducers"]
    reducers -- "new state" --> store
    store -- "action" --> middleware["Middleware"]
    middleware -- "API calls/side effects" --> api["Backend API"]
    api -- "response" --> middleware
    middleware -- "new action" --> store
```

Sources: [js/app/dashboard/redux/actions.js:1-135](js/app/dashboard/redux/actions.js), [js/app/dashboard/redux/reducers.js:1-65](js/app/dashboard/redux/reducers.js)

### Selectors for Derived Data

The application uses the Reselect library to create memoized selectors for efficient computation of derived state:

```js
export const selectVisibleTaskIds = createSelector(
  selectAllTasks,
  selectFiltersSetting,
  selectSelectedDate,
  (tasks, filters, date) => filter(tasks, task => isTaskVisible(task, filters, date)).map(task => task['@id'])
)
```

Sources: [js/app/dashboard/redux/selectors.js:175-180](js/app/dashboard/redux/selectors.js)

### Entity Adapter Pattern

The application uses Redux Toolkit's createEntityAdapter for normalized state management of collections:

```js
export const recurrenceRulesAdapter = createEntityAdapter({
  selectId: (o) => o['@id'],
  sortComparer: (a, b) => a.orgName.localeCompare(b.orgName),
})
```

Sources: [js/app/dashboard/redux/selectors.js:20-23](js/app/dashboard/redux/selectors.js)

## Real-time Features

The dashboard includes real-time features for task updates and courier tracking:

1. **Centrifugo**: Used for WebSocket-based real-time communication
2. **Tracking**: Displays courier positions on the map in real-time
3. **Task Updates**: Tasks are updated in real-time when their status changes

Sources: [js/app/dashboard/index.js:82-84](js/app/dashboard/index.js)

## Context Menus and Advanced UI Patterns

The application leverages context menus for quick actions on tasks and other entities:

```mermaid
flowchart TB
    subgraph "Context Menu System"
        menu["TasksContextMenu.js"]
        item1["Edit Task"]
        item2["Assign Task"]
        item3["Cancel Task"]
        item4["Create Tour"]
        item5["Other Actions..."]
    end
    
    task["Task Component"] -- "Right Click" --> menu
    menu --> item1
    menu --> item2
    menu --> item3
    menu --> item4
    menu --> item5
    
    item1 -- "Dispatch Action" --> modal["Open Task Modal"]
    item2 -- "Dispatch Action" --> assign["Assign Task Action"]
    item3 -- "Dispatch Action" --> cancel["Cancel Task Action"]
    item4 -- "Dispatch Action" --> createTour["Create Tour Modal"]
```

Sources: [js/app/dashboard/components/context-menus/TasksContextMenu.js:1-35](js/app/dashboard/components/context-menus/TasksContextMenu.js)

## Drag and Drop Interface

Tasks can be assigned, reordered, and grouped using a drag-and-drop interface:

```mermaid
flowchart TB
    subgraph "Drag and Drop System"
        dnd["DragDropContext"]
        droppable1["Droppable (UnassignedTasks)"]
        droppable2["Droppable (TaskList)"]
        draggable["Draggable (Task)"]
    end
    
    subgraph "Event Handlers"
        handleDragStart["handleDragStart()"]
        handleDragEnd["handleDragEnd()"]
    end
    
    subgraph "Redux Actions"
        putTaskListItems["putTaskListItems()"]
        unassignTasks["unassignTasks()"]
        modifyTour["modifyTour()"]
    end
    
    dnd --> handleDragStart
    dnd --> handleDragEnd
    dnd --> droppable1
    dnd --> droppable2
    droppable1 --> draggable
    droppable2 --> draggable
    
    handleDragEnd --> putTaskListItems
    handleDragEnd --> unassignTasks
    handleDragEnd --> modifyTour
```

The handleDragEnd function contains the core logic for processing drag-and-drop operations, ensuring tasks are correctly moved between lists, unassigned, or added to tours.

Sources: [js/app/dashboard/redux/handleDrag.js:19-146](js/app/dashboard/redux/handleDrag.js)

## Internationalization

The application uses i18next for internationalization:

```mermaid
flowchart LR
    i18n["i18n Configuration"]
    t["Translation Function"]
    components["React Components"]
    
    i18n --> t
    t --> components
    
    subgraph "Translation Files"
        en["English"]
        fr["French"]
        es["Spanish"]
        de["German"]
    end
    
    i18n --> en
    i18n --> fr
    i18n --> es
    i18n --> de
```

Components use the t function from the useTranslation hook or withTranslation higher-order component to access translations.

Sources: [js/app/dashboard/index.js:10](js/app/dashboard/index.js), [js/app/dashboard/components/Task.js:50](js/app/dashboard/components/Task.js)

## Styling and CSS Architecture

The application uses a mix of Bootstrap, custom SCSS, and Ant Design for styling:

1. **Bootstrap 3.x**: Provides the base grid and component styles
2. **Custom SCSS**: Organized in various .scss files
3. **Ant Design**: Used for specific UI components

```mermaid
flowchart TB
    subgraph "CSS Architecture"
        bootstrap["Bootstrap SCSS"]
        custom["Custom SCSS Files"]
        antd["Ant Design CSS"]
    end
    
    subgraph "Key Style Files"
        styles["styles.scss"]
        dashboard["dashboard.scss"]
        utils["utils.scss"]
    end
    
    bootstrap --> styles
    custom --> styles
    custom --> dashboard
    custom --> utils
    
    styles --> webpack["Webpack/Sass Loader"]
    dashboard --> webpack
    utils --> webpack
    antd --> webpack
    
    webpack --> css["Compiled CSS"]
```

Sources: [assets/css/styles.scss:1-15](assets/css/styles.scss), [js/app/dashboard/dashboard.scss:1-42](js/app/dashboard/dashboard.scss)

## Conclusion

The CoopCycle frontend architecture follows modern React/Redux patterns with a focus on component reusability and clean state management. The application is built on established libraries and frameworks, providing a solid foundation for the delivery management platform. The integration with Symfony enables a seamless connection between the frontend and backend systems.

The code organization reflects a feature-based approach, with separate entry points for different sections of the application. This structure supports maintainability and scalability as the platform continues to evolve.

---

# Page: Database Models

# Database Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DoctrineMigrations/Version20210723161106.php](app/DoctrineMigrations/Version20210723161106.php)
- [app/DoctrineMigrations/Version20240612162133.php](app/DoctrineMigrations/Version20240612162133.php)
- [app/DoctrineMigrations/Version20240625145913.php](app/DoctrineMigrations/Version20240625145913.php)
- [assets/react/controllers/Store/TimeSlot.jsx](assets/react/controllers/Store/TimeSlot.jsx)
- [features/deliveries.feature](features/deliveries.feature)
- [features/deliveries_multi.feature](features/deliveries_multi.feature)
- [features/dispatch.feature](features/dispatch.feature)
- [features/fixtures/ORM/dispatch.yml](features/fixtures/ORM/dispatch.yml)
- [features/fixtures/ORM/users.yml](features/fixtures/ORM/users.yml)
- [features/stores.feature](features/stores.feature)
- [features/tasks.feature](features/tasks.feature)
- [features/urbantz.feature](features/urbantz.feature)
- [src/Entity/Delivery.php](src/Entity/Delivery.php)
- [src/Entity/Listener/OrderListener.php](src/Entity/Listener/OrderListener.php)
- [src/Entity/LocalBusiness.php](src/Entity/LocalBusiness.php)
- [src/Entity/Store.php](src/Entity/Store.php)
- [src/Entity/StoreTimeSlot.php](src/Entity/StoreTimeSlot.php)
- [src/Entity/Sylius/Order.php](src/Entity/Sylius/Order.php)
- [src/Entity/Task.php](src/Entity/Task.php)
- [src/Entity/TaskCollection.php](src/Entity/TaskCollection.php)
- [src/Form/LocalBusinessType.php](src/Form/LocalBusinessType.php)
- [src/Form/PaymentGateway/PaygreenType.php](src/Form/PaymentGateway/PaygreenType.php)
- [src/Form/RestaurantType.php](src/Form/RestaurantType.php)
- [src/Form/StoreType.php](src/Form/StoreType.php)
- [src/Paygreen/EnvironmentFactory.php](src/Paygreen/EnvironmentFactory.php)
- [src/Payment/GatewayResolver.php](src/Payment/GatewayResolver.php)
- [src/Resources/config/doctrine/LocalBusiness.orm.xml](src/Resources/config/doctrine/LocalBusiness.orm.xml)
- [src/Resources/config/doctrine/Store.orm.xml](src/Resources/config/doctrine/Store.orm.xml)
- [src/Resources/config/doctrine/StoreTimeSlot.orm.xml](src/Resources/config/doctrine/StoreTimeSlot.orm.xml)
- [src/Resources/config/doctrine/Sylius.Order.orm.xml](src/Resources/config/doctrine/Sylius.Order.orm.xml)
- [src/Resources/config/doctrine/Task.orm.xml](src/Resources/config/doctrine/Task.orm.xml)
- [src/Serializer/DeliveryNormalizer.php](src/Serializer/DeliveryNormalizer.php)
- [src/Serializer/TaskNormalizer.php](src/Serializer/TaskNormalizer.php)
- [src/Sylius/Cart/RestaurantCartContext.php](src/Sylius/Cart/RestaurantCartContext.php)
- [src/Sylius/Cart/RestaurantResolver.php](src/Sylius/Cart/RestaurantResolver.php)
- [src/Sylius/Order/OrderInterface.php](src/Sylius/Order/OrderInterface.php)
- [src/Sylius/OrderProcessing/OrderVendorProcessor.php](src/Sylius/OrderProcessing/OrderVendorProcessor.php)
- [templates/admin/_partials/paygreen.html.twig](templates/admin/_partials/paygreen.html.twig)
- [templates/restaurant/form/_partials/payment.html.twig](templates/restaurant/form/_partials/payment.html.twig)
- [templates/store/form/_partials/settings.html.twig](templates/store/form/_partials/settings.html.twig)
- [tests/AppBundle/Sylius/Cart/RestaurantCartContextTest.php](tests/AppBundle/Sylius/Cart/RestaurantCartContextTest.php)
- [tests/AppBundle/Sylius/Cart/RestaurantResolverTest.php](tests/AppBundle/Sylius/Cart/RestaurantResolverTest.php)
- [tests/AppBundle/Sylius/OrderProcessing/OrderVendorProcessorTest.php](tests/AppBundle/Sylius/OrderProcessing/OrderVendorProcessorTest.php)

</details>



This document provides a comprehensive overview of the primary database models used in the CoopCycle application, their relationships, and key attributes. It focuses on the domain entities that are represented in the database schema through Doctrine ORM mapping. For details about API interactions with these models, see [API Reference](#4.3).

## Core Data Architecture

CoopCycle uses the Doctrine ORM (Object-Relational Mapping) framework to map PHP objects to database tables. The main entities are defined in the `src/Entity/` directory, with their database mapping configuration specified either through PHP attributes or XML configuration files in `src/Resources/config/doctrine/`.

### Entity Relationship Overview

```mermaid
classDiagram
    direction LR
    
    class Order {
        +id
        +customer
        +restaurant
        +shippingAddress
        +delivery
        +state
        +items[]
        +payments[]
        +promotions[]
        +total
    }
    
    class Task {
        +id
        +type: PICKUP|DROPOFF
        +status: TODO|DOING|DONE|FAILED|CANCELLED
        +address
        +doneAfter
        +doneBefore
        +comments
        +assignedTo
        +delivery
    }
    
    class Delivery {
        +id
        +tasks[]
        +store
        +order
        +pickup
        +dropoff
        +weight
    }
    
    class LocalBusiness {
        +id
        +name
        +description
        +enabled
        +address
        +type
    }
    
    class Restaurant {
        +fulfillmentMethods
        +openingHours
        +contract
        +products[]
        +menu
    }
    
    class Store {
        +pricingRuleSet
        +packageSet
        +timeSlot
        +prefillPickupAddress
    }
    
    class User {
        +id
        +username
        +email
        +roles[]
    }
    
    class Address {
        +geo
        +streetAddress
        +telephone
        +contactName
    }
    
    Order "1" --> "0..1" Delivery
    Order "1" --> "1" Address: shippingAddress
    Order "*" --> "1" LocalBusiness: restaurant
    
    Delivery "1" o-- "*" Task
    Delivery "*" --> "1" Store
    
    Task "*" --> "0..1" User: assignedTo
    Task "1" --> "1" Address
    
    LocalBusiness <|-- Restaurant
    LocalBusiness <|-- Store
    LocalBusiness "1" --> "1" Address
```

Sources:
- [src/Entity/Sylius/Order.php:1-4366]()
- [src/Entity/Task.php:1-833]()
- [src/Entity/Delivery.php:1-561]()
- [src/Entity/LocalBusiness.php:1-1090]()
- [src/Entity/Store.php:1-420]()

## Core Domain Entities

### Order

The Order entity is central to the e-commerce flow. It represents a customer's purchase from a restaurant and can be linked to a delivery.

```mermaid
classDiagram
    direction LR
    
    class Order {
        +id
        +customer
        +restaurant
        +shippingAddress
        +billingAddress
        +items[]
        +payments[]
        +promotions[]
        +state
        +total
        +delivery
        +shippingTimeRange
        +takeaway boolean
        +reusablePackagingEnabled boolean
        +tipAmount int
    }
    
    class OrderItem {
        +variant
        +quantity
        +unitPrice
        +total
        +adjustments[]
    }
    
    class Adjustment {
        +type
        +label
        +amount
        +neutral boolean
        +originCode
    }
    
    class Payment {
        +method
        +amount
        +state
        +details
    }
    
    Order "1" o-- "*" OrderItem: items
    OrderItem "1" o-- "*" Adjustment: adjustments
    Order "1" o-- "*" Adjustment: adjustments
    Order "1" o-- "*" Payment: payments
```

The Order entity extends the Sylius Order model with additional properties specific to the food delivery domain. Key features include:

- **State Management**: Orders follow a state machine (new, accepted, refused, fulfilled, etc.)
- **Payment Integration**: Supports multiple payment methods including Stripe and cash
- **Tax Calculation**: Manages tax rates and calculations for items
- **Delivery Association**: Can be linked to a Delivery entity for delivery tracking
- **Time-Based Scheduling**: Uses `shippingTimeRange` to specify delivery window

Sources:
- [src/Entity/Sylius/Order.php:448-541]()
- [src/Resources/config/doctrine/Sylius.Order.orm.xml:1-50]()
- [src/Sylius/Order/OrderInterface.php:1-143]()

### Task System

Tasks are the fundamental units of delivery work in the system. The Task entity represents an individual job to be performed by a courier.

```mermaid
classDiagram
    direction TB
    
    class Task {
        +id
        +type: PICKUP|DROPOFF
        +status: TODO|DOING|DONE|FAILED|CANCELLED
        +address Address
        +doneAfter DateTime
        +doneBefore DateTime
        +comments string
        +delivery Delivery
        +assignedTo User
        +weight int
        +previous Task
        +next Task
        +group TaskGroup
        +metadata json
        +packages TaskPackage[]
    }
    
    class TaskEvent {
        +name string
        +data json
        +createdAt DateTime
    }
    
    class TaskImage {
        +imageName string
    }
    
    Task "1" o-- "*" TaskEvent: events
    Task "1" o-- "*" TaskImage: images
```

Tasks have several important characteristics:

- **Type Classification**: Each task is either a PICKUP or DROPOFF
- **Status Transitions**: Tasks move through states (TODO → DOING → DONE or FAILED)
- **Time Windows**: Each task has a time window (doneAfter/doneBefore) when it should be performed
- **Assignment**: Tasks can be assigned to couriers (User entity)
- **Sequencing**: Tasks can be linked to previous/next tasks to create a sequence
- **Metadata**: Flexible metadata field for storing additional information

Sources:
- [src/Entity/Task.php:330-374]()
- [src/Resources/config/doctrine/Task.orm.xml:1-115]()
- [features/tasks.feature:1-287]()

### Delivery

The Delivery entity represents a complete delivery operation that consists of a collection of tasks.

```mermaid
classDiagram
    direction TB
    
    class Delivery {
        +id
        +tasks Task[]
        +store Store
        +order Order
        +vehicle string
        +packages Collection
        +weight int
    }
    
    class Task {
        +type: PICKUP|DROPOFF
        +status
        +address
    }
    
    Delivery "1" o-- "*" Task: tasks
    Delivery -- "1" getPickup(): Task
    Delivery -- "1" getDropoff(): Task
```

A standard delivery typically consists of at least:
- A pickup task at the restaurant or store
- A dropoff task at the customer's location

Multi-drop deliveries can contain multiple dropoff tasks.

The Delivery entity provides methods to manage the associated tasks and access specific task types:
- `getPickup()`: Returns the pickup task
- `getDropoff()`: Returns the dropoff task (or last dropoff in a multi-drop delivery)
- `isAssigned()`: Checks if all tasks are assigned to a courier
- `isCompleted()`: Checks if all tasks are completed

Sources:
- [src/Entity/Delivery.php:185-197]()
- [src/Entity/Delivery.php:292-326]()
- [features/deliveries.feature:1-107]()
- [features/deliveries_multi.feature:1-108]()

### Business Entities

The business entities represent the restaurants and stores that use the platform for deliveries.

```mermaid
classDiagram
    direction TB
    
    class LocalBusiness {
        +id
        +name
        +description
        +enabled boolean
        +address Address
        +type string
    }
    
    class Restaurant {
        +fulfillmentMethods Collection
        +contract Contract
        +menu
        +openingHours
        +preparationTimeRules
        +depositRefundEnabled boolean
        +loopeatEnabled boolean
    }
    
    class Store {
        +pricingRuleSet PricingRuleSet
        +packageSet PackageSet
        +timeSlot TimeSlot
        +prefillPickupAddress boolean
        +weightRequired boolean
        +packagesRequired boolean
        +multiDropEnabled boolean
    }
    
    LocalBusiness <|-- Restaurant
    LocalBusiness <|-- Store
```

#### LocalBusiness

Base class for business entities with common properties:
- Name, description, address information
- Enabled status (controls visibility)
- Website and contact details

#### Restaurant

Specialized LocalBusiness for food establishments:
- Menu management (products, options)
- Open hours configuration
- Fulfillment method settings (delivery and/or pickup)
- Integration with sustainable packaging systems (LoopEat, deposit refund)

#### Store

Specialized LocalBusiness for managing deliveries (not necessarily food):
- Configuration for delivery pricing rules
- Package options and requirements
- Time slot configuration for deliveries

Sources:
- [src/Entity/LocalBusiness.php:130-151]()
- [src/Entity/Store.php:77-97]()
- [src/Resources/config/doctrine/LocalBusiness.orm.xml:1-40]()
- [src/Resources/config/doctrine/Store.orm.xml:1-20]()
- [features/stores.feature:1-174]()

## Data Model Details

### Task Statuses and Transitions

Tasks follow a defined lifecycle with these statuses:

| Status | Description | Next Possible States |
|--------|-------------|---------------------|
| TODO | Initial state, task is created but not started | DOING, CANCELLED |
| DOING | Courier has started the task | DONE, FAILED |
| DONE | Task successfully completed | - |
| FAILED | Task couldn't be completed | - |
| CANCELLED | Task cancelled by admin | - |

Tasks typically progress from TODO → DOING → DONE, but may be FAILED if issues occur.

Sources:
- [src/Entity/Task.php:345-353]()
- [features/tasks.feature:362-415]()

### Order Payment and Fulfillment Flow

Orders follow a sophisticated state flow:

```mermaid
stateDiagram-v2
    [*] --> new: Created
    new --> accepted: Restaurant accepts
    new --> refused: Restaurant refuses
    new --> cancelled: Admin cancels
    accepted --> fulfilled: Delivery completed
    accepted --> cancelled: Admin cancels
    fulfilled --> [*]
    refused --> [*]
    cancelled --> [*]
```

The Order entity includes specialized methods for financial calculations:
- `getTaxTotal()`: Calculates total tax
- `getFeeTotal()`: Calculates platform fees
- `getRevenue()`: Calculates net revenue
- `getTransferAmount()`: Calculates amount to transfer to restaurant

Sources:
- [src/Entity/Sylius/Order.php:559-635]()
- [src/Sylius/Order/OrderInterface.php:37-63]()

### Address Model

The Address entity is used throughout the system to represent physical locations:

```mermaid
classDiagram
    class Address {
        +id
        +streetAddress string
        +geo GeoCoordinates
        +name string
        +description string
        +telephone PhoneNumber
        +contactName string
    }
    
    class GeoCoordinates {
        +latitude float
        +longitude float
    }
    
    Address "1" --> "1" GeoCoordinates: geo
```

Addresses are used for:
- Restaurant/store locations
- Customer delivery locations
- Task origins and destinations

Sources:
- [src/Entity/Task.php:374-376]()
- [src/Entity/LocalBusiness.php:169-210]()
- [src/Entity/Sylius/Order.php:730-741]()

### Task Collection Hierarchy

Delivery and TaskList both inherit from the TaskCollection abstract class:

```mermaid
classDiagram
    direction TB
    
    class TaskCollection {
        +id
        +items Collection
        +createdAt DateTime
        +updatedAt DateTime
        +distance int
        +duration int
        +polyline string
        +addTask(Task)
        +removeTask(Task)
    }
    
    class Delivery {
        +store Store
        +order Order
        +vehicle string
        +getPickup() Task
        +getDropoff() Task
    }
    
    class TaskList {
        +date Date
        +username string
        +color string
    }
    
    TaskCollection <|-- Delivery
    TaskCollection <|-- TaskList
```

This inheritance hierarchy allows for flexible management of task groups:
- **Delivery**: Commercial deliveries often linked to orders
- **TaskList**: Daily assigned tasks for couriers

Sources:
- [src/Entity/TaskCollection.php:19-25]()
- [src/Entity/Delivery.php:185-188]()
- [features/dispatch.feature:91-145]()

## Database Implementation Details

### Doctrine Mapping

The system uses both XML configuration and PHP attributes for Doctrine ORM mapping:

For Task entity:
- Primary mapping in [src/Resources/config/doctrine/Task.orm.xml]()
- Index on organization and reference for efficient lookup
- Cascade persistence for related entities (address, images)

For Order entity:
- Primary mapping in [src/Resources/config/doctrine/Sylius.Order.orm.xml]()
- Extensions to Sylius base order model
- Complex relationships to multiple entities

Sources:
- [src/Resources/config/doctrine/Task.orm.xml:1-115]()
- [src/Resources/config/doctrine/Sylius.Order.orm.xml:1-50]()
- [src/Resources/config/doctrine/LocalBusiness.orm.xml:1-40]()

### API Platform Integration

The database models are exposed via API Platform with extensive configuration:

- Custom operations for entity actions
- Fine-grained access control based on entity state
- Serialization groups to control exposed data
- Custom API filters for searching and filtering

Most entities use the ApiResource attribute to configure their API exposure, with security rules that reference Symfony's security system.

Sources:
- [src/Entity/Task.php:68-322]()
- [src/Entity/Delivery.php:40-170]()
- [src/Entity/Sylius/Order.php:101-439]()
- [src/Entity/Store.php:46-76]()

### Serialization and Normalization

Custom normalizers handle the transformation of entities to API responses:

- TaskNormalizer processes Task entities, including special handling for packages and geocoding
- DeliveryNormalizer adds tracking URLs and position data to Delivery responses

These normalizers ensure the API presents a consistent and useful representation of the underlying data models.

Sources:
- [src/Serializer/TaskNormalizer.php:37-102]()
- [src/Serializer/DeliveryNormalizer.php:46-72]()

## Business Logic and Data Model Integration

### Cart and Order Processing

The Order entity is central to the purchasing flow, with specialized components:

- RestaurantCartContext manages the cart during checkout
- OrderVendorProcessor handles allocation of items to vendors
- Various order processors apply adjustments, fees, and taxes

This layered approach allows separation of concerns while maintaining the integrity of the data model.

Sources:
- [src/Sylius/Cart/RestaurantCartContext.php:19-33]()
- [src/Sylius/OrderProcessing/OrderVendorProcessor.php:1-20]()
- [tests/AppBundle/Sylius/OrderProcessing/OrderVendorProcessorTest.php:1-20]()

### Task Assignment and Dispatch

The Task entity supports a sophisticated dispatching system:

- Tasks can be assigned to couriers manually or automatically
- Task statuses are updated as work progresses
- Events track the complete history of each task
- Tasks can be grouped into TaskLists for daily courier assignments

This model supports both real-time dispatching and planning of delivery work.

Sources:
- [features/dispatch.feature:202-245]()
- [features/tasks.feature:362-415]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DoctrineMigrations/Version20210723161106.php](app/DoctrineMigrations/Version20210723161106.php)
- [behat.yml](behat.yml)
- [features/carts.feature](features/carts.feature)
- [features/deliveries.feature](features/deliveries.feature)
- [features/deliveries_multi.feature](features/deliveries_multi.feature)
- [features/dispatch.feature](features/dispatch.feature)
- [features/fixtures/ORM/dispatch.yml](features/fixtures/ORM/dispatch.yml)
- [features/fixtures/ORM/hubs.yml](features/fixtures/ORM/hubs.yml)
- [features/fixtures/ORM/restaurants.yml](features/fixtures/ORM/restaurants.yml)
- [features/fixtures/ORM/shops.yml](features/fixtures/ORM/shops.yml)
- [features/fixtures/ORM/users.yml](features/fixtures/ORM/users.yml)
- [features/foodtech.feature](features/foodtech.feature)
- [features/orders.feature](features/orders.feature)
- [features/orders_adhoc.feature](features/orders_adhoc.feature)
- [features/restaurants.feature](features/restaurants.feature)
- [features/shops.feature](features/shops.feature)
- [features/stores.feature](features/stores.feature)
- [features/tasks.feature](features/tasks.feature)
- [features/urbantz.feature](features/urbantz.feature)
- [src/Entity/Delivery.php](src/Entity/Delivery.php)
- [src/Entity/Task.php](src/Entity/Task.php)
- [src/Entity/TaskCollection.php](src/Entity/TaskCollection.php)
- [src/Resources/config/doctrine/Task.orm.xml](src/Resources/config/doctrine/Task.orm.xml)
- [src/Serializer/DeliveryNormalizer.php](src/Serializer/DeliveryNormalizer.php)
- [src/Serializer/TaskNormalizer.php](src/Serializer/TaskNormalizer.php)

</details>



This page documents the core functional components of the CoopCycle platform. It provides an overview of the main features and how they interact with each other to enable the cooperative food delivery service.

For information about the overall system architecture, see [System Architecture](#2).

## Overview of Core Features

The CoopCycle platform consists of several interconnected functional components that form the backbone of the delivery service.

```mermaid
flowchart TD
    subgraph "Core Features"
        orderMgmt["Order Management System"]
        taskMgmt["Task & Delivery System"]
        restaurantMgmt["Restaurant Management"]
        storeMgmt["Store Management"]
        dispatchMgmt["Dispatch System"]
    end
    
    customer["Customer"]-->orderMgmt
    restaurant["Restaurant Owner"]-->restaurantMgmt
    restaurantMgmt-->orderMgmt
    orderMgmt-->taskMgmt
    storeMgmt-->taskMgmt
    dispatcher["Dispatcher"]-->dispatchMgmt
    dispatchMgmt-->taskMgmt
    courier["Courier"]-->taskMgmt
```

Sources: 
- [features/orders.feature:1-50](features/orders.feature:1-50)
- [features/restaurants.feature:1-40](features/restaurants.feature:1-40)
- [features/deliveries.feature:1-50](features/deliveries.feature:1-50)
- [features/tasks.feature:1-50](features/tasks.feature:1-50)
- [features/dispatch.feature:1-40](features/dispatch.feature:1-40)

## Task & Delivery System

The Task & Delivery system is the core of CoopCycle's logistics operations, enabling the platform to manage the movement of goods from restaurants to customers or between different locations.

### Task Entity Model

Tasks represent individual operations that need to be performed, typically as part of a delivery. Each task has a specific type and progresses through various statuses as it's completed.

```mermaid
classDiagram
    class Task {
        +id: integer
        +type: string [PICKUP, DROPOFF]
        +status: string [TODO, DOING, DONE, FAILED, CANCELLED]
        +address: Address
        +doneAfter: DateTime
        +doneBefore: DateTime
        +comments: string
        +assignedTo: User
        +previous: Task
        +next: Task
        +weight: integer
        +packages: Collection<TaskPackage>
        +isDone(): boolean
        +isFailed(): boolean
        +isCompleted(): boolean
    }
    
    class Address {
        +streetAddress: string
        +geo: GeoCoordinates
        +contactName: string
    }
    
    class TaskPackage {
        +package: Package
        +quantity: integer
    }
    
    class Package {
        +name: string
        +volumeUnits: integer
    }
    
    Task "1" -- "1" Address
    Task "1" -- "0..1" Task: previous
    Task "1" -- "0..1" Task: next
    Task "1" -- "*" TaskPackage
    TaskPackage "*" -- "1" Package
```

Sources:
- [src/Entity/Task.php:344-410](src/Entity/Task.php:344-410)
- [src/Resources/config/doctrine/Task.orm.xml:1-67](src/Resources/config/doctrine/Task.orm.xml:1-67)

Tasks can be of two types:
- **PICKUP**: Represents collecting items from a location
- **DROPOFF**: Represents delivering items to a destination

Task status follows this progression:
1. **TODO**: Assigned but not started
2. **DOING**: In progress
3. **DONE**: Successfully completed
4. **FAILED**: Could not be completed
5. **CANCELLED**: Deliberately cancelled

Sources:
- [src/Entity/Task.php:345-352](src/Entity/Task.php:345-352)

### Delivery Model

Deliveries connect multiple tasks (typically a pickup and a dropoff) to represent the movement of goods from one location to another.

```mermaid
classDiagram
    class Delivery {
        +id: integer
        +tasks: Collection<Task>
        +store: Store
        +weight: integer
        +getPickup(): Task
        +getDropoff(): Task
    }
    
    class TaskCollection {
        +addTask(Task, position): TaskCollection
        +getTasks(): Collection<Task>
    }
    
    class Task {
        +type: string [PICKUP, DROPOFF]
        +status: string [TODO, DOING, DONE, FAILED, CANCELLED]
    }
    
    TaskCollection <|-- Delivery
    Delivery "1" o-- "*" Task
```

Sources:
- [src/Entity/Delivery.php:184-235](src/Entity/Delivery.php:184-235)
- [src/Entity/TaskCollection.php:19-41](src/Entity/TaskCollection.php:19-41)

A delivery consists of at least two tasks:
- A pickup task representing the collection of goods
- A dropoff task representing the delivery of goods

Both stores and restaurants can create deliveries, but with different workflows:
- Stores typically create standalone deliveries
- Restaurant deliveries are usually generated automatically from orders

Sources:
- [src/Entity/Delivery.php:292-322](src/Entity/Delivery.php:292-322)
- [features/deliveries.feature:76-175](features/deliveries.feature:76-175)

### Task Operations Workflow

Tasks move through a defined workflow from creation to completion:

```mermaid
stateDiagram-v2
    [*] --> TODO: Created
    TODO --> DOING: start
    DOING --> DONE: done
    DOING --> FAILED: failed
    TODO --> CANCELLED: cancel
    DONE --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

Sources:
- [features/tasks.feature:362-730](features/tasks.feature:362-730)
- [src/Entity/Task.php:540-560](src/Entity/Task.php:540-560)

The API provides endpoints for each transition:
- Start task: `PUT /api/tasks/{id}/start`
- Mark as done: `PUT /api/tasks/{id}/done`
- Mark as failed: `PUT /api/tasks/{id}/failed`
- Cancel task: `PUT /api/tasks/{id}/cancel`

Additional operations include:
- Assigning tasks to couriers: `PUT /api/tasks/{id}/assign`
- Unassigning tasks: `PUT /api/tasks/{id}/unassign`
- Rescheduling tasks: `PUT /api/tasks/{id}/reschedule`
- Reporting incidents: `POST /api/incidents`

Sources:
- [src/Entity/Task.php:68-230](src/Entity/Task.php:68-230)
- [features/tasks.feature:537-823](features/tasks.feature:537-823)

## Order Management

The Order Management system handles customer orders from creation through payment and fulfillment.

### Order Creation Flow

```mermaid
sequenceDiagram
    participant Customer
    participant Cart
    participant Order
    participant Restaurant
    participant Delivery
    
    Customer->>Cart: Create cart
    Customer->>Cart: Add items
    Customer->>Cart: Set address
    Customer->>Cart: Set delivery time
    Cart->>Order: Checkout
    Order->>Restaurant: New order notification
    Restaurant->>Order: Accept order
    Order->>Delivery: Create delivery tasks
```

Sources:
- [features/carts.feature:40-120](features/carts.feature:40-120)
- [features/orders.feature:69-243](features/orders.feature:69-243)

### Order Entity

Orders represent a customer's purchase from a restaurant, including items, pricing, and delivery details.

```mermaid
classDiagram
    class Order {
        +id: integer
        +customer: Customer
        +restaurant: Restaurant
        +items: Collection<OrderItem>
        +state: string
        +shippingAddress: Address
        +shippedAt: DateTime
        +total: integer
        +itemsTotal: integer
        +adjustments: array
    }
    
    class OrderItem {
        +product: Product
        +quantity: integer
        +unitPrice: integer
        +total: integer
        +adjustments: array
    }
    
    Order "1" o-- "*" OrderItem
    Order "1" -- "1" Customer
    Order "1" -- "1" Restaurant
```

Sources:
- [features/orders.feature:116-243](features/orders.feature:116-243)

Orders progress through several states:
- **cart**: Initial state when items are being added
- **new**: After checkout, waiting for restaurant acceptance
- **accepted**: Restaurant has accepted the order
- **ready**: Order is ready for pickup
- **delivered**: Order has been delivered to customer

The order creation process involves these main steps:
1. Creating a cart at a restaurant
2. Adding items to the cart
3. Setting a delivery address
4. Setting a delivery time slot
5. Processing checkout

Sources:
- [features/carts.feature:40-120](features/carts.feature:40-120)
- [features/carts.feature:260-388](features/carts.feature:260-388)
- [features/orders.feature:69-243](features/orders.feature:69-243)

## Restaurant Management

The Restaurant Management system enables restaurant owners to manage their online presence, menus, and orders.

### Restaurant Entity

```mermaid
classDiagram
    class Restaurant {
        +id: integer
        +name: string
        +description: string
        +address: Address
        +enabled: boolean
        +openingHours: array
        +menu: Menu
        +products: Collection<Product>
        +fulfillmentMethods: array
        +minimumCartAmount: integer
    }
    
    class Menu {
        +name: string
        +sections: Collection<MenuSection>
    }
    
    class MenuSection {
        +name: string
        +items: Collection<MenuItem>
    }
    
    class MenuItem {
        +name: string
        +description: string
        +price: integer
        +enabled: boolean
    }
    
    Restaurant "1" -- "1" Menu
    Menu "1" o-- "*" MenuSection
    MenuSection "1" o-- "*" MenuItem
```

Sources:
- [features/restaurants.feature:121-201](features/restaurants.feature:121-201)
- [features/restaurants.feature:389-484](features/restaurants.feature:389-484)
- [features/fixtures/ORM/restaurants.yml:64-105](features/fixtures/ORM/restaurants.yml:64-105)

Restaurants have these key attributes:
- Opening hours and availability
- Address and delivery zones
- Menu with sections and items
- Fulfillment methods (delivery and/or collection)

Restaurant owners can:
- Update restaurant information
- Manage menus and products
- View and manage incoming orders
- Set delivery zones

Sources:
- [features/restaurants.feature:532-603](features/restaurants.feature:532-603)
- [features/restaurants.feature:389-484](features/restaurants.feature:389-484)
- [features/foodtech.feature:18-103](features/foodtech.feature:18-103)

## Store Management

Similar to restaurants, stores can use the platform to manage deliveries, but typically for non-food items.

### Store Entity

```mermaid
classDiagram
    class Store {
        +id: integer
        +name: string
        +address: Address
        +enabled: boolean
        +timeSlot: TimeSlot
        +prefillPickupAddress: boolean
        +weightRequired: boolean
        +packagesRequired: boolean
        +multiDropEnabled: boolean
    }
    
    class TimeSlot {
        +name: string
        +choices: array
    }
    
    Store "1" -- "1" TimeSlot
```

Sources:
- [features/stores.feature:51-89](features/stores.feature:51-89)
- [features/stores.feature:146-174](features/stores.feature:146-174)
- [features/deliveries.feature:76-175](features/deliveries.feature:76-175)

Stores have these key features:
- Create deliveries with pickup and dropoff tasks
- Manage delivery time slots
- Track delivery status
- Manage package types and weights

Sources:
- [features/deliveries.feature:76-295](features/deliveries.feature:76-295)
- [features/deliveries_multi.feature:1-66](features/deliveries_multi.feature:1-66)
- [features/stores.feature:146-174](features/stores.feature:146-174)

## Dispatch System

The Dispatch system manages the assignment of tasks to couriers and provides tools for optimizing delivery routes.

### Task Dispatching

```mermaid
flowchart TD
    dispatcher["Dispatcher"]-->|Creates/Assigns| taskList["Task Lists"]
    taskList-->|Contains| tasks["Tasks"]
    courier["Courier"]-->|Completes| tasks
    tasks-->|Generate| events["Task Events"]
    
    subgraph "Task Assignment Methods"
        manualAssign["Manual Assignment"]
        selfAssign["Self-Assignment"]
        bulkAssign["Bulk Assignment"]
    end
    
    dispatcher-->manualAssign
    manualAssign-->tasks
    courier-->selfAssign
    selfAssign-->tasks
    dispatcher-->bulkAssign
    bulkAssign-->tasks
```

Sources:
- [features/dispatch.feature:1-166](features/dispatch.feature:1-166)
- [features/dispatch.feature:202-256](features/dispatch.feature:202-256)
- [src/Entity/Task.php:715-761](src/Entity/Task.php:715-761)

The dispatch system allows:
- Creating task lists for couriers
- Assigning tasks to couriers
- Optimizing delivery routes
- Tracking task completion status

Task lists organize tasks assigned to a specific courier on a particular date:
- Each task list has a date and assigned courier
- Tasks can be added to or removed from task lists
- Task lists provide route optimization through polylines

Sources:
- [features/dispatch.feature:27-90](features/dispatch.feature:27-90)
- [features/dispatch.feature:168-201](features/dispatch.feature:168-201)
- [features/tasks.feature:1-60](features/tasks.feature:1-60)

## Integration Points

CoopCycle integrates with various external systems to provide a comprehensive delivery platform.

### API Endpoints and Webhooks

The platform provides a comprehensive API for integration with external systems:

| Category | Key Endpoints | Purpose |
|----------|--------------|---------|
| Orders | `/api/orders` | Create and manage orders |
| Tasks | `/api/tasks` | Create and manage tasks |
| Deliveries | `/api/deliveries` | Create and manage deliveries |
| Restaurants | `/api/restaurants` | Access restaurant information |
| Stores | `/api/stores` | Access store information |

Webhook integrations include:
- Urbantz integration for third-party delivery services
- Tracking webhooks for real-time delivery updates

Sources:
- [features/urbantz.feature:1-40](features/urbantz.feature:1-40)
- [src/Entity/Task.php:68-250](src/Entity/Task.php:68-250)
- [src/Entity/Delivery.php:40-169](src/Entity/Delivery.php:40-169)

### Payment and Fulfillment

The platform integrates with various payment gateways:
- Card payments
- Potential support for specific payment methods (mentioned as "Edenred")

Fulfillment methods supported:
- Delivery: Delivering orders to customer addresses
- Collection/Takeaway: Customers picking up orders from restaurants

Sources:
- [features/restaurants.feature:95-119](features/restaurants.feature:95-119)
- [features/orders.feature:236-418](features/orders.feature:236-418)

## Data Model Relationships

The following diagram illustrates the relationships between the core entities in the system:

```mermaid
classDiagram
    class User {
        +username: string
        +email: string
        +roles: array
    }
    
    class Customer {
        +user: User
        +addresses: Collection<Address>
    }
    
    class Restaurant {
        +name: string
        +address: Address
        +openingHours: array
        +menus: Collection<Menu>
    }
    
    class Store {
        +name: string
        +address: Address
        +timeSlot: TimeSlot
    }
    
    class Order {
        +customer: Customer
        +restaurant: Restaurant
        +items: Collection<OrderItem>
        +state: string
        +shippingAddress: Address
    }
    
    class Delivery {
        +tasks: Collection<Task>
        +order: Order
        +store: Store
    }
    
    class Task {
        +type: string
        +status: string
        +address: Address
        +assignedTo: User
    }
    
    class TaskList {
        +date: string
        +courier: User
        +tasks: Collection<Task>
    }
    
    User <|-- Customer
    Customer "1" -- "*" Order
    Restaurant "1" -- "*" Order
    Order "1" -- "0..1" Delivery
    Store "1" -- "*" Delivery
    Delivery "1" o-- "*" Task
    Task "*" -- "0..1" User: assignedTo
    TaskList "1" -- "1" User: courier
    TaskList "1" o-- "*" Task
```

Sources:
- [src/Entity/Task.php:330-410](src/Entity/Task.php:330-410)
- [src/Entity/Delivery.php:184-235](src/Entity/Delivery.php:184-235)
- [features/orders.feature:116-243](features/orders.feature:116-243)
- [features/restaurants.feature:121-201](features/restaurants.feature:121-201)
- [features/dispatch.feature:92-146](features/dispatch.feature:92-146)

## Task State Transitions

Tasks in the system follow a defined lifecycle with specific state transitions:

| Current State | Action | Next State | Description |
|---------------|---------|-----------|-------------|
| TODO | start | DOING | Courier starts the task |
| DOING | done | DONE | Task is completed successfully |
| DOING | failed | FAILED | Task could not be completed |
| TODO | cancel | CANCELLED | Task is cancelled before starting |

For a task to be marked as done or failed, any previous tasks in the chain must be completed first.

Sources:
- [features/tasks.feature:362-560](features/tasks.feature:362-560)
- [src/Entity/Task.php:540-560](src/Entity/Task.php:540-560)
- [features/tasks.feature:976-1002](features/tasks.feature:976-1002)

## Incident Reporting

The system includes functionality to report and track incidents during deliveries:

```mermaid
flowchart TD
    task["Task"]-->|Issue occurs| incident["Report Incident"]
    incident-->|Creates| incidentRecord["Incident Record"]
    incidentRecord-->taskUpdate["Update Task Status"]
    incidentRecord-->|May lead to| failedTask["Failed Task"]
```

When a task encounters problems, couriers can:
- Report incidents with descriptions
- Add failure reason codes
- Upload images as evidence
- Track incident status

Sources:
- [features/tasks.feature:825-918](features/tasks.feature:825-918)
- [src/Entity/Task.php:447-449](src/Entity/Task.php:447-449)

## Order and Delivery Timing

The system handles timing calculations for orders and deliveries:

| Timing Component | Description |
|------------------|-------------|
| Preparation time | Time needed for restaurant to prepare the order |
| Shipping time | Estimated time for delivery |
| Time windows | Range when pickup/dropoff should occur |
| ASAP time | Earliest possible delivery time |

Time windows are crucial for task scheduling:
- Each task has a `doneAfter` and `doneBefore` defining when it should be completed
- These windows affect route optimization and courier assignments

Sources:
- [features/orders.feature:421-480](features/orders.feature:421-480)
- [features/tasks.feature:1-60](features/tasks.feature:1-60)

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DoctrineMigrations/Version20211028144524.php](app/DoctrineMigrations/Version20211028144524.php)
- [behat.yml](behat.yml)
- [features/carts.feature](features/carts.feature)
- [features/fixtures/ORM/hubs.yml](features/fixtures/ORM/hubs.yml)
- [features/fixtures/ORM/restaurants.yml](features/fixtures/ORM/restaurants.yml)
- [features/fixtures/ORM/shops.yml](features/fixtures/ORM/shops.yml)
- [features/foodtech.feature](features/foodtech.feature)
- [features/orders.feature](features/orders.feature)
- [features/orders_adhoc.feature](features/orders_adhoc.feature)
- [features/restaurants.feature](features/restaurants.feature)
- [features/shops.feature](features/shops.feature)
- [src/Controller/EmbedController.php](src/Controller/EmbedController.php)
- [src/Controller/OrderController.php](src/Controller/OrderController.php)
- [src/Controller/PublicController.php](src/Controller/PublicController.php)
- [src/Controller/RestaurantController.php](src/Controller/RestaurantController.php)
- [src/Domain/Order/Reactor/ClearSession.php](src/Domain/Order/Reactor/ClearSession.php)
- [src/Entity/Listener/OrderListener.php](src/Entity/Listener/OrderListener.php)
- [src/Entity/Sylius/Order.php](src/Entity/Sylius/Order.php)
- [src/EventListener/DeauthenticatedListener.php](src/EventListener/DeauthenticatedListener.php)
- [src/Form/Checkout/CheckoutAddressType.php](src/Form/Checkout/CheckoutAddressType.php)
- [src/Form/Checkout/CheckoutCustomerType.php](src/Form/Checkout/CheckoutCustomerType.php)
- [src/Form/Checkout/CheckoutPayment.php](src/Form/Checkout/CheckoutPayment.php)
- [src/Form/Checkout/CheckoutPaymentType.php](src/Form/Checkout/CheckoutPaymentType.php)
- [src/Form/Checkout/StripePayment.php](src/Form/Checkout/StripePayment.php)
- [src/Form/Order/AdhocOrderType.php](src/Form/Order/AdhocOrderType.php)
- [src/Form/StripePaymentType.php](src/Form/StripePaymentType.php)
- [src/LoopEat/LoopeatAwareInterface.php](src/LoopEat/LoopeatAwareInterface.php)
- [src/Resources/config/doctrine/Sylius.Order.orm.xml](src/Resources/config/doctrine/Sylius.Order.orm.xml)
- [src/Sylius/Cart/RestaurantCartContext.php](src/Sylius/Cart/RestaurantCartContext.php)
- [src/Sylius/Cart/RestaurantResolver.php](src/Sylius/Cart/RestaurantResolver.php)
- [src/Sylius/Cart/SessionStorage.php](src/Sylius/Cart/SessionStorage.php)
- [src/Sylius/Order/OrderInterface.php](src/Sylius/Order/OrderInterface.php)
- [src/Sylius/OrderProcessing/OrderVendorProcessor.php](src/Sylius/OrderProcessing/OrderVendorProcessor.php)
- [templates/embed/delivery/summary.html.twig](templates/embed/delivery/summary.html.twig)
- [templates/form/order.html.twig](templates/form/order.html.twig)
- [templates/order/index.html.twig](templates/order/index.html.twig)
- [templates/order/payment.html.twig](templates/order/payment.html.twig)
- [templates/public/adhoc_order.html.twig](templates/public/adhoc_order.html.twig)
- [templates/public/order.html.twig](templates/public/order.html.twig)
- [tests/AppBundle/Controller/RestaurantControllerTest.php](tests/AppBundle/Controller/RestaurantControllerTest.php)
- [tests/AppBundle/Sylius/Cart/RestaurantCartContextTest.php](tests/AppBundle/Sylius/Cart/RestaurantCartContextTest.php)
- [tests/AppBundle/Sylius/Cart/RestaurantResolverTest.php](tests/AppBundle/Sylius/Cart/RestaurantResolverTest.php)
- [tests/AppBundle/Sylius/OrderProcessing/OrderVendorProcessorTest.php](tests/AppBundle/Sylius/OrderProcessing/OrderVendorProcessorTest.php)

</details>



This document details the order management system in CoopCycle, covering the complete lifecycle of customer orders from cart creation through payment and fulfillment. Order management is a core domain that interconnects with Restaurant Management (see [3.3]()), Delivery and Task System (see [3.2]()), and Administrative functions (see [3.4]()).

## Overview

The Order Management system in CoopCycle handles:

- Shopping carts and item management
- Order checkout process
- Payment processing
- Order state transitions
- Restaurant interactions with orders
- Reusable packaging options
- Order timing and delivery scheduling
- Invoicing and receipt generation

CoopCycle's order system is built on the Sylius e-commerce framework with extensive customizations for food delivery operations, including time-sensitive delivery, restaurant-specific workflows, and various payment gateways.

Sources: [src/Entity/Sylius/Order.php:1-1078](), [src/Controller/OrderController.php:1-85](), [src/Sylius/Order/OrderInterface.php:1-36]()

## Order Lifecycle

### Order Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> cart: Customer adds items
    cart --> new: Customer completes checkout
    new --> accepted: Restaurant accepts
    new --> refused: Restaurant refuses
    accepted --> preparing: Start preparation
    preparing --> prepared: Finish preparation
    prepared --> fulfilled: Delivery completed
    accepted --> cancelled: Cancellation
    preparing --> cancelled: Cancellation
    prepared --> cancelled: Cancellation
    refused --> [*]
    cancelled --> [*]
    fulfilled --> [*]
    
    note right of cart: Items can be modified
    note right of new: Payment processed
    note right of accepted: Restaurant notified
    note right of preparing: Restaurant preparing food
    note right of prepared: Ready for pickup
    note right of fulfilled: Order delivered
```

Sources: [src/Entity/Sylius/Order.php:101-146](), [src/Controller/OrderController.php:121-146](), [features/orders.feature:1-48](), [features/foodtech.feature:1-48]()

## Order Data Model

The Order entity is a central part of the system, with numerous relationships to other entities. It extends Sylius's `BaseOrder` class while implementing CoopCycle-specific interfaces.

### Order Entity Diagram

```mermaid
classDiagram
    class Order {
        +customer: CustomerInterface
        +shippingAddress: Address
        +billingAddress: Address
        +payments: Collection
        +delivery: Delivery
        +events: Collection
        +timeline: OrderTimeline
        +items: Collection
        +shippingTimeRange: TsRange
        +state: string
        +takeaway: boolean
        +reusablePackagingEnabled: boolean
        +tipAmount: int
        +getTotal(): int
        +getTaxTotal(): int
        +getFeeTotal(): int
        +getRevenue(): int
    }
    
    class OrderItem {
        +product: ProductInterface
        +variant: ProductVariantInterface
        +quantity: int
        +unitPrice: int
        +adjustments: Collection
        +total: int
    }
    
    class Delivery {
        +pickup: Task
        +dropoff: Task
        +store: LocalBusiness
        +order: Order
    }
    
    class Payment {
        +method: string
        +amount: int
        +state: string
        +details: array
    }
    
    class Customer {
        +email: string
        +phoneNumber: string
        +addresses: Collection
    }
    
    class Address {
        +streetAddress: string
        +postalCode: string
        +addressLocality: string
        +geo: GeoCoordinates
    }
    
    Order "1" --o "*" OrderItem: contains
    Order "1" -- "1" Customer: placed by
    Order "1" -- "0..1" Delivery: fulfilled via
    Order "1" -- "*" Payment: paid with
    Order "1" -- "1" Address: ships to
    Order "1" -- "0..1" Address: billed to
```

Sources: [src/Entity/Sylius/Order.php:448-541](), [src/Sylius/Order/OrderInterface.php:26-36]()

## Order Checkout Process

The order checkout process involves several steps, managed primarily by the `OrderController`:

1. **Cart Creation** - Customer adds items to cart
2. **Address Entry** - Customer enters or selects shipping address
3. **Delivery Time Selection** - Customer selects delivery time slot
4. **Optional Features** - Customer can select options like reusable packaging, tips, etc.
5. **Payment** - Customer selects payment method and completes payment
6. **Confirmation** - Order is confirmed and sent to restaurant

### Checkout Flow Diagram

```mermaid
flowchart TD
    A["Cart Page"] --> B["Checkout Page"]
    B --> C["Payment Page"]
    C --> D["Confirmation Page"]
    
    subgraph "Cart Management"
        A1["Add Items"] --> A2["Update Quantities"]
        A2 --> A3["Remove Items"]
    end
    
    subgraph "Checkout Process"
        B1["Enter Address"] --> B2["Select Delivery Time"]
        B2 --> B3["Add Optional Features"]
        B3 --> B4["Add Coupon"] 
        B4 --> B5["Proceed to Payment"]
    end
    
    subgraph "Payment Processing"
        C1["Select Payment Method"] --> C2["Enter Payment Details"]
        C2 --> C3["Process Payment"]
    end
    
    A --> A1
    B --> B1
    C --> C1
```

Sources: [src/Controller/OrderController.php:83-146](), [src/Controller/OrderController.php:322-419](), [templates/order/index.html.twig:1-55](), [templates/order/payment.html.twig:1-40]()

## Order Components

### Core Order Components

| Component | Description | Responsibilities |
|-----------|-------------|------------------|
| `Order` | Main entity representing an order | Stores all order data, calculates totals, manages state |
| `OrderItem` | Represents an item in the order | Stores product, quantity, and price information |
| `OrderController` | Handles HTTP requests for orders | Processes checkout, payment, and order confirmation |
| `OrderManager` | Service for order operations | Contains business logic for order processing |
| `RestaurantCartContext` | Cart management service | Manages cart in session, resolves restaurant context |
| `OrderRepository` | Data access for orders | Retrieves and persists order data |

Sources: [src/Entity/Sylius/Order.php:101-146](), [src/Controller/OrderController.php:63-79](), [src/Sylius/Cart/RestaurantCartContext.php:19-34]()

### Forms for Order Management

| Form | Purpose | Fields |
|------|---------|--------|
| `CheckoutAddressType` | Capture shipping details | Shipping address, notes, customer details |
| `CheckoutPaymentType` | Process payment | Payment method, payment details |
| `CheckoutTipType` | Add tip to order | Tip amount |
| `CheckoutCouponType` | Apply coupon codes | Coupon code |
| `CartType` | Manage cart items | Product variants, quantities |

Sources: [src/Form/Checkout/CheckoutAddressType.php:33-50](), [src/Form/Checkout/CheckoutPaymentType.php:21-38]()

## Order States and Transitions

Orders in CoopCycle progress through several states, each with associated permissions and available actions:

| State | Description | Available Actions | Permitted Roles |
|-------|-------------|-------------------|-----------------|
| `cart` | Initial state, items can be modified | Add/remove items, update quantities | Customer |
| `new` | Submitted for restaurant approval | Accept, refuse, delay | Restaurant |
| `accepted` | Restaurant accepted, in processing | Start preparing, cancel | Restaurant |
| `preparing` | Food preparation in progress | Finish preparing, cancel | Restaurant |
| `prepared` | Ready for pickup | None (transitional state) | Restaurant |
| `refused` | Restaurant declined order | None (terminal state) | - |
| `cancelled` | Order cancelled after acceptance | None (terminal state) | - |
| `fulfilled` | Order delivered successfully | None (terminal state) | - |

Sources: [src/Entity/Sylius/Order.php:101-146](), [features/foodtech.feature:105-171](), [features/orders.feature:392-419]()

## Payment Processing

The system supports multiple payment gateways and methods:

### Payment Flow Diagram

```mermaid
sequenceDiagram
    participant Customer
    participant OrderController
    participant OrderManager
    participant PaymentGateway
    participant Restaurant
    
    Customer->>OrderController: Select payment method
    OrderController->>OrderManager: Create payment
    OrderManager->>PaymentGateway: Initialize payment
    PaymentGateway-->>OrderManager: Return payment form/token
    OrderManager-->>OrderController: Return payment details
    OrderController-->>Customer: Display payment form
    Customer->>PaymentGateway: Submit payment details
    PaymentGateway-->>PaymentGateway: Process payment
    PaymentGateway-->>OrderManager: Confirm payment success
    OrderManager->>OrderController: Update order state
    OrderController-->>Customer: Show confirmation
    OrderManager->>Restaurant: Notify of new order
```

### Supported Payment Methods

- Credit Card (via Stripe)
- Mercado Pago
- Paygreen
- Edenred (for meal vouchers)
- Cash on delivery

Sources: [src/Controller/OrderController.php:322-419](), [src/Form/Checkout/CheckoutPaymentType.php:32-65](), [templates/order/payment.html.twig:37-78]()

## Restaurant Order Interaction

Restaurant owners interact with orders through dedicated interfaces:

- Viewing incoming orders
- Accepting/refusing orders
- Delaying orders when needed
- Managing preparation status
- Viewing order history

### Restaurant Order Flow

```mermaid
sequenceDiagram
    participant Customer
    participant Platform
    participant Restaurant
    participant Courier
    
    Customer->>Platform: Place order
    Platform->>Restaurant: Notify new order
    Restaurant->>Platform: Accept/refuse order
    alt Order accepted
        Restaurant->>Platform: Start preparation
        Restaurant->>Platform: Finish preparation
        Platform->>Courier: Assign pickup
        Courier->>Restaurant: Pickup order
        Courier->>Customer: Deliver order
        Courier->>Platform: Confirm delivery
    else Order refused
        Platform->>Customer: Notify refusal
    end
```

Sources: [features/foodtech.feature:105-310](), [src/Entity/Sylius/Order.php:101-146]()

## API Endpoints

The system exposes comprehensive API endpoints for order management:

### Order-Related API Routes

| Method | Endpoint | Description | Permission |
|--------|----------|-------------|------------|
| GET | `/api/orders/{id}` | Retrieve order details | Customer, Restaurant, Admin |
| POST | `/api/orders` | Create a new order | Customer |
| PUT | `/api/orders/{id}` | Update order (in cart state) | Customer |
| PUT | `/api/orders/{id}/accept` | Accept an order | Restaurant |
| PUT | `/api/orders/{id}/refuse` | Refuse an order | Restaurant |
| PUT | `/api/orders/{id}/cancel` | Cancel an order | Restaurant, Admin |
| PUT | `/api/orders/{id}/delay` | Delay an order | Restaurant |
| GET | `/api/orders/{id}/timing` | Get order timing information | Customer, Restaurant |
| GET | `/api/orders/{id}/payment` | Get payment details | Customer |
| PUT | `/api/orders/{id}/pay` | Process payment | Customer |
| GET | `/api/orders/{id}/invoice` | Generate invoice | Customer, Restaurant, Admin |

Sources: [src/Entity/Sylius/Order.php:101-435](), [features/orders.feature:392-559]()

## Specialized Order Features

### Reusable Packaging

The system supports multiple reusable packaging options:

- LoopEat integration
- Vytal integration
- Dabba integration
- Generic deposit-refund system

### Order Timing System

Orders include sophisticated timing management:

- Restaurant preparation time calculation
- Delivery time estimation
- Time slot selection
- Delivery time windows
- Restaurant-specific time restrictions

### Promotions and Coupons

The order system integrates with Sylius's promotion system to support:

- Promotional coupons
- Automatic discounts
- Free delivery offers
- Customer-specific promotions

Sources: [src/Entity/Sylius/Order.php:996-1067](), [src/Form/Checkout/CheckoutAddressType.php:96-183](), [features/orders.feature:451-485]()

## Order Validation

Orders undergo extensive validation to ensure they meet system requirements:

- Address validation
- Restaurant availability checking
- Product availability verification
- Delivery area validation
- Minimum order amount checking
- Time slot validation

Sources: [src/Entity/Sylius/Order.php:440-447](), [src/Controller/OrderController.php:106-110]()

## Troubleshooting Common Issues

### Order Creation Failures

- Ensure restaurant is open during selected time
- Verify delivery address is within restaurant delivery range
- Check all required customer information is provided
- Ensure minimum order amount is met

### Payment Processing Issues

- Verify payment method is supported for the restaurant
- Check customer payment details are correct
- Ensure total amount is calculated correctly

### Restaurant Acceptance Problems

- Check restaurant notification settings
- Verify restaurant device is online
- Ensure restaurant owner has proper permissions

Sources: [src/Controller/OrderController.php:369-376](), [templates/order/index.html.twig:80-85]()

---

# Page: Delivery and Task System

# Delivery and Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DoctrineMigrations/Version20210723161106.php](app/DoctrineMigrations/Version20210723161106.php)
- [assets/react/controllers/Delivery/DeliveryForm.jsx](assets/react/controllers/Delivery/DeliveryForm.jsx)
- [features/deliveries.feature](features/deliveries.feature)
- [features/deliveries_multi.feature](features/deliveries_multi.feature)
- [features/dispatch.feature](features/dispatch.feature)
- [features/fixtures/ORM/dispatch.yml](features/fixtures/ORM/dispatch.yml)
- [features/fixtures/ORM/users.yml](features/fixtures/ORM/users.yml)
- [features/stores.feature](features/stores.feature)
- [features/tasks.feature](features/tasks.feature)
- [features/urbantz.feature](features/urbantz.feature)
- [js/app/api/slice.js](js/app/api/slice.js)
- [js/app/components/delivery-form/DateRangePicker.js](js/app/components/delivery-form/DateRangePicker.js)
- [js/app/components/delivery-form/DateRangePicker.scss](js/app/components/delivery-form/DateRangePicker.scss)
- [js/app/components/delivery-form/DeliveryForm.js](js/app/components/delivery-form/DeliveryForm.js)
- [js/app/components/delivery-form/DeliveryForm.scss](js/app/components/delivery-form/DeliveryForm.scss)
- [js/app/components/delivery-form/DeliveryResume.js](js/app/components/delivery-form/DeliveryResume.js)
- [js/app/components/delivery-form/Map.js](js/app/components/delivery-form/Map.js)
- [js/app/components/delivery-form/Packages.js](js/app/components/delivery-form/Packages.js)
- [js/app/components/delivery-form/Packages.scss](js/app/components/delivery-form/Packages.scss)
- [js/app/components/delivery-form/SwitchTimeSlotFreePicker.js](js/app/components/delivery-form/SwitchTimeSlotFreePicker.js)
- [js/app/components/delivery-form/SwitchTimeSlotFreePicker.scss](js/app/components/delivery-form/SwitchTimeSlotFreePicker.scss)
- [js/app/components/delivery-form/Task.js](js/app/components/delivery-form/Task.js)
- [js/app/components/delivery-form/Task.scss](js/app/components/delivery-form/Task.scss)
- [js/app/components/delivery-form/TaskDateTime.js](js/app/components/delivery-form/TaskDateTime.js)
- [js/app/components/delivery-form/TimeSlotPicker.js](js/app/components/delivery-form/TimeSlotPicker.js)
- [js/app/components/delivery-form/TotalWeight.js](js/app/components/delivery-form/TotalWeight.js)
- [js/app/components/delivery-form/hooks/useSubmit.js](js/app/components/delivery-form/hooks/useSubmit.js)
- [js/app/components/delivery-form/index.js](js/app/components/delivery-form/index.js)
- [js/app/delivery/AddressBook.js](js/app/delivery/AddressBook.js)
- [js/app/delivery/AddressBook.scss](js/app/delivery/AddressBook.scss)
- [js/app/delivery/SavedAddressBox.js](js/app/delivery/SavedAddressBox.js)
- [js/app/delivery/form.js](js/app/delivery/form.js)
- [js/app/delivery/form.scss](js/app/delivery/form.scss)
- [js/app/forms/delivery.js](js/app/forms/delivery.js)
- [src/Entity/Delivery.php](src/Entity/Delivery.php)
- [src/Entity/Task.php](src/Entity/Task.php)
- [src/Entity/TaskCollection.php](src/Entity/TaskCollection.php)
- [src/Form/AddressBookType.php](src/Form/AddressBookType.php)
- [src/Form/DeliveryType.php](src/Form/DeliveryType.php)
- [src/Form/TaskType.php](src/Form/TaskType.php)
- [src/Resources/config/doctrine/Task.orm.xml](src/Resources/config/doctrine/Task.orm.xml)
- [src/Serializer/DeliveryNormalizer.php](src/Serializer/DeliveryNormalizer.php)
- [src/Serializer/TaskNormalizer.php](src/Serializer/TaskNormalizer.php)
- [templates/delivery/form.html.twig](templates/delivery/form.html.twig)
- [templates/form/address_book.html.twig](templates/form/address_book.html.twig)
- [templates/form/delivery.html.twig](templates/form/delivery.html.twig)

</details>



The Delivery and Task System is the core component of CoopCycle that manages the entire delivery workflow, from creation to completion. This system handles task assignment, scheduling, tracking, and completion for all delivery operations. For information about the overall order process that leads to deliveries, see [Order Management](#3.1).

## Data Model Overview

The delivery system is built around two primary entities: **Task** and **Delivery**. A delivery consists of multiple tasks (at minimum a pickup and a dropoff), while tasks are the individual operations performed by couriers.

```mermaid
classDiagram
    direction LR
    class Task {
        +id
        +type: PICKUP|DROPOFF
        +status: TODO|DOING|FAILED|DONE|CANCELLED
        +address
        +doneAfter: DateTime
        +doneBefore: DateTime
        +comments: string
        +assignedTo: User
        +weight: integer
        +doorstep: boolean
        +packages: Collection
        +previous: Task
        +next: Task
        +group: TaskGroup
    }
    
    class Delivery {
        +id
        +store: Store
        +tasks: Collection<Task>
        +vehicle: string
        +order: Order
    }
    
    class Store {
        +id
        +name
        +address
        +timeSlot
    }
    
    class TaskEvent {
        +id
        +name
        +data
        +createdAt
    }
    
    class TaskGroup {
        +id
        +name
        +tasks: Collection<Task>
    }
    
    class TaskImage {
        +id
        +task: Task
        +path: string
    }
    
    class Package {
        +id
        +name
        +type
        +quantity
    }
    
    Delivery "1" *-- "2..*" Task : contains
    Task "0..*" --o "0..1" TaskGroup : belongsTo
    Task "1" *-- "0..*" TaskEvent : has
    Task "1" *-- "0..*" TaskImage : has
    Task "0..1" --> "0..1" Task : previous/next
    Task "0..*" --o "0..1" Store : associatedWith
    Task "0..*" *-- "0..*" Package : contains
    Delivery "0..*" --o "0..1" Store : belongsTo
```

Sources: [src/Entity/Task.php](), [src/Entity/Delivery.php](), [src/Resources/config/doctrine/Task.orm.xml]()

### Task Entity

The `Task` entity represents a single task in the delivery process. Tasks are primarily of two types:

- **PICKUP**: Collection of items from a source location
- **DROPOFF**: Delivery of items to a destination location

Tasks have a lifecycle represented by status values:

- **TODO**: Task is created but not yet started
- **DOING**: Task is in progress (courier has started the task)
- **DONE**: Task is successfully completed
- **FAILED**: Task could not be completed
- **CANCELLED**: Task was cancelled

Tasks contain important fields:

- `doneAfter`/`doneBefore`: Time window when the task should be performed
- `address`: The location where the task is to be performed
- `assignedTo`: The courier assigned to the task
- `weight`: Weight of packages (in grams)
- `doorstep`: Whether the task requires doorstep delivery
- `previous`/`next`: For connecting sequential tasks

Sources: [src/Entity/Task.php](), [features/tasks.feature]()

### Delivery Entity

The `Delivery` entity represents a complete delivery operation, which consists of at least two tasks (one pickup and one dropoff). Key properties include:

- `tasks`: Collection of Task entities that comprise the delivery
- `store`: The store associated with the delivery (if applicable)
- `vehicle`: Type of vehicle used (bike, cargo_bike)
- `order`: Associated Order entity (if the delivery was generated from an order)

The `Delivery` class extends `TaskCollection` and provides methods to manage the series of tasks that make up a delivery.

Sources: [src/Entity/Delivery.php]()

## Task Workflow

The task workflow follows a state machine pattern, tracking tasks from creation through completion.

```mermaid
stateDiagram-v2
    [*] --> TODO: create
    TODO --> DOING: start
    DOING --> DONE: complete
    DOING --> FAILED: fail
    TODO --> CANCELLED: cancel
    FAILED --> TODO: reschedule
    CANCELLED --> TODO: reschedule
    DONE --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

Sources: [src/Entity/Task.php](), [features/tasks.feature]()

### Task Assignment

Tasks are assigned to couriers either by dispatchers or through self-assignment:

1. **Dispatcher Assignment**: Administrators can assign tasks to any courier
2. **Self-Assignment**: Couriers can assign unassigned tasks to themselves
3. **Bulk Assignment**: Multiple tasks can be assigned at once

```mermaid
sequenceDiagram
    participant Dispatcher
    participant System
    participant Courier
    
    Note over Dispatcher,Courier: Task Assignment Flow
    
    alt Dispatcher Assignment
        Dispatcher->>System: PUT /api/tasks/{id}/assign with username
        System->>System: Validate assignment
        System->>Courier: Assign task
    else Self-Assignment
        Courier->>System: PUT /api/tasks/{id}/assign (empty body)
        System->>System: Validate assignment
        System->>Courier: Assign task
    end
    
    Courier->>System: PUT /api/tasks/{id}/start
    System->>System: Change status to DOING
    
    alt Task Completed
        Courier->>System: PUT /api/tasks/{id}/done
        System->>System: Change status to DONE
    else Task Failed
        Courier->>System: PUT /api/tasks/{id}/failed
        System->>System: Change status to FAILED
        System->>System: Record failure reason
    end
```

Sources: [features/dispatch.feature](), [src/Entity/Task.php:744-761]()

### Task Completion

When a courier completes a task, they must mark it as done or failed:

1. **Done**: The task was successfully completed
   - Can include additional information like contact name
   - Can include images of delivered items
   
2. **Failed**: The task could not be completed
   - Requires a failure reason (e.g., "DAMAGED")
   - Can include notes explaining the failure

Tasks must be completed in sequence - a courier cannot mark a dropoff as done before completing the pickup task.

Sources: [features/tasks.feature:362-476](), [features/tasks.feature:674-729]()

## Delivery Creation

Deliveries can be created through several flows:

1. **Manual creation** via the admin interface
2. **API-based creation** via OAuth clients
3. **From an Order** in the e-commerce system

```mermaid
flowchart TD
    subgraph "Creation Methods"
        adminForm["Admin Form Interface"]
        apiClient["API Client (OAuth)"]
        orderSystem["Order System"]
    end
    
    subgraph "Delivery Processing"
        createDelivery["Create Delivery Entity"]
        createTasks["Create Tasks (Pickup/Dropoff)"]
        setAddresses["Set Task Addresses"]
        setTimeWindows["Set Time Windows"]
        calculatePrice["Calculate Delivery Price"]
        saveDelivery["Save Delivery"]
    end
    
    adminForm --> createDelivery
    apiClient --> createDelivery
    orderSystem --> createDelivery
    
    createDelivery --> createTasks
    createTasks --> setAddresses
    setAddresses --> setTimeWindows
    setTimeWindows --> calculatePrice
    calculatePrice --> saveDelivery
```

Sources: [src/Form/DeliveryType.php](), [features/deliveries.feature]()

### Delivery Form Interface

The delivery form is a complex component that handles:

1. Address selection (with geocoding)
2. Time window selection
3. Package and weight information
4. Price calculation

The form supports multi-step deliveries with multiple dropoff points and can handle recurring deliveries.

Sources: [templates/delivery/form.html.twig](), [js/app/forms/delivery.js](), [js/app/components/delivery-form/DeliveryForm.js]()

## Time Slots and Scheduling

Tasks are scheduled within time windows defined by:

1. `doneAfter` (earlier time)
2. `doneBefore` (later time)

Stores can configure time slots that define available delivery windows:

```mermaid
gantt
    title Sample Delivery Time Slots
    dateFormat  HH:mm
    axisFormat %H:%M
    
    section Monday-Friday
    Morning Slot      :09:00, 12:00
    Afternoon Slot    :14:00, 18:00
    
    section Saturday
    Saturday Slot     :10:00, 16:00
    
    section Sunday
    Closed            :00:00, 00:00
```

The system supports:

1. **Fixed time slots**: Predefined time ranges for deliveries
2. **Custom time windows**: Arbitrary time windows for specific deliveries
3. **Store-specific configurations**: Each store can have its own allowed time slots

Sources: [js/app/components/delivery-form/TimeSlotPicker.js](), [features/stores.feature:219-279]()

## Task Assignment and Dispatch System

The dispatch system allows administrators to organize and assign tasks to couriers.

```mermaid
flowchart TD
    subgraph "Dispatch System"
        taskLists["Task Lists (By Date)"]
        courierAssignment["Courier Assignment"]
        optimization["Route Optimization"]
        tracking["Delivery Tracking"]
    end
    
    subgraph "Courier App"
        viewTasks["View Assigned Tasks"]
        updateStatus["Update Task Status"]
        navigation["Navigation/Routing"]
        communication["Communication"]
    end
    
    taskLists --> courierAssignment
    courierAssignment --> optimization
    optimization --> tracking
    
    courierAssignment --> viewTasks
    viewTasks --> updateStatus
    updateStatus --> tracking
    navigation --> updateStatus
```

Key features include:

1. **Task Lists**: Grouping of tasks by courier and date
2. **Route Optimization**: Suggesting optimal task sequences
3. **Real-time Tracking**: Monitoring courier progress
4. **Multi-drop Support**: Handling deliveries with multiple dropoff points

Sources: [features/dispatch.feature](), [src/Entity/TaskCollection.php]()

## Package Management

Tasks can include package information:

1. **Package Types**: Different standardized package types (e.g., small, medium, large)
2. **Quantity**: Number of packages of each type
3. **Weight**: Total weight of packages (in grams)

```mermaid
classDiagram
    class Task {
        +weight: integer
        +getPackages()
        +addPackageWithQuantity()
    }
    
    class TaskPackage {
        +quantity: integer
    }
    
    class Package {
        +name: string
        +type: string
        +volumePerPackage: float
        +shortCode: string
    }
    
    Task "1" o-- "0..*" TaskPackage : contains
    TaskPackage "0..*" o-- "1" Package : references
```

Package information affects:
- Task display in the interface
- Pricing calculations
- Courier capacity planning

Sources: [features/deliveries.feature:206-295](), [features/deliveries.feature:316-437](), [js/app/components/delivery-form/Packages.js]()

## API Endpoints

The delivery system exposes a RESTful API for integration with external systems.

### Task API Endpoints

| Method | Endpoint                      | Description                    |
|--------|-------------------------------|--------------------------------|
| GET    | `/api/tasks`                  | List tasks                     |
| GET    | `/api/tasks/{id}`             | Get task details               |
| PUT    | `/api/tasks/{id}/start`       | Mark task as started           |
| PUT    | `/api/tasks/{id}/done`        | Mark task as done              |
| PUT    | `/api/tasks/{id}/failed`      | Mark task as failed            |
| PUT    | `/api/tasks/{id}/assign`      | Assign task to courier         |
| PUT    | `/api/tasks/{id}/unassign`    | Unassign task from courier     |
| PUT    | `/api/tasks/assign`           | Bulk assign tasks              |
| GET    | `/api/tasks/{id}/events`      | Get task events                |
| GET    | `/api/me/tasks/{date}`        | Get courier's tasks for a date |

### Delivery API Endpoints

| Method | Endpoint                      | Description                    |
|--------|-------------------------------|--------------------------------|
| GET    | `/api/deliveries`             | List deliveries                |
| GET    | `/api/deliveries/{id}`        | Get delivery details           |
| POST   | `/api/deliveries`             | Create new delivery            |
| PUT    | `/api/deliveries/{id}/pick`   | Mark delivery as picked up     |
| PUT    | `/api/deliveries/{id}/drop`   | Mark delivery as dropped off   |
| DELETE | `/api/deliveries/{id}`        | Cancel delivery                |
| GET    | `/api/stores/{id}/deliveries` | Get store deliveries           |

Sources: [src/Entity/Task.php:68-321](), [src/Entity/Delivery.php:40-184]()

## Integration with External Systems

The delivery system can integrate with external delivery management platforms such as Urbantz, providing:

1. **Webhook Support**: Receiving delivery tasks from external systems
2. **Status Synchronization**: Updating task status in both systems
3. **Barcode Integration**: Scanning and validation of package barcodes

Sources: [features/urbantz.feature]()

## Technical Implementation Details

### Task Normalization

The system includes custom normalizers for API responses:

- `TaskNormalizer`: Handles conversion of Task entities to JSON-LD format
- `DeliveryNormalizer`: Handles conversion of Delivery entities to JSON-LD format

These normalizers add:
- Tracking URLs
- Package information
- Task relationships
- Barcode data

Sources: [src/Serializer/TaskNormalizer.php](), [src/Serializer/DeliveryNormalizer.php]()

### Frontend Components

The delivery system includes React components for the user interface:

1. **DeliveryForm**: Main form component for creating/editing deliveries
2. **AddressBook**: Component for selecting and managing addresses
3. **TaskDateTime**: Component for selecting time windows
4. **Map**: Component for visualizing delivery routes
5. **Packages**: Component for managing package information

Sources: [js/app/components/delivery-form/DeliveryForm.js](), [js/app/delivery/AddressBook.js](), [js/app/components/delivery-form/Task.js]()

## Map Integration and Route Optimization

The system integrates with mapping services to:

1. Display delivery routes on a map
2. Calculate optimal routes between tasks
3. Estimate delivery times and distances
4. Track courier locations in real-time

```mermaid
flowchart LR
    subgraph "Mapping Components"
        osrm["OSRM Routing Engine"]
        leaflet["Leaflet Map Library"]
        geocoder["Geocoding Service"]
    end
    
    subgraph "Delivery Features"
        routePlanning["Route Planning"]
        distanceCalculation["Distance Calculation"]
        timeEstimation["Time Estimation"]
        visualization["Route Visualization"]
    end
    
    geocoder --> routePlanning
    osrm --> routePlanning
    osrm --> distanceCalculation
    osrm --> timeEstimation
    leaflet --> visualization
    routePlanning --> visualization
```

Sources: [js/app/delivery/form.js:21-54](), [js/app/components/delivery-form/Map.js]()

---

# Page: Restaurant Management

# Restaurant Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DoctrineMigrations/Version20170504105009.php](app/DoctrineMigrations/Version20170504105009.php)
- [app/DoctrineMigrations/Version20200624115806.php](app/DoctrineMigrations/Version20200624115806.php)
- [app/DoctrineMigrations/Version20210831123452.php](app/DoctrineMigrations/Version20210831123452.php)
- [app/DoctrineMigrations/Version20220125114839.php](app/DoctrineMigrations/Version20220125114839.php)
- [app/DoctrineMigrations/Version20240612162133.php](app/DoctrineMigrations/Version20240612162133.php)
- [app/DoctrineMigrations/Version20240625145913.php](app/DoctrineMigrations/Version20240625145913.php)
- [assets/react/controllers/Store/TimeSlot.jsx](assets/react/controllers/Store/TimeSlot.jsx)
- [src/Action/Me.php](src/Action/Me.php)
- [src/Api/State/RestaurantProvider.php](src/Api/State/RestaurantProvider.php)
- [src/Entity/ApiApp.php](src/Entity/ApiApp.php)
- [src/Entity/LocalBusiness.php](src/Entity/LocalBusiness.php)
- [src/Entity/Store.php](src/Entity/Store.php)
- [src/Entity/StoreTimeSlot.php](src/Entity/StoreTimeSlot.php)
- [src/EventListener/RestaurantFilterConfigurator.php](src/EventListener/RestaurantFilterConfigurator.php)
- [src/Form/LocalBusinessType.php](src/Form/LocalBusinessType.php)
- [src/Form/PaymentGateway/PaygreenType.php](src/Form/PaymentGateway/PaygreenType.php)
- [src/Form/RestaurantType.php](src/Form/RestaurantType.php)
- [src/Form/StoreType.php](src/Form/StoreType.php)
- [src/Paygreen/EnvironmentFactory.php](src/Paygreen/EnvironmentFactory.php)
- [src/Payment/GatewayResolver.php](src/Payment/GatewayResolver.php)
- [src/Resources/config/doctrine/ApiApp.orm.xml](src/Resources/config/doctrine/ApiApp.orm.xml)
- [src/Resources/config/doctrine/LocalBusiness.orm.xml](src/Resources/config/doctrine/LocalBusiness.orm.xml)
- [src/Resources/config/doctrine/Store.orm.xml](src/Resources/config/doctrine/Store.orm.xml)
- [src/Resources/config/doctrine/StoreTimeSlot.orm.xml](src/Resources/config/doctrine/StoreTimeSlot.orm.xml)
- [src/Security/ApiKeyManager.php](src/Security/ApiKeyManager.php)
- [src/Security/Authentication/Token/ApiKeyToken.php](src/Security/Authentication/Token/ApiKeyToken.php)
- [src/Security/TokenStoreExtractor.php](src/Security/TokenStoreExtractor.php)
- [src/Sylius/Taxation/TaxesInitializer.php](src/Sylius/Taxation/TaxesInitializer.php)
- [src/Twig/CoopCycleExtension.php](src/Twig/CoopCycleExtension.php)
- [src/Twig/LocalBusinessRuntime.php](src/Twig/LocalBusinessRuntime.php)
- [src/Twig/SettingResolver.php](src/Twig/SettingResolver.php)
- [src/Utils/SortableRestaurantIterator.php](src/Utils/SortableRestaurantIterator.php)
- [templates/admin/_partials/paygreen.html.twig](templates/admin/_partials/paygreen.html.twig)
- [templates/order/receipt.pdf.twig](templates/order/receipt.pdf.twig)
- [templates/restaurant/form/_partials/payment.html.twig](templates/restaurant/form/_partials/payment.html.twig)
- [templates/restaurant/index.html.twig](templates/restaurant/index.html.twig)
- [templates/store/form/_partials/settings.html.twig](templates/store/form/_partials/settings.html.twig)

</details>



This document details the Restaurant Management system in CoopCycle, covering how restaurants and stores are modeled, configured, and managed within the platform. For information about order processing, see [Order Management](#3.1), and for delivery-related topics, see [Delivery and Task System](#3.2).

## 1. Restaurant Data Model

The Restaurant Management system is built around the `LocalBusiness` entity, which serves as the base class for food establishments (restaurants) and retail stores. This hierarchical structure allows for shared functionality while accommodating type-specific features.

```mermaid
classDiagram
    class BaseLocalBusiness {
        +name: string
        +description: text
        +enabled: boolean
    }
    
    class LocalBusiness {
        +id: int
        +type: string
        +address: Address
        +businessAddress: Address
        +enabled: boolean
        +contract: Contract
        +servesCuisine: Collection~Cuisine~
        +owners: Collection~User~
        +products: Collection~Product~
        +productOptions: Collection~ProductOption~
        +fulfillmentMethods: Collection~FulfillmentMethod~
        +closingRules: Collection~ClosingRule~
        +openingHours: array
        +getType()
        +isEnabled()
        +setEnabled()
    }
    
    class Store {
        +pricingRuleSet: PricingRuleSet
        +packageSet: PackageSet
        +timeSlot: TimeSlot
        +prefillPickupAddress: boolean
        +weightRequired: boolean
        +packagesRequired: boolean
        +multiDropEnabled: boolean
        +timeSlots: Collection~StoreTimeSlot~
    }
    
    class Restaurant~Marker Interface~ {
        ~Represented by LocalBusiness with type=FoodEstablishment~
    }
    
    class Address {
        +streetAddress: string
        +geo: GeoCoordinates
    }
    
    class FulfillmentMethod {
        +type: string~"delivery"|"collection"~
        +enabled: boolean
        +minimumAmount: int
        +openingHours: array
        +closingRules: Collection
    }
    
    BaseLocalBusiness <|-- LocalBusiness
    LocalBusiness <|-- Store
    LocalBusiness --|> Restaurant
    LocalBusiness "1" --> "1" Address
    LocalBusiness "1" --> "0..1" Address : businessAddress
    LocalBusiness "1" *-- "n" FulfillmentMethod
```

Sources: [src/Entity/LocalBusiness.php:128-1172](), [src/Entity/Store.php:77-635](), [src/Resources/config/doctrine/LocalBusiness.orm.xml:3-282](), [src/Resources/config/doctrine/Store.orm.xml:3-118]()

### 1.1. Restaurant vs Store

In CoopCycle, both restaurants and retail stores are represented by the `LocalBusiness` entity, differentiated by their `type` property:

- **Restaurants**: Use `FoodEstablishment` enum values (RESTAURANT, FAST_FOOD, etc.)
- **Stores**: Use `Store` enum values (RETAIL, GROCERY, etc.)

Both share common attributes like name, address, and opening hours, but have type-specific behaviors and settings.

```mermaid
flowchart TD
    subgraph "LocalBusiness Hierarchy"
        lb["LocalBusiness"]
        
        subgraph "Food Establishments (Restaurants)"
            restaurant["RESTAURANT"]
            fastfood["FAST_FOOD"]
            cafe["CAFE"]
        end
        
        subgraph "Stores"
            retail["RETAIL"]
            grocery["GROCERY"]
            convenience["CONVENIENCE"]
        end
        
        lb --> restaurant
        lb --> fastfood
        lb --> cafe
        lb --> retail
        lb --> grocery
        lb --> convenience
    end
```

Sources: [src/Entity/LocalBusiness.php:150-170](), [src/Entity/LocalBusiness.php:685-693](), [src/Form/LocalBusinessType.php:39-62]()

## 2. Restaurant Configuration

Restaurants in CoopCycle have numerous configuration options to control their functionality, appearance, and business rules.

### 2.1. Basic Configuration

Core settings define the restaurant's identity and basic functionality:

| Setting | Description | Entity Property |
|---------|-------------|----------------|
| Name | Restaurant's display name | `name` |
| Description | Restaurant description (supports markdown) | `description` |
| Legal Name | Legal business name | `legalName` |
| Type | Restaurant type (RESTAURANT, FAST_FOOD, etc.) | `type` |
| Enabled | Whether restaurant is active and visible | `enabled` |
| Featured | Shown in featured sections | `featured` |
| Exclusive | Exclusive restaurant marking | `exclusive` |
| Address | Physical location | `address` |
| Business Address | Alternative address for legal/business purposes | `businessAddress` |

Sources: [src/Entity/LocalBusiness.php:153-170](), [src/Form/RestaurantType.php:38-75](), [src/Form/LocalBusinessType.php:54-75]()

### 2.2. Tax and Legal Information

Restaurants can configure tax and legal information specific to their country:

```mermaid
flowchart TD
    restaurant["Restaurant Configuration"]
    taxInfo["Tax and Legal Information"]
    
    subgraph "Country-Specific Properties"
        frProps["France Properties"]
        arProps["Argentina Properties"]
        otherProps["Other Countries"]
    end
    
    restaurant --> taxInfo
    taxInfo --> frProps
    taxInfo --> arProps
    taxInfo --> otherProps
    
    frProps --> siret["SIRET"]
    frProps --> vatNumber["VAT Number"]
    frProps --> rcsNumber["RCS Number"]
    
    arProps --> cuit["CUIT"]
```

Sources: [src/Form/LocalBusinessType.php:145-166](), [src/Entity/LocalBusiness.php:149-171]()

### 2.3. Contract and Billing

Restaurants can have contract information and different billing methods:

| Setting | Description | 
|---------|-------------|
| Contract | Associated legal contract | 
| Billing Method | How the restaurant is billed (unit or percentage) |
| Auto-Accept Orders | Automatically accept incoming orders |
| Quotes Allowed | Whether custom quotes are allowed |

Sources: [src/Entity/LocalBusiness.php:232-236](), [src/Entity/LocalBusiness.php:183-184](), [src/Entity/LocalBusiness.php:1153-1171](), [src/Form/RestaurantType.php:88-99]()

## 3. Menu Management

Restaurant menus are defined through taxonomies (`Taxon` entities) that organize products.

```mermaid
flowchart TD
    restaurant["Restaurant"]
    menuTaxon["MenuTaxon"]
    sections["Menu Sections"]
    products["Products"]
    options["Product Options"]
    
    restaurant --> menuTaxon
    menuTaxon --> sections
    sections --> products
    products --> options
    
    subgraph "Menu Resolution Process"
        direction LR
        requestMenu["Request Menu"]
        checkBusiness["Check Business Context"]
        businessMenu["Get Business-specific Menu"]
        standardMenu["Get Standard Menu"]
        cacheMenu["Cache Menu"]
        renderMenu["Render Menu"]
        
        requestMenu --> checkBusiness
        checkBusiness -->|Business Account| businessMenu
        checkBusiness -->|Regular User| standardMenu
        businessMenu --> cacheMenu
        standardMenu --> cacheMenu
        cacheMenu --> renderMenu
    end
```

The menu resolution process checks if the request comes from a business account context, which may have custom menus, before falling back to the standard restaurant menu.

Sources: [templates/restaurant/index.html.twig:158-186](), [src/Twig/LocalBusinessRuntime.php:189-208]()

## 4. Fulfillment Methods

Restaurants can offer multiple fulfillment methods: delivery and/or collection (takeaway). Each method has its own configuration.

```mermaid
classDiagram
    class LocalBusiness {
        +fulfillmentMethods: Collection~FulfillmentMethod~
        +addFulfillmentMethod()
        +isFulfillmentMethodEnabled()
        +getFulfillmentMethod()
    }
    
    class FulfillmentMethod {
        +type: string
        +enabled: boolean
        +minimumAmount: int
        +orderingDelayMinutes: int
        +openingHours: array
        +isEnabled()
        +setEnabled()
    }
    
    LocalBusiness "1" *-- "n" FulfillmentMethod
```

Key configuration options for each fulfillment method:

| Option | Description |
|--------|-------------|
| Enabled | Whether the method is available |
| Minimum Amount | Minimum order total required |
| Ordering Delay | How far in advance orders must be placed |
| Opening Hours | Specific hours for this fulfillment method |

Sources: [src/Entity/LocalBusiness.php:312-314](), [src/Entity/LocalBusiness.php:760-779](), [src/Form/RestaurantType.php:42-67]()

## 5. Opening Hours and Availability

Restaurant availability is controlled through opening hours and closing rules.

```mermaid
flowchart TD
    restaurant["Restaurant"]
    openingHours["Opening Hours"]
    closingRules["Closing Rules"]
    availability["Restaurant Availability"]
    
    restaurant --> openingHours
    restaurant --> closingRules
    openingHours --> availability
    closingRules --> availability
    
    subgraph "Availability Check"
        direction LR
        checkOpen["Check isOpen()"]
        checkRules["Match Closing Rules"]
        nextOpen["Get Next Opening"]
        displayStatus["Display Status"]
        
        checkOpen -->|closed| checkRules
        checkRules -->|rule exists| closedUntil["Display Closed Until Date"]
        checkRules -->|no rule| nextOpen
        nextOpen -->|today| laterToday["Opens Later Today"]
        nextOpen -->|tomorrow| tomorrow["Opens Tomorrow"]
        nextOpen -->|future| laterDate["Opens on Future Date"]
        laterToday --> displayStatus
        tomorrow --> displayStatus
        laterDate --> displayStatus
        closedUntil --> displayStatus
    end
```

The system handles complex scenarios like:
- Regular weekly hours
- Special closing periods
- Method-specific availability (delivery vs. collection)
- Ordering delays and pre-ordering

Sources: [templates/restaurant/index.html.twig:70-117](), [src/Twig/LocalBusinessRuntime.php:76-85](), [src/Twig/LocalBusinessRuntime.php:223-233]()

## 6. Payment Integration

Restaurants can accept payments through multiple gateways:

| Gateway | Features |
|---------|----------|
| Stripe | Primary payment processor in most regions |
| Mercadopago | Used in Latin American countries |
| Paygreen | Optional sustainable payment processor |
| Cash on Delivery | Optional cash payment on delivery |

Restaurant owners can configure which payment methods they accept and connect their payment accounts.

```mermaid
flowchart TD
    restaurant["Restaurant"]
    paymentSettings["Payment Settings"]
    
    restaurant --> paymentSettings
    
    paymentSettings --> stripe["Stripe Connect"]
    paymentSettings --> mercadopago["Mercadopago"]
    paymentSettings --> paygreen["Paygreen"]
    paymentSettings --> cashOnDelivery["Cash on Delivery"]
    paymentSettings --> edenred["Edenred"]
    
    stripe --> stripeAccounts["Stripe Accounts Collection"]
    mercadopago --> mpAccount["Mercadopago Account"]
    
    subgraph "Payment Gateway Resolution"
        direction LR
        resolvePayment["Resolve Payment"]
        checkOrder["Check Order"]
        supportsPG["Supports Paygreen?"]
        checkCountry["Check Country"]
        useMP["Use Mercadopago"]
        useStripe["Use Stripe"]
        usePG["Use Paygreen"]
        
        resolvePayment --> checkOrder
        checkOrder -->|has paygreen shop id| supportsPG
        supportsPG -->|yes| usePG
        supportsPG -->|no| checkCountry
        checkCountry -->|mercadopago country| useMP
        checkCountry -->|other country| useStripe
    end
```

Sources: [src/Entity/LocalBusiness.php:419-441](), [src/Entity/LocalBusiness.php:787-795](), [src/Form/RestaurantType.php:162-194](), [templates/restaurant/form/_partials/payment.html.twig:3-47](), [src/Payment/GatewayResolver.php:9-69]()

## 7. Sustainability Features

CoopCycle offers several sustainability options for eco-conscious restaurants:

| Feature | Description | Entity Property |
|---------|-------------|----------------|
| Deposit Refund | Enable container deposit system | `depositRefundEnabled` |
| Loopeat | Integration with Loopeat reusable containers | `loopeatEnabled` |
| Vytal | Integration with Vytal reusable containers | `vytalEnabled` |
| En Boîte Le Plat | French reusable container system | `enBoitLePlatEnabled` |
| Dabba | Swiss reusable container system | `dabbaEnabled` |

These systems allow restaurants to reduce waste by using reusable packaging.

Sources: [src/Entity/LocalBusiness.php:557-582](), [src/Entity/LocalBusiness.php:668-683](), [src/Form/RestaurantType.php:125-153]()

## 8. Admin vs Restaurant Owner Interface

CoopCycle distinguishes between administrator and restaurant owner permissions:

```mermaid
flowchart TD
    user["User"]
    adminRole["ROLE_ADMIN"]
    restaurantRole["ROLE_RESTAURANT"]
    
    user -->|has role| adminRole
    user -->|has role| restaurantRole
    
    adminRole --> fullControl["Full Control"]
    restaurantRole --> limitedControl["Limited Control"]
    
    fullControl --> configureAll["Configure All Settings"]
    fullControl --> manageRestaurants["Manage All Restaurants"]
    fullControl --> manageContracts["Manage Contracts"]
    fullControl --> setPaymentPermissions["Set Payment Permissions"]
    
    limitedControl --> editOwnRestaurant["Edit Own Restaurant"]
    limitedControl --> manageMenu["Manage Menu"]
    limitedControl --> viewOrders["View Orders"]
    limitedControl --> usePaymentGateways["Use Payment Gateways"]
```

The system uses the `is_granted()` function in forms and controllers to show or hide features based on user roles.

Sources: [src/Form/RestaurantType.php:77-122](), [templates/restaurant/index.html.twig:3-4]()

## 9. Restaurant API

CoopCycle exposes restaurant data through API endpoints:

| Endpoint | Method | Description | Security |
|----------|--------|-------------|----------|
| `/restaurants/{id}` | GET | Get restaurant details | `is_granted('view', object)` |
| `/restaurants/{id}/menu` | GET | Get restaurant menu | Public |
| `/restaurants/{id}/timing` | GET | Get timing info | Public |
| `/restaurants/{id}/orders` | GET | Get restaurant orders | `is_granted('edit', object)` |
| `/restaurants` | GET | List restaurants | Public |
| `/me/restaurants` | GET | List current user's restaurants | User authenticated |

API resources use normalization groups to control which fields are exposed.

Sources: [src/Entity/LocalBusiness.php:55-128](), [src/Api/State/RestaurantProvider.php:13-37]()

## 10. Integration with Other Systems

The restaurant management system integrates with several other key components:

```mermaid
flowchart TD
    restaurant["Restaurant Management"]
    order["Order Management"]
    delivery["Delivery System"]
    payment["Payment Processing"]
    user["User Management"]
    menu["Menu Management"]
    
    restaurant --> order
    restaurant --> delivery
    restaurant --> payment
    restaurant --> user
    restaurant --> menu
    
    order --> orderRestaurant["Order-Restaurant Association"]
    delivery --> deliveryZone["Delivery Zone"]
    payment --> paymentGateways["Payment Gateway Integration"]
    user --> restaurantOwners["Restaurant Owners"]
    menu --> menuItems["Menu Items"]
```

Each restaurant interacts with orders, deliveries, payments, and users through established relationships and business logic.

Sources: [src/Entity/LocalBusiness.php:29-37](), [src/Action/Restaurant/Orders.php]()

## 11. Configuration and Settings Flow

The following diagram illustrates the configuration flow for restaurants:

```mermaid
flowchart TD
    create["Create Restaurant"]
    configure["Configure Settings"]
    publish["Publish Restaurant"]
    
    create --> basicInfo["Set Basic Information"]
    basicInfo --> address["Configure Address"]
    address --> configure
    
    configure --> setHours["Set Opening Hours"]
    configure --> setupMenu["Setup Menu"]
    configure --> configurePayment["Configure Payment"]
    configure --> setDelivery["Set Delivery Options"]
    
    setHours --> publish
    setupMenu --> publish
    configurePayment --> publish
    setDelivery --> publish
    
    publish --> enabled["Enabled = true"]
```

Sources: [src/Form/RestaurantType.php:38-75](), [src/Entity/LocalBusiness.php:365-374]()

## 12. Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Restaurant not appearing | `enabled` flag is false | Enable the restaurant |
| Menu not visible | No menu taxon or products defined | Create menu and add products |
| Can't process payments | Payment gateway not configured | Set up appropriate payment gateway |
| Delivery unavailable | Fulfillment method disabled or outside hours | Check fulfillment methods and hours |
| Order timestamps incorrect | Server timezone vs. local time | Verify timezone settings |

Sources: [templates/restaurant/index.html.twig:17-33](), [templates/restaurant/index.html.twig:74-116]()

---

# Page: Admin Dashboard

# Admin Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DoctrineMigrations/Version20201020102523.php](app/DoctrineMigrations/Version20201020102523.php)
- [assets/css/utils.scss](assets/css/utils.scss)
- [cube/OrderPerVendor.js](cube/OrderPerVendor.js)
- [js/app/dashboard/components/FiltersModalContent.js](js/app/dashboard/components/FiltersModalContent.js)
- [js/app/dashboard/components/LeafletMap.js](js/app/dashboard/components/LeafletMap.js)
- [js/app/dashboard/components/MapLayers.js](js/app/dashboard/components/MapLayers.js)
- [js/app/dashboard/components/MapProxy.js](js/app/dashboard/components/MapProxy.js)
- [js/app/dashboard/components/Navbar.js](js/app/dashboard/components/Navbar.js)
- [js/app/dashboard/components/RecurrenceRuleModalContent.js](js/app/dashboard/components/RecurrenceRuleModalContent.js)
- [js/app/dashboard/components/RightPanel.js](js/app/dashboard/components/RightPanel.js)
- [js/app/dashboard/components/SettingsModalContent.js](js/app/dashboard/components/SettingsModalContent.js)
- [js/app/dashboard/components/Task.js](js/app/dashboard/components/Task.js)
- [js/app/dashboard/components/TaskGroup.js](js/app/dashboard/components/TaskGroup.js)
- [js/app/dashboard/components/TaskList.js](js/app/dashboard/components/TaskList.js)
- [js/app/dashboard/components/TaskLists.js](js/app/dashboard/components/TaskLists.js)
- [js/app/dashboard/components/TaskModalContent.js](js/app/dashboard/components/TaskModalContent.js)
- [js/app/dashboard/components/Tour.js](js/app/dashboard/components/Tour.js)
- [js/app/dashboard/components/UnassignedTasks.js](js/app/dashboard/components/UnassignedTasks.js)
- [js/app/dashboard/components/UnassignedTours.js](js/app/dashboard/components/UnassignedTours.js)
- [js/app/dashboard/components/context-menus/TasksContextMenu.js](js/app/dashboard/components/context-menus/TasksContextMenu.js)
- [js/app/dashboard/dashboard.scss](js/app/dashboard/dashboard.scss)
- [js/app/dashboard/index.js](js/app/dashboard/index.js)
- [js/app/dashboard/redux/__tests__/utils.test.js](js/app/dashboard/redux/__tests__/utils.test.js)
- [js/app/dashboard/redux/actions.js](js/app/dashboard/redux/actions.js)
- [js/app/dashboard/redux/configReducers.js](js/app/dashboard/redux/configReducers.js)
- [js/app/dashboard/redux/handleDrag.js](js/app/dashboard/redux/handleDrag.js)
- [js/app/dashboard/redux/middlewares.js](js/app/dashboard/redux/middlewares.js)
- [js/app/dashboard/redux/reducers.js](js/app/dashboard/redux/reducers.js)
- [js/app/dashboard/redux/selectors.js](js/app/dashboard/redux/selectors.js)
- [js/app/dashboard/redux/settingsReducers.js](js/app/dashboard/redux/settingsReducers.js)
- [js/app/dashboard/redux/store.js](js/app/dashboard/redux/store.js)
- [js/app/dashboard/redux/uiReducers.js](js/app/dashboard/redux/uiReducers.js)
- [js/app/dashboard/redux/utils.js](js/app/dashboard/redux/utils.js)
- [js/shared/src/logistics/redux/actions.js](js/shared/src/logistics/redux/actions.js)
- [js/shared/src/logistics/redux/selectors.js](js/shared/src/logistics/redux/selectors.js)
- [js/shared/src/logistics/redux/uiReducers.js](js/shared/src/logistics/redux/uiReducers.js)
- [src/Action/Restaurant/Deliveries.php](src/Action/Restaurant/Deliveries.php)
- [src/Action/Restaurant/Orders.php](src/Action/Restaurant/Orders.php)
- [src/Api/Filter/OrderStoreFilter.php](src/Api/Filter/OrderStoreFilter.php)
- [src/Controller/AdminController.php](src/Controller/AdminController.php)
- [src/Controller/DashboardController.php](src/Controller/DashboardController.php)
- [src/Controller/Utils/AdminDashboardTrait.php](src/Controller/Utils/AdminDashboardTrait.php)
- [src/Controller/Utils/DeliveryTrait.php](src/Controller/Utils/DeliveryTrait.php)
- [src/Controller/Utils/OrderTrait.php](src/Controller/Utils/OrderTrait.php)
- [src/Controller/Utils/RestaurantTrait.php](src/Controller/Utils/RestaurantTrait.php)
- [src/Controller/Utils/StoreTrait.php](src/Controller/Utils/StoreTrait.php)
- [src/Entity/Sylius/OrderRepository.php](src/Entity/Sylius/OrderRepository.php)
- [src/Entity/Sylius/OrderView.php](src/Entity/Sylius/OrderView.php)
- [src/Pricing/OrderDuplicate.php](src/Pricing/OrderDuplicate.php)
- [src/Pricing/PricingManager.php](src/Pricing/PricingManager.php)
- [src/Resources/config/routing/admin.yml](src/Resources/config/routing/admin.yml)
- [src/Utils/RestaurantStats.php](src/Utils/RestaurantStats.php)
- [templates/admin/dashboard_iframe.html.twig](templates/admin/dashboard_iframe.html.twig)
- [templates/restaurant/stats.html.twig](templates/restaurant/stats.html.twig)
- [templates/store/deliveries/beta_new.html.twig](templates/store/deliveries/beta_new.html.twig)
- [templates/store/layout.html.twig](templates/store/layout.html.twig)
- [templates/store/orders_saved.html.twig](templates/store/orders_saved.html.twig)

</details>



The Admin Dashboard is the central control system for platform operators in CoopCycle. It provides a comprehensive interface for managing tasks, orders, deliveries, restaurants, and users. This document describes the Admin Dashboard components, features, and workflows.

For information about order management specifics, see [Order Management](#3.1). For delivery system details, see [Delivery and Task System](#3.2).

## 1. Overview and Purpose

The Admin Dashboard serves as the operational nerve center for dispatchers and administrators, enabling them to coordinate deliveries, monitor couriers, and manage platform activities in real-time.

```mermaid
flowchart TD
    subgraph "Admin Dashboard"
        direction LR
        map["Interactive Map"]
        tasks["Task Management"]
        couriers["Courier Management"]
        orders["Order Management"]
        restaurants["Restaurant Management"]
        users["User Management"]
        deliveries["Delivery Management"]
        reporting["Reporting"]
    end
    
    map ---|"Displays"| tasks
    map ---|"Tracks"| couriers
    tasks ---|"Assigned to"| couriers
    orders ---|"Creates"| tasks
    tasks ---|"Fulfills"| deliveries
    restaurants ---|"Creates"| orders
    users ---|"Contains"| couriers
    deliveries ---|"Analyzed in"| reporting
```

Sources: [src/Controller/AdminController.php:147-149](), [js/app/dashboard/index.js:1-234]()

## 2. Dashboard Interface Structure

The Admin Dashboard is structured as a split-view interface with an interactive map on the left side and management panels on the right side.

```mermaid
flowchart TB
    dashboard["Dashboard Interface"]
    navbar["Navigation Bar"]
    splitView["Split View"]
    map["Interactive Map"]
    rightPanel["Right Panel"]
    taskLists["Task Lists"]
    unassignedTasks["Unassigned Tasks"]
    
    dashboard --> navbar
    dashboard --> splitView
    splitView --> map
    splitView --> rightPanel
    rightPanel --> taskLists
    rightPanel --> unassignedTasks
    
    modals["Modal Windows"]
    dashboard --> modals
    modals --> taskModal["Task Modal"]
    modals --> filterModal["Filters Modal"]
    modals --> importModal["Import Modal"]
    modals --> settingsModal["Settings Modal"]
```

Sources: [js/app/dashboard/index.js:142-185](), [js/app/dashboard/components/RightPanel.js:1-4]()

### 2.1 Split Panel Layout

The dashboard uses a split panel layout with a resizable divider. The left panel contains the map interface (approximately 75% by default), and the right panel (approximately 25% by default) contains task management components.

```javascript
<Split
  sizes={[ 75, 25 ]}
  style={{ display: 'flex', width: '100%', height: '100%' }}
  onDrag={ sizes => store.dispatch(updateRightPanelSize(sizes[1])) }
  onDragEnd={ () => mapRef.current.invalidateSize() }>
```

Sources: [js/app/dashboard/index.js:152-156](), [js/app/dashboard/dashboard.scss:1-205]()

### 2.2 Navigation Bar

The navigation bar provides access to date selection, filters, and other global controls. It includes:

- Date selection controls for viewing tasks on specific dates
- Search functionality for finding tasks
- Filters button for adjusting visibility settings
- Settings access

Sources: [js/app/dashboard/dashboard.scss:15-20](), [js/app/dashboard/index.js:148-150]()

## 3. Task Management

The core functionality of the Admin Dashboard revolves around task management, allowing dispatchers to create, assign, and monitor delivery tasks.

### 3.1 Task Representation

Tasks represent individual pickup or dropoff operations. Each task is displayed with the following information:

- Task ID and order number (if applicable)
- Address information
- Time window (after/before times)
- Status indicators (TODO, DOING, DONE, FAILED, CANCELED)
- Assignment status
- Tags and other metadata

```mermaid
classDiagram
    class Task {
        +id: number
        +type: enum[PICKUP, DROPOFF]
        +status: enum[TODO, DOING, DONE, FAILED, CANCELLED]
        +address: Address
        +after: DateTime
        +before: DateTime
        +doneAfter: DateTime
        +doneBefore: DateTime
        +comments: string
        +assignedTo: string
        +tags: Tag[]
        +weight: number
        +volumeUnits: number
        +previous: Task
        +next: Task
        +group: TaskGroup
    }
    
    class Address {
        +streetAddress: string
        +geo: GeoCoordinates
        +contactName: string
        +telephone: string
    }
```

Sources: [js/app/dashboard/components/Task.js:1-404](), [src/Entity/Task.php]()

### 3.2 Unassigned Tasks Panel

The unassigned tasks panel displays tasks that haven't been assigned to any courier. Tasks can be:

- Filtered and sorted
- Grouped by various criteria
- Assigned to couriers via drag-and-drop
- Organized into task groups

Tasks can be sorted or filtered by:
- Time window
- Pickup/dropoff type
- Organization name
- Tags
- Status

Sources: [js/app/dashboard/components/UnassignedTasks.js:1-211](), [js/app/dashboard/redux/selectors.js:129-173]()

### 3.3 Task Lists

Task lists represent collections of tasks assigned to a specific courier. They display:

- Courier information
- Assigned tasks in sequence
- Progress indicators
- Route optimization controls

```mermaid
flowchart TD
    taskLists["Task Lists Panel"]
    taskList["Task List (Per Courier)"]
    progressBar["Progress Bar"]
    polylineToggle["Polyline Toggle"]
    optimizeButton["Optimize Button"]
    tasksContainer["Assigned Tasks Container"]
    
    taskLists --> taskList
    taskList --> progressBar
    taskList --> polylineToggle
    taskList --> optimizeButton
    taskList --> tasksContainer
```

Sources: [js/app/dashboard/components/TaskList.js:1-311](), [js/app/dashboard/redux/selectors.js:15-30]()

### 3.4 Task Actions

Tasks can be manipulated through various actions:

- **Create**: Add new task manually
- **Assign**: Assign task to a courier
- **Unassign**: Remove task from courier
- **Reorder**: Change task sequence within a courier's list
- **Complete/Fail**: Mark task as done or failed
- **Cancel/Restore**: Cancel task or restore canceled task
- **Group**: Create or add to task groups
- **Reschedule**: Move task to different time
- **Move to next day**: Postpone task to next day

Sources: [js/app/dashboard/components/TaskModalContent.js:1-165](), [js/app/dashboard/redux/actions.js:601-772]()

## 4. Map Interface

The interactive map is a central component of the Admin Dashboard, providing spatial visualization of tasks and couriers.

### 4.1 Map Features

- Displays tasks as markers with color coding by status and type
- Shows real-time courier positions
- Visualizes routes as polylines
- Supports clustering for dense areas
- Enables drag-and-drop assignment of tasks
- Provides task details on marker click

```mermaid
flowchart TD
    map["Map Interface"]
    taskMarkers["Task Markers"]
    courierMarkers["Courier Position Markers"]
    polylines["Route Polylines"]
    clusters["Task Clusters"]
    
    map --> taskMarkers
    map --> courierMarkers
    map --> polylines
    map --> clusters
    
    taskMarkers --> pickupMarkers["Pickup Markers"]
    taskMarkers --> dropoffMarkers["Dropoff Markers"]
    
    courierMarkers --> onlineMarkers["Online Couriers"]
    courierMarkers --> offlineMarkers["Offline Couriers"]
```

Sources: [js/app/dashboard/components/MapProxy.js:1-439](), [js/app/dashboard/components/LeafletMap.js:1-32]()

### 4.2 Task Assignment via Map

The map supports interactive task assignment through:

- Clicking and dragging tasks to couriers
- Linking tasks by connecting markers
- Area selection for batch operations
- Context menu for advanced actions

Sources: [js/app/dashboard/components/MapProxy.js:178-269](), [js/app/dashboard/redux/handleDrag.js:1-69]()

## 5. Courier Management

The Admin Dashboard provides tools for managing and monitoring couriers.

### 5.1 Courier Task Lists

Each courier has a dedicated task list panel showing:

- Courier identification
- Progress indicators for assigned tasks
- Task sequence
- Route visualization toggle
- Vehicle and capacity information

Sources: [js/app/dashboard/components/TaskList.js:122-203](), [js/app/dashboard/components/TasksContextMenu.js:1-60]()

### 5.2 Route Optimization

The dashboard provides route optimization capabilities:

- Automatic sequencing of tasks for efficient routing
- Optimal task distribution among couriers
- Route visualization with polylines
- Distance and duration estimates

Sources: [js/app/dashboard/redux/actions.js:955-983](), [js/app/dashboard/components/TaskList.js:232-251]()

### 5.3 Courier Tracking

Real-time courier tracking features include:

- Position display on map
- Online/offline status indicators
- Last seen timestamps
- Activity history

Sources: [js/app/dashboard/components/MapProxy.js:381-432](), [js/app/dashboard/redux/actions.js:499-505]()

## 6. Order Management

The Admin Dashboard provides a comprehensive interface for managing orders.

### 6.1 Order Listing

Orders can be listed, filtered, and searched with:

- Pagination controls
- Status filters
- Search functionality
- Date range selection

Sources: [src/Controller/AdminController.php:212-248](), [src/Controller/AdminController.php:285-394]()

### 6.2 Order Details

Detailed order information includes:

- Customer details
- Order items
- Payment status
- Delivery information
- Order history

The Admin Dashboard allows administrators to:
- Accept or refuse orders
- Fulfill orders
- Cancel orders
- Process refunds
- Send payment links

Sources: [src/Controller/AdminController.php:285-394](), [src/Controller/Utils/OrderTrait.php]()

### 6.3 Foodtech Dashboard

A specialized dashboard for food delivery operations includes:

- Real-time order monitoring
- Preparation delay settings
- Restaurant coordination
- Pickup and delivery tracking

Sources: [src/Controller/AdminController.php:396-447]()

## 7. User Management

The Admin Dashboard provides tools for managing platform users.

### 7.1 User Listing

Users can be listed, filtered, and managed with:

- Pagination controls
- Role filters
- Activity indicators
- Order history

Sources: [src/Controller/AdminController.php:449-546](), [src/Controller/AdminController.php:596-638]()

### 7.2 User Invitations

New users can be invited to the platform with:

- Email-based invitations
- Role assignment
- Restaurant/store assignment

Sources: [src/Controller/AdminController.php:549-623](), [src/Controller/Utils/StoreTrait.php:96-158]()

### 7.3 User Editing

User details that can be edited include:

- Roles and permissions
- Associated restaurants/stores
- Account status

Sources: [src/Controller/AdminController.php:625-696](), [src/Controller/AdminController.php:698-715]()

## 8. Delivery Management

The Admin Dashboard provides tools for managing deliveries.

### 8.1 Delivery Listing

Deliveries can be listed, filtered, and searched with:

- Date range filters
- Store/restaurant filters
- Status indicators
- Search functionality

```mermaid
flowchart LR
    deliveries["Deliveries List"]
    filters["Filter Controls"]
    searchBox["Search Box"]
    dateRange["Date Range Picker"]
    deliveryDetails["Delivery Details"]
    importExport["Import/Export Tools"]
    
    deliveries --> filters
    deliveries --> searchBox
    deliveries --> dateRange
    deliveries --> deliveryDetails
    deliveries --> importExport
    
    deliveryDetails --> tasks["Associated Tasks"]
    deliveryDetails --> order["Associated Order"]
    deliveryDetails --> store["Associated Store"]
```

Sources: [src/Controller/AdminController.php:750-899](), [src/Controller/Utils/StoreTrait.php:620-712]()

### 8.2 Delivery Creation and Import

Deliveries can be created manually or imported in bulk:

- Manual creation form
- CSV import functionality
- Recurrence rule-based creation
- Store-specific creation

Sources: [src/Controller/Utils/StoreTrait.php:286-382](), [src/Controller/Utils/StoreTrait.php:637-652]()

## 9. Technical Architecture

The Admin Dashboard is built using a modern web architecture.

### 9.1 Frontend Architecture

```mermaid
flowchart TD
    app["Dashboard App"]
    store["Redux Store"]
    components["React Components"]
    mapComponents["Map Components"]
    modals["Modal Components"]
    contextMenus["Context Menu Components"]
    
    app --> store
    app --> components
    components --> mapComponents
    components --> modals
    components --> contextMenus
    
    store --> actions["Redux Actions"]
    store --> reducers["Redux Reducers"]
    store --> selectors["Redux Selectors"]
    store --> middleware["Redux Middleware"]
    
    actions --> api["API Client"]
    api --> backend["Backend API"]
```

The frontend is built using:
- React for UI components
- Redux for state management
- Leaflet for map visualizations
- WebSockets for real-time updates

Key frontend files:
- `js/app/dashboard/index.js`: Main application entry point
- `js/app/dashboard/redux/actions.js`: Redux actions
- `js/app/dashboard/components/`: React components

Sources: [js/app/dashboard/index.js:1-234](), [js/app/dashboard/redux/actions.js:1-1072](), [js/app/dashboard/components/Task.js:1-404]()

### 9.2 Backend Integration

The Admin Dashboard interfaces with backend services through:

- REST API endpoints
- WebSocket connections for real-time updates
- JWT authentication

Key backend controller:
- `src/Controller/AdminController.php`: Main controller handling admin routes

Sources: [src/Controller/AdminController.php:147-149](), [src/Resources/config/routing/admin.yml:1-6]()

### 9.3 Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Dashboard
    participant API
    participant Database
    
    User->>Dashboard: Interact with interface
    Dashboard->>API: Request data/perform action
    API->>Database: Query/modify data
    Database-->>API: Return data
    API-->>Dashboard: Return API response
    Dashboard-->>User: Update interface
    
    Note over Dashboard,API: Real-time updates via WebSockets
```

The dashboard fetches initial data on load and then maintains real-time synchronization through:
- API polling for task updates
- WebSockets for courier position updates
- Event-based updates for order status changes

Sources: [js/app/dashboard/index.js:207-232](), [js/app/dashboard/redux/middlewares.js:1-16]()

## 10. Key Workflows

### 10.1 Task Assignment Workflow

1. Tasks appear in the unassigned tasks panel
2. Administrator drags tasks to courier task lists
3. Courier routes are automatically recalculated
4. Tasks become visible in courier's mobile application

Sources: [js/app/dashboard/redux/handleDrag.js:42-146](), [js/app/dashboard/components/UnassignedTasks.js:79-211]()

### 10.2 Task Creation Workflow

1. Administrator clicks "+" in unassigned tasks panel
2. Task modal opens for data entry
3. Administrator enters task details (address, time window, etc.)
4. Task is created and appears in unassigned tasks

Sources: [js/app/dashboard/components/TaskModalContent.js:605-673](), [js/app/dashboard/redux/actions.js:605-652]()

### 10.3 Order Processing Workflow

1. New orders appear in the order list
2. Administrator accepts or refuses order
3. Accepted orders generate tasks for delivery
4. Tasks are assigned to couriers
5. Tasks are completed, updating order status

Sources: [src/Controller/AdminController.php:354-377]()

## 11. Advanced Features

### 11.1 Recurrence Rules

The dashboard supports recurring task creation through recurrence rules:

- Define recurring pickup/delivery patterns
- Set frequency (daily, weekly, etc.)
- Automatic task creation based on rules

Sources: [js/app/dashboard/components/RecurrenceRuleModalContent.js:1-2](), [src/Controller/Utils/StoreTrait.php:443-512]()

### 11.2 Tours Management

Tours allow grouping multiple tasks into organized routes:

- Create predefined task sequences
- Assign entire tours to couriers
- Optimize tour routes

Sources: [js/app/dashboard/components/Tour.js:1-18](), [js/app/dashboard/redux/actions.js:105-115]()

### 11.3 Export and Reporting

The dashboard provides data export and reporting capabilities:

- Export task/delivery data
- Generate statistical reports
- Analyze restaurant performance

Sources: [src/Utils/RestaurantStats.php:1-109](), [src/Controller/AdminController.php:793-810]()

## 12. Configuration and Settings

The dashboard includes various configuration options:

- Filter settings for task visibility
- Map display preferences
- Dispatch settings
- User interface preferences

Settings are persisted for individual users, with some global settings available to administrators.

Sources: [js/app/dashboard/redux/settingsReducers.js](), [js/app/dashboard/components/FiltersModalContent.js:1-19]()

## Summary

The Admin Dashboard provides a comprehensive interface for managing the CoopCycle platform. Its split-view design with interactive map and task management panels allows dispatchers and administrators to efficiently coordinate deliveries, manage orders, and monitor platform activities in real-time. The dashboard's various components, from task lists to user management tools, work together to provide a complete operational control center.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.dist](.env.dist)
- [.eslintrc.js](.eslintrc.js)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/css/circle.css](assets/css/circle.css)
- [assets/css/styles.scss](assets/css/styles.scss)
- [assets/pattern.svg](assets/pattern.svg)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [docker-compose.yml](docker-compose.yml)
- [docker/nginx/conf.d/default.conf](docker/nginx/conf.d/default.conf)
- [docker/nginx_test/conf.d/default.conf](docker/nginx_test/conf.d/default.conf)
- [docker/osrm/Dockerfile](docker/osrm/Dockerfile)
- [docker/osrm/start.sh](docker/osrm/start.sh)
- [docker/php/Dockerfile](docker/php/Dockerfile)
- [docker/php/enable-xdebug.sh](docker/php/enable-xdebug.sh)
- [docker/php/install-composer.sh](docker/php/install-composer.sh)
- [docker/php/start.sh](docker/php/start.sh)
- [docker/php_worker/Dockerfile](docker/php_worker/Dockerfile)
- [docker/webpack/Dockerfile](docker/webpack/Dockerfile)
- [docker/webpack/start.sh](docker/webpack/start.sh)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [web/.well-known/apple-app-site-association](web/.well-known/apple-app-site-association)
- [web/.well-known/assetlinks.json](web/.well-known/assetlinks.json)
- [webpack.config.js](webpack.config.js)

</details>



This guide provides comprehensive technical documentation for developers working with the CoopCycle codebase. It covers environment setup, development workflow, architecture overview, and testing procedures. For information about specific features or subsystems, refer to other sections of the wiki like [Core Features](#3) or [System Architecture](#2).

## Development Environment Setup

CoopCycle uses Docker to provide a consistent development environment. The development stack consists of multiple containers orchestrated with Docker Compose.

### Prerequisites

- [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/install/)
- Git
- A code editor of your choice

### Setting Up the Local Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/coopcycle/coopcycle-web.git
   cd coopcycle-web
   ```

2. Copy the environment configuration:
   ```bash
   cp .env.dist .env
   ```

3. Start the Docker containers:
   ```bash
   docker compose up
   ```

4. Initialize the database and load demo data:
   ```bash
   make install
   ```

This sets up all required services, initializes the database schema, and loads sample data for development.

Sources: [README.md:17-111](), [docker-compose.yml:1-330](), [Makefile:1-143](), [.env.dist:1-194]()

### Development Environment Architecture

```mermaid
graph TD
    subgraph "Docker Environment"
        nginx["Nginx Web Server"]
        php["PHP 8.3 Container"]
        webpack["Webpack Dev Server"]
        db["PostgreSQL + PostGIS"]
        redis["Redis Cache/Queue"]
        osrm["OSRM Routing Engine"]
        minio["MinIO S3 Storage"]
        typesense["Typesense Search"]
        centrifugo["Centrifugo Realtime"]
    end
    
    dev["Developer"] -->|Code changes| php
    dev -->|Frontend changes| webpack
    
    nginx --> php
    php --> db
    php --> redis
    php --> osrm
    php --> minio
    php --> typesense
    php --> centrifugo
    webpack -->|Hot reload| browser["Browser"]
    nginx --> browser
```

Sources: [docker-compose.yml:1-330](), [docker/php/Dockerfile:1-112](), [docker/webpack/Dockerfile:1-16]()

## Codebase Structure

CoopCycle follows a typical Symfony application structure with additional organization for React components and assets.

### Directory Structure

| Directory      | Description                                   |
|----------------|-----------------------------------------------|
| `/app`         | Symfony application configuration             |
| `/src`         | PHP source code (Symfony bundles)             |
| `/assets`      | Frontend source files (Sass, JavaScript)      |
| `/js`          | JavaScript application code                   |
| `/web`         | Public web directory                          |
| `/bin`         | Command-line executables                      |
| `/tests`       | Test suites                                   |
| `/docker`      | Docker configuration files                    |
| `/vendor`      | PHP dependencies (Composer)                   |
| `/node_modules`| JavaScript dependencies (npm)                 |

### Backend Architecture

CoopCycle is built on Symfony framework with several key components:

```mermaid
classDiagram
    class AppBundle {
        +Entity
        +Controller
        +Service
        +Repository
    }
    
    class Symfony {
        +Framework
        +Security
        +Routing
    }
    
    class ApiPlatform {
        +Resource
        +DataProvider
        +Filter
    }
    
    class Doctrine {
        +ORM
        +Repository
        +Query
    }
    
    class Sylius {
        +Order
        +Payment
        +Taxation
    }
    
    AppBundle --> Symfony: uses
    AppBundle --> ApiPlatform: exposes
    AppBundle --> Doctrine: persists
    AppBundle --> Sylius: implements
```

Sources: [composer.json:12-283](), [.env.dist:128-174]()

### Frontend Architecture

The frontend uses React with Redux for state management, compiled using Webpack:

```mermaid
graph TD
    entry["Entry Points"] -->|webpack| webpack["Webpack"]
    react["React Components"] --> entry
    redux["Redux Store"] --> react
    api["API Client"] --> redux
    webpack -->|compile| assets["Compiled Assets"]
    assets -->|serve| browser["Browser"]
    
    subgraph "Frontend Organization"
        directions LR
        react --> pages["Page Components"]
        react --> common["Common Components"]
        react --> forms["Form Components"]
        redux --> actions["Actions"]
        redux --> reducers["Reducers"]
        redux --> selectors["Selectors"]
    end
```

Sources: [package.json:1-184](), [webpack.config.js:1-169]()

## Development Workflow

### Making Changes

1. **Backend (PHP) changes**:
   - Modify files in the `/src` directory
   - Changes are immediately available through the PHP container

2. **Frontend (JavaScript/CSS) changes**:
   - Modify files in the `/js` or `/assets` directories
   - Webpack automatically rebuilds and hot-reloads

### Running the Application

The application runs at http://localhost after starting the Docker environment.

### Database Migrations

When changing database schema:

1. Create a migration diff:
   ```bash
   make migrations-diff
   ```

2. Apply migrations:
   ```bash
   make migrations-migrate
   ```

Sources: [Makefile:61-68]()

## Testing

CoopCycle employs multiple testing frameworks to ensure code quality.

### Testing Architecture

```mermaid
graph TD
    code["Codebase"] --> phpunit["PHPUnit Tests"]
    code --> behat["Behat Tests"]
    code --> jest["Jest Tests"]
    code --> cypress["Cypress Tests"]
    
    phpunit --> ci["CI Pipeline"]
    behat --> ci
    jest --> ci
    cypress --> ci
    
    subgraph "Test Types"
        unit["Unit Tests"]
        functional["Functional Tests"]
        integration["Integration Tests"]
        e2e["End-to-End Tests"]
    end
    
    phpunit --> unit
    phpunit --> functional
    behat --> functional
    jest --> unit
    cypress --> e2e
```

### Running Tests

Run all tests:
```bash
make test
```

Run specific test suites:

- PHPUnit (PHP unit tests):
  ```bash
  make phpunit
  ```

- Behat (behavior-driven tests):
  ```bash
  make behat
  ```

- Jest (JavaScript unit tests):
  ```bash
  make jest
  ```

- Cypress (end-to-end tests):
  ```bash
  make cypress
  ```

Sources: [Makefile:22-59](), [README.md:128-206]()

## Debugging

### PHP Debugging with Xdebug

Enable Xdebug in the PHP container:

```bash
make enable-xdebug
```

Configure your IDE to connect to Xdebug on port 9003.

### Frontend Debugging

Use browser developer tools for React components and Redux state inspection.

Sources: [Makefile:73-75](), [docker/php/enable-xdebug.sh:1-26]()

## Key Subsystems and Integration Points

### API Layer

CoopCycle uses API Platform to expose REST endpoints:

```mermaid
graph LR
    client["API Client"] -->|request| apiEndpoint["API Endpoint"]
    apiEndpoint -->|routes to| controller["Controller"]
    controller -->|uses| service["Service"]
    service -->|persists via| repository["Repository"]
    repository -->|queries| database["PostgreSQL Database"]
    
    subgraph "API Platform"
        apiEndpoint
        serializer["Serializer/Normalizer"]
        dataProvider["Data Provider"]
        filter["Filter"]
    end
    
    apiEndpoint --> serializer
    apiEndpoint --> dataProvider
    apiEndpoint --> filter
    dataProvider --> repository
```

Sources: [composer.json:56-57]()

### Payment Integration

CoopCycle supports payment processing through Stripe:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Stripe
    
    User->>Frontend: Checkout
    Frontend->>Backend: Create payment intent
    Backend->>Stripe: Initialize payment
    Stripe-->>Backend: Payment intent
    Backend-->>Frontend: Client secret
    Frontend->>Stripe: Complete payment
    Stripe-->>Frontend: Payment result
    Frontend->>Backend: Confirm order
```

### Geolocation and Routing

CoopCycle integrates with OSRM for routing and uses OpenStreetMap-based services for geocoding:

```mermaid
graph TD
    app["CoopCycle App"] -->|address search| geocoder["Geocoder"]
    app -->|routing| osrm["OSRM Service"]
    
    subgraph "Geocoding Services"
        geocoder --> geocodeEarth["Geocode Earth"]
        geocoder --> locationIQ["LocationIQ"]
        geocoder --> openCage["OpenCage"]
    end
    
    osrm -->|calculate route| delivery["Delivery Planning"]
```

Sources: [README.md:63-81](), [.env.dist:50-78]()

## Building for Production

For production deployment, assets need to be compiled:

```bash
NODE_ENV=production npm run sdk:build
NODE_ENV=production node_modules/.bin/encore production
```

The CI/CD pipeline builds and deploys assets automatically when a new release is created.

Sources: [.github/workflows/build.yml:1-58]()

## Additional Development Tools

### Storybook

CoopCycle includes Storybook for developing and showcasing UI components in isolation:

```bash
npm run storybook
```

### Performance Profiling

Enable Xdebug profiling in development:

```bash
make enable-xdebug
```

Profiling data is saved to `/var/profiles` for analysis.

Sources: [docker/php/enable-xdebug.sh:1-26](), [package.json:11-13]()

## Troubleshooting

### Common Issues

- **Permission issues**: Run `make perms` to fix file permissions
- **Database issues**: Run `make fresh-db` to reset the database
- **Container issues**: Run `docker compose down && docker compose up --build` to rebuild containers

### Logs

View application logs:

```bash
make log
```

View request logs only:

```bash
make log-requests
```

Sources: [Makefile:118-136]()

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.dist](.env.dist)
- [.eslintrc.js](.eslintrc.js)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/css/circle.css](assets/css/circle.css)
- [assets/css/styles.scss](assets/css/styles.scss)
- [assets/pattern.svg](assets/pattern.svg)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [docker-compose.yml](docker-compose.yml)
- [docker/nginx/conf.d/default.conf](docker/nginx/conf.d/default.conf)
- [docker/nginx_test/conf.d/default.conf](docker/nginx_test/conf.d/default.conf)
- [docker/osrm/Dockerfile](docker/osrm/Dockerfile)
- [docker/osrm/start.sh](docker/osrm/start.sh)
- [docker/php/Dockerfile](docker/php/Dockerfile)
- [docker/php/enable-xdebug.sh](docker/php/enable-xdebug.sh)
- [docker/php/install-composer.sh](docker/php/install-composer.sh)
- [docker/php/start.sh](docker/php/start.sh)
- [docker/php_worker/Dockerfile](docker/php_worker/Dockerfile)
- [docker/webpack/Dockerfile](docker/webpack/Dockerfile)
- [docker/webpack/start.sh](docker/webpack/start.sh)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [web/.well-known/apple-app-site-association](web/.well-known/apple-app-site-association)
- [web/.well-known/assetlinks.json](web/.well-known/assetlinks.json)
- [webpack.config.js](webpack.config.js)

</details>



This document provides a comprehensive guide for setting up and installing the CoopCycle platform on your local development environment. It covers prerequisites, environment configuration, and step-by-step instructions to get the platform up and running.

## Overview

CoopCycle is a self-hosted platform built on a Symfony backend with a React frontend, using PostgreSQL for data storage and various supporting services. This document focuses on the local development environment setup using Docker.

```mermaid
flowchart TD
    subgraph "Setup Process"
        A["Prerequisites Installation"] --> B["Repository Setup"]
        B --> C["Environment Configuration"]
        C --> D["Docker Container Initialization"]
        D --> E["Database Setup"]
        E --> F["Data Initialization"]
        F --> G["Application Testing"]
    end
```

Sources: [README.md:17-120](), [Makefile:1-22]()

## Prerequisites

Before starting the installation process, ensure you have the following prerequisites installed on your system:

### Docker & Docker Compose

Docker and Docker Compose are required to run the containerized application environment:

- **macOS**: Use [Docker for Mac](https://www.docker.com/docker-mac)
- **Windows**: Use [Docker for Windows](https://www.docker.com/docker-windows)
  - Ensure Hyper-V or WSL2 is properly configured
  - For Windows 11, follow Docker's recommendations to enable required features
- **Linux**: Install Docker following your distribution's guidelines and install Docker Compose separately

### System Requirements

- Minimum 4GB RAM (8GB recommended)
- At least 10GB free disk space
- Internet connection for downloading Docker images and dependencies

Sources: [README.md:17-62]()

## Repository Setup

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/coopcycle/coopcycle-web.git
cd coopcycle-web
```

### Environment Configuration

Copy the sample environment file to create your local configuration:

```bash
cp .env.dist .env
```

For testing environment configuration:

```bash
touch .env.test.local
```

You can customize various environment variables in these files to configure the application to your needs.

### Key Environment Variables

Here are the most important environment variables you might want to customize:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `COOPCYCLE_DB_PASSWORD` | PostgreSQL database password | ThisPasswordIsNotSoSecretChangeIt |
| `COOPCYCLE_COUNTRY` | Default country for the platform | fr |
| `COOPCYCLE_LOCALE` | Default locale | fr |
| `LOCATIONIQ_ACCESS_TOKEN` | Access token for LocationIQ geocoding | YourLocationIQAccessToken |
| `OPENCAGE_API_KEY` | API key for OpenCage geocoding | (empty) |
| `GEOCODE_EARTH_API_KEY` | API key for Geocode Earth | (empty) |

Sources: [.env.dist:1-126](), [README.md:93-101]()

## Starting the Container Environment

### Basic Startup

To start all required containers for the development environment:

```bash
docker compose up
```

This command will download and start all the necessary containers defined in the `docker-compose.yml` file.

### With Additional Tools

To include additional development tools like Storybook:

```bash
docker compose --profile devFrontend --profile devOdoo up
```

The platform will be accessible but the database will be empty at this point.

Sources: [README.md:104-126](), [docker-compose.yml:1-343]()

## System Architecture

The CoopCycle platform consists of multiple interconnected Docker containers that work together:

```mermaid
flowchart TD
    subgraph "User Interface"
        browser["Web Browser"]
    end
    
    subgraph "Web Tier"
        nginx["Nginx Web Server"]
        webpack["Webpack Dev Server"]
    end
    
    subgraph "Application Tier"
        php["PHP/Symfony Backend"]
        php_worker["Background Worker"]
    end
    
    subgraph "Data Tier"
        postgres["PostgreSQL/PostGIS"]
        redis["Redis Cache/Queue"]
        minio["MinIO S3 Storage"]
        typesense["Typesense Search"]
    end
    
    subgraph "Supporting Services"
        osrm["OSRM Routing"]
        centrifugo["Centrifugo WebSockets"]
        cube["Cube.js Analytics"]
        smtp["SMTP Mail Server"]
        mjml["MJML Email Templates"]
        browserless["Browserless Chrome"]
    end
    
    browser <--> nginx
    nginx <--> php
    nginx <--> webpack
    nginx <--> centrifugo
    php <--> postgres
    php <--> redis
    php <--> minio
    php <--> osrm
    php <--> typesense
    php <--> browserless
    php <--> mjml
    php_worker <--> redis
    php_worker <--> php
    centrifugo <--> redis
```

Sources: [docker-compose.yml:1-343](), [README.md:17-120]()

## Database and Application Initialization

After the containers are running, you need to initialize the database and load the initial data:

```bash
make install
```

This command performs several operations:

1. Downloads and processes routing data for Paris
2. Creates database schemas for development and test environments
3. Sets up Typesense for search functionality
4. Generates JWT keys for authentication

Sources: [Makefile:4-15](), [docker/php/start.sh:1-54]()

The installation process is illustrated in this diagram:

```mermaid
sequenceDiagram
    participant User
    participant System
    participant OSRM
    participant PostgreSQL
    participant Typesense
    
    User->>System: Run "make install"
    System->>OSRM: Download and process map data
    OSRM-->>System: Routing data processed
    System->>PostgreSQL: Create database schema
    System->>PostgreSQL: Enable PostGIS extensions
    PostgreSQL-->>System: Schema initialized
    System->>Typesense: Create search schema
    Typesense-->>System: Search initialized
    System->>System: Generate JWT keys
    System-->>User: Installation complete
```

Sources: [Makefile:4-15](), [docker/php/start.sh:1-54]()

### Set File Permissions

After installation, you may need to fix file permissions:

```bash
make perms
```

This ensures proper access to web directories and var folders for the web server.

Sources: [Makefile:92-95]()

### Loading Demo Data

To load demo data for testing:

```bash
make demodata
```

This populates the database with sample restaurants, products, users, and other required data for testing.

Sources: [Makefile:111-112](), [README.md:117-120]()

## Container Descriptions

The platform consists of several Docker containers, each with a specific role:

| Container | Description | Port |
|-----------|-------------|------|
| postgres | PostgreSQL database with PostGIS extension | 5432 |
| redis | Redis for caching and message queue | 6379 |
| webpack | Development server for frontend assets | 8080 |
| osrm | Open Source Routing Machine for delivery routes | 5000 |
| php | PHP-FPM with Symfony application | 9000 |
| php_worker | Background task processor | - |
| nginx | Web server serving the application | 80 |
| minio | S3-compatible object storage | 9000, 9001 |
| typesense | Search engine | 8108 |
| centrifugo | Real-time messaging server | 8100 |

Sources: [docker-compose.yml:1-343]()

## Frontend Development

The frontend is built with React and uses Webpack for asset compilation. You can view the changes in real-time during development.

### Webpack Configuration

The Webpack development server runs in a separate container and is configured in [webpack.config.js:1-169](). It compiles assets and serves them during development.

### Key Frontend Dependencies

The project uses numerous frontend libraries as specified in [package.json:21-182]():

- React and React DOM
- Redux for state management
- Leaflet for maps
- Ant Design for UI components

Sources: [webpack.config.js:1-169](), [package.json:21-182]()

## Backend Development

The backend is built with Symfony and uses various PHP libraries as specified in [composer.json:34-179]().

### Key Backend Components

```mermaid
classDiagram
    class Symfony {
        Core Framework
    }
    class APIplatform {
        REST API Framework
    }
    class Doctrine {
        ORM
    }
    class Sylius {
        E-commerce Components
    }
    
    Symfony --> APIplatform: Integrates
    Symfony --> Doctrine: Uses
    Symfony --> Sylius: Extends with
    
    class PostgreSQL {
        Database
    }
    class Redis {
        Cache & Queue
    }
    class Typesense {
        Search Engine
    }
    
    Doctrine --> PostgreSQL: Connects to
    Symfony --> Redis: Uses
    Symfony --> Typesense: Indexes with
```

Sources: [composer.json:34-179]()

## Configuration for OpenStreetMap Geocoders (Optional)

CoopCycle uses OpenStreetMap-based services for geocoding addresses and providing autocomplete features. You can configure these services by setting the appropriate environment variables:

### Address Autocomplete Configuration

Choose a provider and set the corresponding API key:

1. For **Geocode Earth**:
   - Set `COOPCYCLE_AUTOCOMPLETE_ADAPTER=geocode-earth`
   - Set `GEOCODE_EARTH_API_KEY=your_api_key`

2. For **LocationIQ**:
   - Set `COOPCYCLE_AUTOCOMPLETE_ADAPTER=locationiq`
   - Set `LOCATIONIQ_ACCESS_TOKEN=your_access_token`

### Geocoding Configuration

For address geocoding, create an account on **OpenCage** and set:
- `OPENCAGE_API_KEY=your_api_key`

Sources: [README.md:63-81](), [.env.dist:50-52]()

## Testing the Installation

After completing the setup and installation, you can test if everything works correctly:

### Access the Web Interface

Open your browser and navigate to:
```
http://localhost
```

You should see the CoopCycle homepage if everything is set up correctly.

### Default Credentials

The demo data provides the following user accounts:

| Role | Username | Password |
|------|----------|----------|
| Admin | admin@demo.coopcycle.org | admin |
| Restaurant | restaurant@demo.coopcycle.org | restaurant |
| Courier | cyclist@demo.coopcycle.org | cyclist |

Sources: [README.md:123-126]()

## Running Tests

CoopCycle has extensive test coverage including unit tests, functional tests, and end-to-end tests.

### PHPUnit Tests

To run PHPUnit tests:

```bash
make phpunit
```

### Behat Tests

To run Behat functional tests:

```bash
make behat
```

### Cypress Tests

For Cypress end-to-end tests, you need to install Cypress first:

```bash
make cypress-install
```

Then run the tests:

```bash
make cypress
```

Sources: [README.md:128-207](), [Makefile:23-61]()

## Debugging

CoopCycle provides debugging capabilities for development:

### Enable Xdebug

To enable Xdebug for PHP debugging:

```bash
make enable-xdebug
```

This installs and configures Xdebug in the PHP container.

### VSCode Configuration

For VSCode users, add the following configuration to `.vscode/launch.json`:

```json
{
    "configurations": [
        {
            "name": "Listen for XDebug",
            "type": "php",
            "request": "launch",
            "port": 9001,
            "pathMappings": {
                "/var/www/html": "${workspaceFolder}"
            },
            "xdebugSettings": {
                "max_data": 65535,
                "show_hidden": 1,
                "max_children": 100,
                "max_depth": 5
            }
        }
    ]
}
```

Sources: [README.md:243-287](), [docker/php/enable-xdebug.sh:1-26]()

## Running Database Migrations

When pulling changes from the repository, you may need to update your database schema:

```bash
make migrations-migrate
```

This runs the Doctrine migrations to apply database changes.

Sources: [README.md:289-296](), [Makefile:61-68]()

## Common Issues and Solutions

### Permission Issues

If you encounter permission errors, run:

```bash
make perms
```

### Database Connection Issues

If the application can't connect to the database, ensure PostgreSQL is running:

```bash
docker compose ps postgres
```

If it's not running, check the logs:

```bash
docker compose logs postgres
```

### Redis Connection Issues

Similarly, check Redis status and logs if you encounter cache or queue issues.

Sources: [README.md:92-95](), [Makefile:92-95]()

## Additional Resources

For more information on development with CoopCycle, refer to these related wiki pages:

- [Overview](#1) - For a general introduction to the platform
- [System Architecture](#2) - For a deeper understanding of how the system works
- [Backend Architecture](#2.1) - For details on the Symfony backend
- [Frontend Architecture](#2.2) - For information about the React frontend

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [js/app/i18n/locales/an.json](js/app/i18n/locales/an.json)
- [js/app/i18n/locales/ca.json](js/app/i18n/locales/ca.json)
- [js/app/i18n/locales/cs.json](js/app/i18n/locales/cs.json)
- [js/app/i18n/locales/de.json](js/app/i18n/locales/de.json)
- [js/app/i18n/locales/en.json](js/app/i18n/locales/en.json)
- [js/app/i18n/locales/es.json](js/app/i18n/locales/es.json)
- [js/app/i18n/locales/eu.json](js/app/i18n/locales/eu.json)
- [js/app/i18n/locales/fr.json](js/app/i18n/locales/fr.json)
- [js/app/i18n/locales/it.json](js/app/i18n/locales/it.json)
- [js/app/i18n/locales/pl.json](js/app/i18n/locales/pl.json)
- [js/app/i18n/locales/pt_BR.json](js/app/i18n/locales/pt_BR.json)
- [js/app/i18n/locales/pt_PT.json](js/app/i18n/locales/pt_PT.json)
- [translations/messages.an.yml](translations/messages.an.yml)
- [translations/messages.ca.yml](translations/messages.ca.yml)
- [translations/messages.cs.yml](translations/messages.cs.yml)
- [translations/messages.de.yml](translations/messages.de.yml)
- [translations/messages.en.yml](translations/messages.en.yml)
- [translations/messages.es.yml](translations/messages.es.yml)
- [translations/messages.eu.yml](translations/messages.eu.yml)
- [translations/messages.fr.yml](translations/messages.fr.yml)
- [translations/messages.it.yml](translations/messages.it.yml)
- [translations/messages.pl.yml](translations/messages.pl.yml)
- [translations/messages.pt_BR.yml](translations/messages.pt_BR.yml)
- [translations/messages.pt_PT.yml](translations/messages.pt_PT.yml)

</details>



This document covers the multilingual support system in CoopCycle and explains how to add or modify translations. CoopCycle uses two separate internationalization systems: one for the Symfony backend and one for the React frontend.

## Overview

CoopCycle supports multiple languages through a comprehensive internationalization (i18n) framework. The platform currently supports the following languages:

- English (en)
- French (fr)
- Spanish (es)
- Italian (it)
- German (de)
- Czech (cs)
- Polish (pl)
- Catalan (ca)
- Basque (eu)
- Aragonese (an)
- Portuguese (Portugal - pt_PT, Brazil - pt_BR)

The internationalization system is split into two components:

- **Backend translations**: Managed by Symfony's Translation component using YAML files
- **Frontend translations**: Implemented in React using JSON files

This dual system allows for complete localization of both server-rendered content and client-side interfaces.

## Architecture

```mermaid
flowchart TD
    subgraph "Translation System Architecture"
        subgraph "Frontend (React)"
            ReactApp["React Application"]
            I18nProvider["i18n Provider"]
            JsonFiles["JSON Translation Files<br>(*.json)"]
        end
        
        subgraph "Backend (Symfony)"
            SymfonyApp["Symfony Application"]
            TransComp["Translation Component"]
            YmlFiles["YAML Translation Files<br>(*.yml)"]
        end
        
        ReactApp --> I18nProvider
        I18nProvider --> JsonFiles
        SymfonyApp --> TransComp
        TransComp --> YmlFiles
        
        User["User Browser"] -- "Language Preference" --> BrowserDetection["Language Detection"]
        BrowserDetection --> ReactApp
        BrowserDetection --> SymfonyApp
    end
```

Sources:
- [js/app/i18n/locales/en.json]()
- [translations/messages.en.yml]()

## Translation File Structure

The translation files are structured differently for the frontend and backend:

### Frontend Translation Files

Frontend translations are stored in JSON files located in the `js/app/i18n/locales/` directory. Each language has its own file (e.g., `en.json`, `fr.json`, `es.json`).

The structure is hierarchical, with translation keys grouped under namespaces:

```mermaid
flowchart TD
    subgraph "Frontend Translation Structure"
        JsonFile["js/app/i18n/locales/en.json"]
        CommonSection["common: {...}"]
        AllergenSection["ALLERGEN: {...}"]
        RestrictedDietSection["RESTRICTED_DIET: {...}"]
        CancelSection["cancel: {...}"]
        
        JsonFile --> CommonSection
        JsonFile --> AllergenSection
        JsonFile --> RestrictedDietSection
        JsonFile --> CancelSection
        
        CommonSection --> CartKeys["CART_TITLE, CART_WIDGET_BUTTON, etc."]
        CommonSection --> AdminDashboardKeys["ADMIN_DASHBOARD_*, etc."]
        AllergenSection --> AllergenTypes["CEREALS_CONTAINING_GLUTEN, EGGS, etc."]
        RestrictedDietSection --> DietTypes["VeganDiet, GlutenFreeDiet, etc."]
    end
```

Sources:
- [js/app/i18n/locales/en.json:1-10]()
- [js/app/i18n/locales/fr.json:1-10]()
- [js/app/i18n/locales/es.json:1-10]()

### Backend Translation Files

Backend translations are stored in YAML files in the `translations/` directory. Files follow the naming pattern `messages.[language_code].yml` (e.g., `messages.en.yml`, `messages.fr.yml`).

The structure is flat with hierarchical keys separated by dots:

```mermaid
flowchart TD
    subgraph "Backend Translation Structure"
        YmlFile["translations/messages.en.yml"]
        GlobalKeys["global.*"]
        NavbarKeys["navbar.*"]
        AdminKeys["adminDashboard.*"]
        BaseKeys["base.footer.*"]
        FormKeys["form.*"]
        
        YmlFile --> GlobalKeys
        YmlFile --> NavbarKeys
        YmlFile --> AdminKeys
        YmlFile --> BaseKeys
        YmlFile --> FormKeys
    end
```

Sources:
- [translations/messages.en.yml:1-10]()
- [translations/messages.fr.yml:1-10]()
- [translations/messages.es.yml:1-10]()

## Frontend Internationalization

### Implementation

The frontend uses a custom i18n implementation based on JSON files. Translation keys are organized hierarchically, typically under the `common` namespace for general UI elements.

### Translation Key Examples

Here are examples of frontend translation keys and their values in different languages:

| Key | English (en) | French (fr) | Spanish (es) |
|-----|--------------|-------------|--------------|
| `common.CART_TITLE` | Cart | Panier | Carrito |
| `common.CART_EMPTY` | Your cart is empty | Votre panier est vide | Tu cesta está vacía |
| `common.DATEPICKER_TODAY` | [Today] | [Aujourd'hui] | [Hoy] |
| `common.DATEPICKER_TOMORROW` | [Tomorrow] | [Demain] | [Mañana] |

### Usage in React Components

To use translations in React components, a translation function is used to fetch the appropriate string based on the current language:

```jsx
const cartTitle = t('common.CART_TITLE');
const emptyCartMessage = t('common.CART_EMPTY');
```

Sources:
- [js/app/i18n/locales/en.json:2-24]()
- [js/app/i18n/locales/fr.json:2-24]()
- [js/app/i18n/locales/es.json:2-24]()

## Backend Internationalization

### Implementation

The backend uses Symfony's Translation component, which loads translations from YAML files. Translation keys are organized in a hierarchical structure but stored as flat key-value pairs.

### Translation Key Examples

Here are examples of backend translation keys and their values in different languages:

| Key | English (en) | French (fr) | Spanish (es) |
|-----|--------------|-------------|--------------|
| `global.changesSaved` | Your changes have been saved. | Changements sauvegardés. | Tus cambios han sido guardados. |
| `navbar.login` | Login | Connexion | Iniciar sesión |
| `navbar.myAccount` | My Account | Mon compte | Mi cuenta |
| `base.footer.contactUs` | Contact us | Contáctanos | Contáctanos |

### Usage in Symfony Templates

In Twig templates, translations are typically used with the `trans` filter or function:

```twig
<button>{{ 'form.delivery.confirm.label'|trans }}</button>
<p>{{ 'order.payment.total'|trans({'%total%': total}) }}</p>
```

Sources:
- [translations/messages.en.yml:1-10]()
- [translations/messages.fr.yml:1-10]()
- [translations/messages.es.yml:1-10]()

## Translation Loading Process

```mermaid
sequenceDiagram
    participant User as User
    participant Browser as Browser
    participant ReactApp as React App
    participant SymfonyApp as Symfony App
    participant JSONFiles as JSON Files
    participant YAMLFiles as YAML Files
    
    User->>Browser: Set language preference
    Browser->>SymfonyApp: Request page with Accept-Language header
    SymfonyApp->>YAMLFiles: Load translations for language
    YAMLFiles-->>SymfonyApp: Return translations
    SymfonyApp->>Browser: Render page with translations
    Browser->>ReactApp: Initialize React components
    ReactApp->>JSONFiles: Load translations for language
    JSONFiles-->>ReactApp: Return translations
    ReactApp->>Browser: Render UI with translations
    Browser->>User: Display localized interface
```

Sources:
- [translations/messages.en.yml]()
- [js/app/i18n/locales/en.json]()

## Adding a New Language

To add a new language to CoopCycle, you need to create both frontend and backend translation files.

### Steps to Add a New Language

1. **Create backend translation file**:
   - Create a new YAML file in the `translations/` directory with the name pattern `messages.[language_code].yml`
   - Copy the structure from an existing translation file like `messages.en.yml`
   - Translate all values to the new language

2. **Create frontend translation file**:
   - Create a new JSON file in the `js/app/i18n/locales/` directory with the name pattern `[language_code].json`
   - Copy the structure from an existing translation file like `en.json`
   - Translate all values to the new language

3. **Update supported languages configuration** (if necessary)

```mermaid
flowchart TD
    Start["Start: Add new language (e.g., Japanese)"]
    CreateBackend["Create translations/messages.ja.yml"]
    CreateFrontend["Create js/app/i18n/locales/ja.json"]
    CopyEn["Copy content from English files"]
    Translate["Translate all strings"]
    Test["Test translations in the application"]
    
    Start --> CreateBackend
    Start --> CreateFrontend
    CreateBackend --> CopyEn
    CreateFrontend --> CopyEn
    CopyEn --> Translate
    Translate --> Test
```

Sources:
- [js/app/i18n/locales/en.json]()
- [translations/messages.en.yml]()

## Translation Best Practices

### Key Organization

1. **Frontend keys** are organized hierarchically:
   - Common UI elements under `common`
   - Specific sections in their own namespaces (e.g., `ALLERGEN`, `RESTRICTED_DIET`)
   - Admin dashboard elements under `common.ADMIN_DASHBOARD_*`

2. **Backend keys** follow a consistent naming pattern:
   - Feature or section prefix (e.g., `order.`, `restaurant.`, `profile.`)
   - Element or action suffix (e.g., `.title`, `.submit.label`, `.help`)

### Placeholders and Variables

Both systems support placeholders for dynamic content:

1. **Frontend** uses double curly braces: `The {{day}} from {{open}} to {{close}}`
2. **Backend** uses percent symbols: `Delivery %time%`

### Handling Special Cases

1. **Pluralization**: Both systems support pluralization rules specific to each language
2. **Date formatting**: Different date formats for different languages
3. **Currency formatting**: Localized currency displays

## Troubleshooting

### Common Issues

1. **Missing translations**: When a key exists in one language but not another
   - Solution: Ensure all language files contain the same keys

2. **Inconsistent formatting**: When placeholders are inconsistent across languages
   - Solution: Standardize placeholder naming and formatting

3. **Translation not appearing**: When a translation is available but not displayed
   - Solution: Check language detection and loading process

Sources:
- [js/app/i18n/locales/en.json:12-20]()
- [translations/messages.en.yml:80-100]()

## Conclusion

CoopCycle's internationalization system provides a robust framework for supporting multiple languages throughout the application. By maintaining separate translation files for the frontend and backend, the platform achieves complete localization while maintaining flexibility in implementation.

For developers extending CoopCycle, it's important to follow the established patterns for translation keys and ensure all user-facing text is properly internationalized to maintain a consistent experience across languages.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DoctrineMigrations/Version20170521173229.php](app/DoctrineMigrations/Version20170521173229.php)
- [app/DoctrineMigrations/Version20210723161106.php](app/DoctrineMigrations/Version20210723161106.php)
- [behat.yml](behat.yml)
- [features/carts.feature](features/carts.feature)
- [features/deliveries.feature](features/deliveries.feature)
- [features/deliveries_multi.feature](features/deliveries_multi.feature)
- [features/dispatch.feature](features/dispatch.feature)
- [features/fixtures/ORM/dispatch.yml](features/fixtures/ORM/dispatch.yml)
- [features/fixtures/ORM/hubs.yml](features/fixtures/ORM/hubs.yml)
- [features/fixtures/ORM/restaurants.yml](features/fixtures/ORM/restaurants.yml)
- [features/fixtures/ORM/shops.yml](features/fixtures/ORM/shops.yml)
- [features/fixtures/ORM/users.yml](features/fixtures/ORM/users.yml)
- [features/foodtech.feature](features/foodtech.feature)
- [features/orders.feature](features/orders.feature)
- [features/orders_adhoc.feature](features/orders_adhoc.feature)
- [features/restaurants.feature](features/restaurants.feature)
- [features/shops.feature](features/shops.feature)
- [features/stores.feature](features/stores.feature)
- [features/tasks.feature](features/tasks.feature)
- [features/urbantz.feature](features/urbantz.feature)
- [src/Entity/Delivery.php](src/Entity/Delivery.php)
- [src/Entity/Task.php](src/Entity/Task.php)
- [src/Entity/TaskCollection.php](src/Entity/TaskCollection.php)
- [src/Resources/config/doctrine/Task.orm.xml](src/Resources/config/doctrine/Task.orm.xml)
- [src/Serializer/DeliveryNormalizer.php](src/Serializer/DeliveryNormalizer.php)
- [src/Serializer/TaskNormalizer.php](src/Serializer/TaskNormalizer.php)

</details>



This document provides a comprehensive reference guide to the CoopCycle REST API. It details the available endpoints, authentication methods, data models, and standard operations for interacting with the platform's core services. For information about setting up the development environment, see [Setup and Installation](#4.1).

## Overview

The CoopCycle API is built on API Platform and Symfony, offering a RESTful interface with Hydra/JSON-LD support. The API serves as the backbone for the CoopCycle delivery platform, providing resources to manage restaurants, orders, deliveries, tasks, and more.

### API Architecture

```mermaid
flowchart TD
    subgraph "API Layer"
        apiReq["Client Request"]
        apiController["API Controllers"]
        apiPlatform["API Platform Core"]
        normalizers["Serializers/Normalizers"]
    end
    
    subgraph "Authentication"
        jwt["JWT Authentication"]
        oauth["OAuth Authentication"]
        apiKey["API Key Authentication"]
    end
    
    subgraph "Core Resources"
        task["Task Resource"]
        delivery["Delivery Resource"]
        order["Order Resource"]
        restaurant["Restaurant Resource"]
        store["Store Resource"]
    end
    
    apiReq --> jwt & oauth & apiKey
    jwt & oauth & apiKey --> apiController
    apiController --> apiPlatform
    apiPlatform --> normalizers
    normalizers --> task & delivery & order & restaurant & store
```

Sources: [src/Entity/Task.php:68-322](), [features/tasks.feature:1-180](), [features/orders.feature:1-100]()

## Authentication

The API supports three authentication methods:

| Method | Use Case | Header Format |
|--------|----------|---------------|
| JWT | User authentication | `Authorization: Bearer {token}` |
| OAuth2 | Third-party service access | `Authorization: Bearer {oauth_token}` |
| API Key | Store/Merchant access | `Authorization: ApiKey {key}` |

### JWT Authentication

Used for end users (customers, couriers, restaurant owners). Tokens are obtained by posting credentials to `/api/login_check`.

### OAuth Authentication

Used by partner stores and third-party services. Applications must be registered with specific scopes (e.g., `ROLE_OAUTH2_DELIVERIES`).

Sources: [features/deliveries.feature:27-49](), [features/stores.feature:27-49]()

## Resource Models

### Core Entity Relationships

```mermaid
classDiagram
    class Task {
        +id: integer
        +type: string
        +status: string
        +address: Address
        +doneAfter: datetime
        +doneBefore: datetime
        +comments: string
        +weight: integer
        +assignedTo: User
        +previous: Task
        +next: Task
    }
    
    class Delivery {
        +id: integer
        +pickup: Task
        +dropoff: Task
        +weight: integer
        +vehicle: string
        +trackingUrl: string
    }
    
    class Order {
        +id: integer
        +customer: User
        +restaurant: Restaurant
        +shippingAddress: Address
        +items: OrderItem[]
        +total: integer
        +state: string
        +shippedAt: datetime
    }
    
    class Restaurant {
        +id: integer
        +name: string
        +address: Address
        +hasMenu: Menu
        +enabled: boolean
        +openingHours: OpeningHoursSpecification[]
    }
    
    class Store {
        +id: integer
        +name: string
        +address: Address
        +timeSlot: TimeSlot
        +weightRequired: boolean
        +packagesRequired: boolean
    }
    
    Task "2" --* "1" Delivery
    Order "0..1" --> "1" Delivery: created for
    Restaurant "1" --> "*" Order: receives
    Delivery "*" --> "0..1" Store: belongs to
```

Sources: [src/Entity/Task.php:330-465](), [src/Entity/Delivery.php:185-342](), [src/Resources/config/doctrine/Task.orm.xml:3-69]()

### Task States and Transitions

```mermaid
stateDiagram-v2
    [*] --> TODO
    TODO --> DOING: start
    DOING --> DONE: done
    DOING --> FAILED: failed
    TODO --> CANCELLED: cancel
    TODO --> DONE: done
    TODO --> FAILED: failed
    DONE --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

Sources: [src/Entity/Task.php:345-353](), [features/tasks.feature:362-591]()

## API Endpoints

### Task Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tasks` | List tasks |
| GET | `/api/tasks/{id}` | Retrieve a task |
| PUT | `/api/tasks/{id}/done` | Mark task as done |
| PUT | `/api/tasks/{id}/failed` | Mark task as failed |
| PUT | `/api/tasks/{id}/start` | Start a task |
| PUT | `/api/tasks/{id}/assign` | Assign a task |
| PUT | `/api/tasks/{id}/unassign` | Unassign a task |
| PUT | `/api/tasks/{id}/cancel` | Cancel a task |
| PUT | `/api/tasks/{id}/reschedule` | Reschedule a task |
| GET | `/api/tasks/{id}/events` | Get task events |
| GET | `/api/me/tasks/{date}` | Get assigned tasks for date |

Sources: [src/Entity/Task.php:69-216](), [features/tasks.feature:1-193]()

### Delivery Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/deliveries` | List deliveries |
| GET | `/api/deliveries/{id}` | Retrieve a delivery |
| POST | `/api/deliveries` | Create a delivery |
| PUT | `/api/deliveries/{id}` | Update a delivery |
| PUT | `/api/deliveries/{id}/pick` | Mark delivery as picked |
| PUT | `/api/deliveries/{id}/drop` | Mark delivery as dropped |
| DELETE | `/api/deliveries/{id}` | Cancel a delivery |
| GET | `/api/stores/{id}/deliveries` | List store deliveries |

Sources: [src/Entity/Delivery.php:40-184](), [features/deliveries.feature:1-175]()

### Order Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/orders` | List orders (requires admin) |
| GET | `/api/orders/{id}` | Retrieve an order |
| POST | `/api/orders` | Create an order |
| PUT | `/api/orders/{id}` | Update an order |
| GET | `/api/orders/{id}/timing` | Get order timing info |
| POST | `/api/orders/timing` | Calculate order timing |
| GET | `/api/restaurants/{id}/orders` | List restaurant orders |

Sources: [features/orders.feature:1-100](), [features/carts.feature:1-100]()

### Restaurant Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/restaurants` | List restaurants |
| GET | `/api/restaurants/{id}` | Retrieve a restaurant |
| GET | `/api/restaurants/{id}/menu` | Get restaurant menu |
| GET | `/api/restaurants/{id}/menus` | Get all restaurant menus |
| GET | `/api/restaurants/{id}/timing` | Get delivery timing |
| GET | `/api/restaurants/{id}/can-deliver/{latLng}` | Check delivery availability |
| GET | `/api/restaurants/{id}/orders` | List restaurant orders |

Sources: [features/restaurants.feature:1-180]()

### Store Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/stores` | List stores (requires admin) |
| GET | `/api/stores/{id}` | Retrieve a store |
| GET | `/api/me/stores` | List my stores |
| GET | `/api/stores/{id}/deliveries` | List store deliveries |

Sources: [features/stores.feature:1-86]()

## Request/Response Format

The API uses JSON-LD format with Hydra extensions. Resources include their context, type, and related resources.

### Example Task Response

```json
{
  "@context": "/api/contexts/Task",
  "@id": "/api/tasks/123",
  "@type": "Task",
  "id": 123,
  "type": "PICKUP",
  "status": "TODO",
  "address": {
    "@id": "/api/addresses/456",
    "@type": "http://schema.org/Place",
    "geo": {
      "@type": "GeoCoordinates",
      "latitude": 48.864577,
      "longitude": 2.333338
    },
    "streetAddress": "272, rue Saint Honoré 75001 Paris 1er"
  },
  "after": "2023-01-01T10:00:00+01:00",
  "before": "2023-01-01T12:00:00+01:00",
  "comments": "",
  "isAssigned": true,
  "assignedTo": "courier1",
  "weight": 1500,
  "packages": [
    {
      "type": "XL",
      "name": "XL",
      "quantity": 2
    }
  ]
}
```

Sources: [features/tasks.feature:15-191](), [src/Serializer/TaskNormalizer.php:37-102]()

## Special Operations

### Task Operations

Tasks can transition between states with special operations:

- Mark as done: `PUT /api/tasks/{id}/done`
- Mark as failed: `PUT /api/tasks/{id}/failed`
- Start task: `PUT /api/tasks/{id}/start`
- Assign task: `PUT /api/tasks/{id}/assign`
- Unassign task: `PUT /api/tasks/{id}/unassign`
- Report incident: `POST /api/incidents` with `task` reference

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant TaskEntity
    participant EventSystem

    Client->>API: PUT /api/tasks/{id}/start
    API->>TaskEntity: setStatus(DOING)
    TaskEntity->>EventSystem: createEvent("task:started")
    API->>Client: 200 OK response

    Client->>API: PUT /api/tasks/{id}/done
    API->>TaskEntity: setStatus(DONE)
    TaskEntity->>EventSystem: createEvent("task:done")
    API->>Client: 200 OK response

    Client->>API: PUT /api/tasks/{id}/failed
    API->>TaskEntity: setStatus(FAILED)
    TaskEntity->>EventSystem: createEvent("task:failed")
    API->>Client: 200 OK response
```

Sources: [features/tasks.feature:362-792](), [src/Entity/Task.php:77-222]()

### Delivery Creation

Deliveries can be created with pickup and dropoff tasks:

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant DeliveryProcessor
    participant TaskEntity
    participant AddressEntity

    Client->>API: POST /api/deliveries
    Note over Client,API: With pickup/dropoff payload
    API->>DeliveryProcessor: process(input)
    DeliveryProcessor->>TaskEntity: Create pickup task
    DeliveryProcessor->>TaskEntity: Create dropoff task
    DeliveryProcessor->>AddressEntity: Geocode addresses
    API->>Client: 201 Created with Delivery data
```

Sources: [features/deliveries.feature:76-178](), [src/Entity/Delivery.php:185-223]()

## Filtering and Pagination

The API supports filtering, pagination and sorting via URL parameters:

- Pagination: `?page=1&itemsPerPage=10`
- Date filtering: `?date=2023-01-01`
- Sorting: `?order[property]=asc|desc`

### Task Filtering

Tasks can be filtered by:
- Date: `?date=2023-01-01`
- Assignment status: `?assigned=true|false`
- Organization: `?organization=123`

Sources: [src/Entity/Task.php:323-327](), [features/tasks.feature:166-189]()

## Error Handling

The API uses standard HTTP status codes and provides detailed error responses:

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Authentication required |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource doesn't exist |
| 409 | Conflict - Resource state conflict |
| 422 | Unprocessable Entity - Validation errors |
| 500 | Server Error - Internal error |

### Example Error Response

```json
{
  "@context": "/api/contexts/Error",
  "@type": "hydra:Error",
  "hydra:title": "An error occurred",
  "hydra:description": "Task #7 is already completed",
  "trace": [...]
}
```

Sources: [features/tasks.feature:935-946]()

## Webhooks and Integrations

The API includes support for webhooks and third-party integrations:

- Urbantz integration: `/api/urbantz/webhook/tasks_announced`
- Incident reporting

Sources: [features/urbantz.feature:1-40]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DoctrineMigrations/Version20210723161106.php](app/DoctrineMigrations/Version20210723161106.php)
- [behat.yml](behat.yml)
- [features/carts.feature](features/carts.feature)
- [features/deliveries.feature](features/deliveries.feature)
- [features/deliveries_multi.feature](features/deliveries_multi.feature)
- [features/dispatch.feature](features/dispatch.feature)
- [features/fixtures/ORM/dispatch.yml](features/fixtures/ORM/dispatch.yml)
- [features/fixtures/ORM/hubs.yml](features/fixtures/ORM/hubs.yml)
- [features/fixtures/ORM/restaurants.yml](features/fixtures/ORM/restaurants.yml)
- [features/fixtures/ORM/shops.yml](features/fixtures/ORM/shops.yml)
- [features/fixtures/ORM/users.yml](features/fixtures/ORM/users.yml)
- [features/foodtech.feature](features/foodtech.feature)
- [features/orders.feature](features/orders.feature)
- [features/orders_adhoc.feature](features/orders_adhoc.feature)
- [features/restaurants.feature](features/restaurants.feature)
- [features/shops.feature](features/shops.feature)
- [features/stores.feature](features/stores.feature)
- [features/tasks.feature](features/tasks.feature)
- [features/urbantz.feature](features/urbantz.feature)
- [src/Entity/Delivery.php](src/Entity/Delivery.php)
- [src/Entity/Task.php](src/Entity/Task.php)
- [src/Entity/TaskCollection.php](src/Entity/TaskCollection.php)
- [src/Resources/config/doctrine/Task.orm.xml](src/Resources/config/doctrine/Task.orm.xml)
- [src/Serializer/DeliveryNormalizer.php](src/Serializer/DeliveryNormalizer.php)
- [src/Serializer/TaskNormalizer.php](src/Serializer/TaskNormalizer.php)

</details>



This page documents the testing framework used in the CoopCycle platform. It provides an overview of the testing tools, methodologies, and examples to help developers understand how to write, run, and maintain tests.

## Overview

CoopCycle uses a comprehensive testing approach based on Behavior-Driven Development (BDD) principles with a focus on API testing. The primary testing framework is Behat, which allows writing tests in natural language that can be understood by both technical and non-technical stakeholders.

The testing framework supports:
- API endpoint testing
- Service layer testing
- Entity validation
- Integration testing between components

```mermaid
flowchart TD
    subgraph "Testing Framework"
        behat["Behat - BDD Framework"]
        symfony["Symfony Test Environment"]
        behatch["Behatch - REST/JSON Context"]
        fixtures["Test Fixtures"]
    end
    
    subgraph "Test Types"
        apiTests["API Tests"]
        entityTests["Entity Validation Tests"]
        integrationTests["Integration Tests"]
    end
    
    behat --> symfony
    behat --> behatch
    behat --> fixtures
    
    symfony --> apiTests
    behatch --> apiTests
    fixtures --> apiTests
    fixtures --> entityTests
    fixtures --> integrationTests
```

Sources: 
- [behat.yml]()
- [features/tasks.feature]()
- [features/orders.feature]()

## Test Configuration

CoopCycle uses Behat as the main testing framework with several extensions to enhance its capabilities. The configuration is defined in the `behat.yml` file at the root of the project.

```mermaid
graph LR
    subgraph "Behat Configuration"
        config["behat.yml"]
        contexts["Test Contexts"]
        extensions["Extensions"]
    end
    
    config --> contexts
    config --> extensions
    
    contexts --> featureContext["FeatureContext"]
    contexts --> minkContext["MinkContext"]
    contexts --> restContext["RestContext"]
    contexts --> jsonContext["JsonContext"]
    
    extensions --> symfony["SymfonyExtension"]
    extensions --> mink["MinkExtension"]
    extensions --> behatch["BehatchExtension"]
```

The Behat configuration includes:

- **Test Contexts**: Classes that provide step definitions for Behat features.
- **Extensions**:
  - SymfonyExtension: Integrates Behat with Symfony
  - MinkExtension: Provides web interaction capabilities
  - BehatchExtension: Adds REST API testing capabilities

Sources:
- [behat.yml]()

## Feature Files

Behat tests are written in `.feature` files using Gherkin syntax. These files describe the behavior of the system in plain language. The feature files are organized by domain in the `features/` directory.

Example structure of a feature file:

```
Feature: [Name of feature]
  
  Scenario: [Name of scenario]
    Given [precondition]
    When [action]
    Then [expected result]
```

Here's a more detailed look at how feature files are structured:

```mermaid
graph TD
    feature["Feature: <Feature Name>"] --> scenario1["Scenario: <Scenario 1>"]
    feature --> scenario2["Scenario: <Scenario 2>"]
    
    scenario1 --> given1["Given <precondition>"]
    given1 --> and1["And <additional precondition>"]
    and1 --> when1["When <action>"]
    when1 --> then1["Then <expected result>"]
    then1 --> and2["And <additional expected result>"]
    
    scenario2 --> given2["Given <precondition>"]
    given2 --> when2["When <action>"] 
    when2 --> then2["Then <expected result>"]
```

Sources:
- [features/tasks.feature]()
- [features/orders.feature]()
- [features/restaurants.feature]()

## Test Data Fixtures

Test fixtures are used to set up the database with predefined data needed for testing. Fixtures are defined in YAML files in the `features/fixtures/ORM/` directory.

Example fixture files include:
- `restaurants.yml`: Restaurant entities
- `users.yml`: User entities
- `tasks.yml`: Task entities
- `orders.yml`: Order entities

Fixtures are loaded in the test context using statements like:

```
Given the fixtures files are loaded:
  | restaurants.yml |
  | users.yml       |
```

Sources:
- [features/fixtures/ORM/restaurants.yml]()
- [features/fixtures/ORM/users.yml]()
- [features/fixtures/ORM/dispatch.yml]()

## API Testing

Most of the tests in CoopCycle are API tests that validate the behavior of the REST API endpoints. These tests use HTTP requests to interact with the API and verify the responses.

```mermaid
sequenceDiagram
    participant TestCase as "Behat Test Case"
    participant API as "API Endpoint"
    participant Controller as "Controller"
    participant Service as "Service Layer"
    participant Database as "Database"
    
    TestCase->>API: HTTP Request (GET, POST, PUT, DELETE)
    API->>Controller: Route to controller
    Controller->>Service: Call service methods
    Service->>Database: Query/Update data
    Database-->>Service: Return data
    Service-->>Controller: Process data
    Controller-->>API: Prepare response
    API-->>TestCase: HTTP Response (JSON)
    TestCase->>TestCase: Assert response status and content
```

API tests typically follow this pattern:
1. Set up test data with fixtures
2. Authenticate a user if needed
3. Send an HTTP request to an API endpoint
4. Verify the response status code
5. Verify the JSON response structure and content

Example API test scenario:

```gherkin
Scenario: Retrieve a task
  Given the fixtures files are loaded:
    | tasks.yml |
  And the user "bob" is authenticated
  When I add "Content-Type" header equal to "application/ld+json"
  And I add "Accept" header equal to "application/ld+json"
  And the user "bob" sends a "GET" request to "/api/tasks/1"
  Then the response status code should be 200
  And the response should be in JSON
  And the JSON should match:
    """
    {
      "@context":"/api/contexts/Task",
      "@id":"/api/tasks/1",
      "id": 1,
      ...
    }
    """
```

Sources:
- [features/tasks.feature]()
- [features/orders.feature]()
- [features/restaurants.feature]()
- [features/deliveries.feature]()

## Entity Testing

The testing framework also includes validation tests for entities. These tests ensure that entities have proper validation constraints and business rules applied.

```mermaid
graph LR
    subgraph "Entity Testing"
        entity["Entity Object"]
        validator["Symfony Validator"]
        constraints["Validation Constraints"]
    end
    
    entity --> validator
    validator --> constraints
    constraints --> results["Validation Results"]
    
    entity --> assertions["Test Assertions"]
    results --> assertions
```

Entity testing is typically done through API tests by sending invalid data and verifying that the API returns appropriate validation errors.

Sources:
- [src/Entity/Task.php]()
- [src/Entity/Delivery.php]()

## Test Contexts

Test contexts are PHP classes that provide step definitions for Behat scenarios. These classes translate the natural language steps in feature files into PHP code that can be executed.

The main context classes are:

- `FeatureContext`: Contains custom step definitions for CoopCycle-specific tests
- `MinkContext`: Provides steps for interacting with web pages
- `RestContext`: Provides steps for making HTTP requests
- `JsonContext`: Provides steps for validating JSON responses

```mermaid
graph TD
    subgraph "Behat Context Classes"
        behatContext["Behat\Context\Context"]
        featureContext["Tests\Behat\FeatureContext"]
        minkContext["Behat\MinkExtension\Context\MinkContext"] 
        restContext["Behatch\Context\RestContext"]
        jsonContext["Tests\Behat\JsonContext"]
    end
    
    behatContext --> featureContext
    behatContext --> minkContext
    behatContext --> restContext
    behatContext --> jsonContext
    
    featureContext --> stepDefs1["Custom Step Definitions"]
    minkContext --> stepDefs2["Web Interaction Steps"]
    restContext --> stepDefs3["REST API Steps"]
    jsonContext --> stepDefs4["JSON Validation Steps"]
```

Sources:
- [behat.yml]()

## JSON Response Validation

A key aspect of API testing is validating JSON responses. CoopCycle uses a pattern matching approach to validate JSON structures and values.

Example of JSON validation:

```gherkin
Then the JSON should match:
  """
  {
    "@context":"/api/contexts/Task",
    "@id":"/api/tasks/1",
    "@type":"Task",
    "id":@integer@,
    "type":"PICKUP",
    "status":"TODO",
    "address":{"@*@":"@*@"},
    "doneAfter":"@string@.isDateTime()",
    "doneBefore":"@string@.isDateTime()",
    ...
  }
  """
```

Special patterns for JSON validation:
- `@integer@`: Validates that the value is an integer
- `@string@`: Validates that the value is a string
- `@string@.isDateTime()`: Validates that the value is a string representing a date/time
- `@array@`: Validates that the value is an array
- `@*@`: Wildcard that matches any value

Sources:
- [features/tasks.feature:16-191]()
- [features/orders.feature:113-243]()

## Authentication in Tests

Many API tests require authentication. CoopCycle supports different authentication methods in tests:

1. **User authentication with JWT**: 
   ```gherkin
   Given the user "bob" is authenticated
   ```

2. **OAuth client authentication**:
   ```gherkin
   Given the store with name "Acme" has an OAuth client named "Acme"
   And the OAuth client with name "Acme" has an access token
   ```

```mermaid
flowchart LR
    subgraph "Authentication Methods"
        jwt["JWT Authentication"]
        oauth["OAuth Authentication"]
    end
    
    subgraph "User Authentication"
        user["User Entity"]
        credentials["Username/Password"]
        jwtToken["JWT Token"]
    end
    
    subgraph "Client Authentication"
        client["OAuth Client"]
        clientCreds["Client Credentials"]
        accessToken["Access Token"]
    end
    
    user --> credentials
    credentials --> jwt --> jwtToken
    
    client --> clientCreds
    clientCreds --> oauth --> accessToken
    
    jwtToken --> request1["API Request"]
    accessToken --> request2["API Request"]
```

Sources:
- [features/tasks.feature]()
- [features/deliveries.feature]()
- [features/stores.feature]()

## Test Execution Flow

The complete flow of test execution can be visualized as follows:

```mermaid
flowchart TD
    start["Start Test"] --> loadFixtures["Load Fixtures"]
    loadFixtures --> setupAuth["Set Up Authentication"]
    setupAuth --> sendRequest["Send HTTP Request"]
    sendRequest --> validateStatus["Validate Status Code"]
    validateStatus --> validateResponse["Validate JSON Response"]
    validateResponse --> additional["Additional Validations"]
    additional --> end["End Test"]
    
    subgraph "Test Preparation"
        loadFixtures
        setupAuth
    end
    
    subgraph "Test Execution"
        sendRequest
    end
    
    subgraph "Test Assertions"
        validateStatus
        validateResponse
        additional
    end
```

Sources:
- [features/tasks.feature]()
- [features/orders.feature]()
- [behat.yml]()

## Best Practices

When writing tests for CoopCycle, follow these best practices:

1. **Use descriptive names** for features and scenarios that clearly explain what's being tested.
2. **Organize fixtures** by domain to make them easier to maintain.
3. **Test edge cases** in addition to the happy path.
4. **Keep scenarios independent** so they can be run in any order.
5. **Use appropriate assertions** to validate the exact behavior expected.
6. **Test authorization** to ensure proper access controls.
7. **Test validation rules** by sending invalid data and verifying error responses.

Sources:
- [features/tasks.feature]()
- [features/orders.feature]()
- [features/restaurants.feature]()

## Available Test Resources

These are the main resources available for testing different aspects of CoopCycle:

| Resource Type | Description | Example Files |
|---------------|-------------|---------------|
| Feature Files | Behat test scenarios | `features/tasks.feature`, `features/orders.feature` |
| Fixtures | Test data in YAML format | `features/fixtures/ORM/restaurants.yml`, `features/fixtures/ORM/users.yml` |
| Context Classes | Custom step definitions | `Tests\Behat\FeatureContext`, `Tests\Behat\JsonContext` |
| Entity Validation | Entity classes with validation constraints | `src/Entity/Task.php`, `src/Entity/Delivery.php` |
| Normalizers | Classes for JSON serialization/deserialization | `src/Serializer/TaskNormalizer.php`, `src/Serializer/DeliveryNormalizer.php` |

Sources:
- [features/tasks.feature]()
- [features/fixtures/ORM/restaurants.yml]()
- [src/Entity/Task.php]()
- [src/Serializer/TaskNormalizer.php]()

## Running Tests

Tests are executed using the Behat command-line tool. The standard command to run all tests is:

```bash
bin/behat
```

To run a specific feature file:

```bash
bin/behat features/tasks.feature
```

To run a specific scenario (by line number):

```bash
bin/behat features/tasks.feature:45
```

Sources:
- [behat.yml]()
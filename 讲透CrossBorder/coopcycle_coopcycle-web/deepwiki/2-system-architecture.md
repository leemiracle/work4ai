<!-- source: DeepWiki mcp.deepwiki.com · repo coopcycle/coopcycle-web · page 2 System Architecture · fetched 2026-11-17 -->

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


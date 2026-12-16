<!-- source: DeepWiki mcp.deepwiki.com · repo coopcycle/coopcycle-web · page 1 Overview · fetched 2026-11-17 -->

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


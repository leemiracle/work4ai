<!-- source: DeepWiki mcp.deepwiki.com · repo fleetbase/fleetbase · page 2 System Architecture · fetched 2026-11-17 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [api/composer.json](api/composer.json)
- [api/composer.lock](api/composer.lock)
- [console/package.json](console/package.json)
- [console/pnpm-lock.yaml](console/pnpm-lock.yaml)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Fleetbase's system architecture, describing how the frontend console, backend API, infrastructure services, and deployment components interact to form a complete Logistics and Supply Chain Operating System (LSOS). This page covers the high-level structure, technology stack, and integration patterns that connect all major subsystems.

For detailed information about specific subsystems, see:
- Backend implementation details: [Backend Architecture](#2.1)
- Frontend implementation details: [Frontend Architecture](#2.2)
- Extension loading mechanisms: [Extension and Package System](#2.3)
- HTTP server configuration: [Web Server Configuration](#2.4)
- Real-time communication: [Real-Time Communication](#2.5)

---

## Technology Stack Overview

Fleetbase is built on a modern, containerized architecture that separates concerns between presentation (frontend), business logic (backend), and infrastructure services.

### Core Technologies

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Frontend | Ember.js | 5.4.1 | Single-page application framework |
| Frontend Build | ember-cli | 5.4.2 | Build toolchain and development server |
| Backend | Laravel | 10.x | API framework and business logic |
| Backend Runtime | Laravel Octane + FrankenPHP | 2.3 + 1.11 | High-performance PHP execution |
| Web Server | Caddy (via FrankenPHP) | - | HTTP server and reverse proxy |
| Database | MySQL | 8.0 | Primary data persistence |
| Cache & Queue | Redis | 4-alpine | In-memory data store |
| Real-time | SocketCluster | v17.4.0 | WebSocket server |
| Container Runtime | Docker | - | Application containerization |
| Package Manager (Frontend) | pnpm | 9.5.0 | Node.js dependency management |
| Package Manager (Backend) | Composer | - | PHP dependency management |

**Sources:** [console/package.json:1-174](), [api/composer.json:1-110](), [docker/Dockerfile:1-172]()

---

## System Architecture Overview

### Complete System Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser"]
    end
    
    subgraph "Frontend - @fleetbase/console"
        EmberApp["Ember Application<br/>console/app/app.js"]
        Routes["Router<br/>console/app/router.js"]
        
        subgraph "Ember Engines"
            DevEngine["@fleetbase/dev-engine"]
            FleetOpsEngine["@fleetbase/fleetops-engine"]
            StorefrontEngine["@fleetbase/storefront-engine"]
            IAMEngine["@fleetbase/iam-engine"]
            RegistryEngine["@fleetbase/registry-bridge-engine"]
        end
        
        Services["Services<br/>session, universe,<br/>extension-manager"]
    end
    
    subgraph "Backend - fleetbase/fleetbase"
        Caddy["Caddy Web Server<br/>Caddyfile"]
        FrankenPHP["FrankenPHP Runtime"]
        OctaneServer["Laravel Octane<br/>octane:frankenphp"]
        
        subgraph "Laravel Application"
            Kernel["app/Http/Kernel.php"]
            Controllers["Controllers<br/>app/Http/Controllers"]
        end
        
        subgraph "API Packages"
            CoreAPI["fleetbase/core-api"]
            FleetOpsAPI["fleetbase/fleetops-api"]
            StorefrontAPI["fleetbase/storefront-api"]
            RegistryAPI["fleetbase/registry-bridge"]
        end
        
        QueueWorker["Queue Worker<br/>artisan queue:work"]
        Scheduler["Scheduler<br/>go-crond"]
    end
    
    subgraph "Infrastructure Services"
        MySQL["MySQL Database<br/>mysql:8.0"]
        Redis["Redis<br/>redis:4-alpine"]
        SocketCluster["SocketCluster<br/>socketcluster/socketcluster"]
    end
    
    subgraph "External Services"
        S3["AWS S3<br/>File Storage"]
        SES["Email Services<br/>SES/SendGrid/Mailgun"]
        Stripe["Stripe API<br/>stripe-php v17"]
    end
    
    Browser -->|HTTP/HTTPS| EmberApp
    EmberApp --> Routes
    Routes --> DevEngine
    Routes --> FleetOpsEngine
    Routes --> StorefrontEngine
    Routes --> IAMEngine
    Routes --> RegistryEngine
    Routes --> Services
    
    Services -->|REST API| Caddy
    Services -->|WebSocket| SocketCluster
    
    Caddy --> FrankenPHP
    FrankenPHP --> OctaneServer
    OctaneServer --> Kernel
    Kernel --> Controllers
    
    Controllers --> CoreAPI
    Controllers --> FleetOpsAPI
    Controllers --> StorefrontAPI
    Controllers --> RegistryAPI
    
    CoreAPI --> MySQL
    FleetOpsAPI --> MySQL
    StorefrontAPI --> MySQL
    RegistryAPI --> MySQL
    
    CoreAPI --> Redis
    QueueWorker --> Redis
    QueueWorker --> MySQL
    Scheduler --> MySQL
    
    CoreAPI --> S3
    CoreAPI --> SES
    CoreAPI --> Stripe
```

**Sources:** [console/package.json:34-44](), [api/composer.json:20-41](), [docker/Dockerfile:1-172](), [docker-compose.yml:1-119]()

---

## Architecture Layers

### 1. Frontend Layer (Ember.js Console)

The frontend is a **single-page application (SPA)** built with Ember.js 5.4.1, utilizing the Octane edition with modern component patterns. The application follows a modular architecture using Ember Engines for domain isolation.

#### Key Components

- **Main Application**: `@fleetbase/console` defined in `console/package.json`.
- **Core Dependencies**: 
  - `@fleetbase/ember-core` - Shared logic and base classes.
  - `@fleetbase/ember-ui` - Component library.
  - `@fleetbase/fleetops-data` - Ember Data models for FleetOps.
  
#### Extension Architecture

The console uses a custom extension system built with the `lib/fleetbase-extensions-generator` addon that discovers installed Ember Engines from `node_modules` at build time.

**Sources:** [console/package.json:2-3](), [console/package.json:29-33](), [console/package.json:34-45]()

---

### 2. Backend Layer (Laravel API)

The backend is a **Laravel 10.x application** running on **Laravel Octane with FrankenPHP**, providing a high-performance runtime.

#### Core Architecture

```mermaid
graph TB
    subgraph "HTTP Request Lifecycle"
        Request["HTTP Request<br/>Port 8000"]
        Caddy["Caddy<br/>Caddyfile"]
        FrankenPHP["FrankenPHP"]
        
        subgraph "Laravel Core"
            Octane["Laravel Octane"]
            Kernel["Kernel::handle"]
            Router["Router::dispatch"]
            Controller["Controller Action"]
        end
        
        Response["HTTP Response"]
    end
    
    Request --> Caddy
    Caddy --> FrankenPHP
    FrankenPHP --> Octane
    Octane --> Kernel
    Kernel --> Router
    Router --> Controller
    Controller --> Response
```

**Sources:** [docker/Dockerfile:158-172](), [api/composer.json:29-30]()

#### API Package System

The backend implements a **modular package architecture** where domain-specific logic is separated into Composer packages:

| Package | Purpose |
|---------|---------|
| `fleetbase/core-api` | Foundation services, authentication, and core logic. |
| `fleetbase/fleetops-api` | Fleet operations, routing, and driver management. |
| `fleetbase/storefront-api` | E-commerce, products, and storefront orders. |
| `fleetbase/registry-bridge` | Extension registry and bridge integration. |

**Sources:** [api/composer.json:23-27]()

---

### 3. Infrastructure Services Layer

#### MySQL Database

Primary relational database running MySQL 8.0. In the bundled Docker setup, it initializes with a `fleetbase` database.

**Service Name**: `database` (Docker Compose) [docker-compose.yml:11-27]()

#### Redis Cache & Queue

Redis 4-alpine serves as the primary driver for:
1. **Cache**: `CACHE_DRIVER=redis` [docker-compose.yml:48]()
2. **Queue Backend**: `QUEUE_CONNECTION=redis` [docker-compose.yml:47]()

**Service Name**: `cache` (Docker Compose) [docker-compose.yml:2-9]()

#### SocketCluster

WebSocket server providing real-time bidirectional communication.

**Service Name**: `socket` (Docker Compose) [docker-compose.yml:28-40]()
**Broadcasting**: `BROADCAST_DRIVER=socketcluster` [docker/Dockerfile:73]()

---

### 4. Background Processing

#### Queue Worker

Long-running process executing queued jobs.
**Command**: `php artisan queue:work` [docker/Dockerfile:151]()
**Service Name**: `queue` (Docker Compose) [docker-compose.yml:56-74]()

#### Scheduler (Cron)

Go-based cron daemon (`go-crond`) executing scheduled tasks.
**Command**: `go-crond --verbose root:./crontab` [docker/Dockerfile:141]()
**Service Name**: `scheduler` (Docker Compose) [docker-compose.yml:41-54]()

---

## Deployment Architecture

### Container Structure

```mermaid
graph LR
    subgraph "Docker Compose Services"
        Console["console<br/>Port 4200"]
        Application["application<br/>Port 8000"]
        Queue["queue"]
        Scheduler["scheduler"]
        Database["database<br/>Port 3306"]
        Cache["cache<br/>Redis"]
        Socket["socket<br/>Port 38000"]
    end
    
    Console -.->|API Requests| Application
    Application --> Database
    Application --> Cache
    Queue --> Database
    Queue --> Cache
    Scheduler --> Database
```

**Sources:** [docker-compose.yml:1-119]()

### Build Stages

The Dockerfile uses multi-stage builds with several target stages:

| Stage | Purpose | Entry Command |
|-------|---------|---------------|
| `base` | Common foundation with PHP 8.2 and extensions | - |
| `app` | Production application server | `php artisan octane:frankenphp` |
| `scheduler` | Cron daemon | `go-crond --verbose root:./crontab` |
| `events` | Queue worker | `php artisan queue:work` |

**Sources:** [docker/Dockerfile:3-172]()

---

## Configuration Management

### Environment-Based Configuration

The system uses a layered configuration approach:

1. **Environment Variables**: Defined in `docker-compose.yml` or `.env` files.
2. **Docker Build Args**: `ENVIRONMENT` arg used to toggle between production/development [docker/Dockerfile:81-82]().
3. **Frontend Config**: `fleetbase.config.json` mounted into the console container [docker-compose.yml:85]().

**Sources:** [docker/Dockerfile:70-82](), [docker-compose.yml:91-106]()

---

## External Service Integration

Fleetbase integrates with various external services via PHP libraries:
- **AWS S3**: `league/flysystem-aws-s3-v3` [api/composer.json:32]()
- **Stripe**: `stripe/stripe-php` [api/composer.json:40]()
- **Mail Services**: Support for Mailgun, Postmark, SendGrid, and Resend [api/composer.json:38-42]().

---

## Summary

Fleetbase's architecture is a modular, containerized LSOS that separates concerns between a modern Ember.js frontend and a high-performance Laravel/FrankenPHP backend. It leverages Redis for speed and SocketCluster for real-time capabilities, all orchestrated via Docker.

---


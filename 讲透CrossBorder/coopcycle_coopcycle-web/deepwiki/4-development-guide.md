<!-- source: DeepWiki mcp.deepwiki.com · repo coopcycle/coopcycle-web · page 4 Development Guide · fetched 2026-11-17 -->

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


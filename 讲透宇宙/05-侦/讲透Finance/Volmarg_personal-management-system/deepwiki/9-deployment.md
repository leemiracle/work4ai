<!-- source: DeepWiki mcp.deepwiki.com · repo Volmarg/personal-management-system · page 9 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-first-run.sh](docker-first-run.sh)
- [docker/nginx/nginx.conf](docker/nginx/nginx.conf)
- [docker/php-fpm/Dockerfile](docker/php-fpm/Dockerfile)
- [docker/php-fpm/php.ini](docker/php-fpm/php.ini)
- [src/.preload.php](src/.preload.php)

</details>



## Purpose and Scope

This document details the deployment process for the Personal Management System (PMS), a web application for managing personal data. It covers both standard installation and Docker-based deployment, along with the necessary configurations and requirements. The page focuses on getting the system up and running in various environments.

For information about system architecture and components, see [Core Architecture](#2).

## System Requirements

Personal Management System requires the following components to operate properly:

| Component | Version |
|-----------|---------|
| PHP       | 7.4.x   |
| MySQL/MariaDB | Any recent version |
| Node.js   | 10.22.1 |
| Web Server | Nginx/Apache |

The application has been primarily tested on Ubuntu 20.x, but can run on both Windows and Linux environments.

Sources: [README.md:120-138]()

## Deployment Options

Personal Management System can be deployed in two primary ways:

```mermaid
flowchart TD
    A["Deployment Options"] --> B["Standard Installation"]
    A --> C["Docker Deployment"]
    
    B --> D["Direct server installation"]
    B --> E["Environment setup required"]
    
    C --> F["Containerized environment"]
    C --> G["Includes all dependencies"]
```

Each approach has different prerequisites and setup processes as detailed in the following sections.

Sources: [README.md:78-89]()

## Standard Installation

The standard installation requires a manually configured environment with PHP, MySQL, and a web server.

### Prerequisites

1. PHP 7.4.x with required extensions:
   - intl
   - pdo_mysql
   - zip
   - gd

2. Composer (PHP package manager)
3. MySQL/MariaDB database
4. Web server (Nginx or Apache) configured to serve Symfony applications

### Installation Process

For standard installation, use the provided Composer script:

```
composer pms-installer
```

This script handles:
- Environment configuration
- Database setup
- Required permissions
- Initial data creation

Sources: [README.md:80-89]()

## Docker Deployment

Docker deployment encapsulates the application and all its dependencies in containers, providing an isolated environment that works consistently across different platforms.

### Docker Architecture

```mermaid
graph TD
    subgraph "Docker Environment"
        A["nginx container"] --> B["php-fpm container"]
        B --> C["mariadb container"]
        D["adminer container"] --> C
    end
    
    E["Host System (Port 8001)"] --> A
    F["Host System (Port 8081)"] --> D
```

The Docker setup consists of four main containers that work together to run the application:

| Container | Purpose | Base Image |
|-----------|---------|------------|
| nginx | Web server | nginx:alpine |
| php-fpm | PHP processing | php:7.4-fpm |
| mariadb | Database | mariadb |
| adminer | Database management UI | adminer |

Sources: [docker-compose.yml:1-35](), [docker/nginx/nginx.conf:1-26]()

### Container Details

```mermaid
graph LR
    subgraph "Docker Services"
        A["nginx:alpine"] --> B["Serves /application/public"]
        
        C["php-fpm"] --> D["PHP 7.4 with extensions"]
        D --> E["intl, pdo_mysql, zip, gd, apcu"]
        
        F["mariadb"] --> G["Stores PMS database"]
        
        H["adminer"] --> I["Database management interface"]
    end
```

#### PHP-FPM Container

The PHP-FPM container is built from a Dockerfile that:
- Uses PHP 7.4-fpm as the base image
- Installs required PHP extensions (intl, pdo_mysql, zip, gd, apcu)
- Configures PHP with a 4GB memory limit
- Installs Composer for dependency management

Sources: [docker/php-fpm/Dockerfile:1-35](), [docker/php-fpm/php.ini:1-6]()

#### Nginx Container

The Nginx container:
- Uses the nginx:alpine image
- Maps to port 8001 on the host
- Is configured to serve the application from /application/public
- Passes PHP requests to the php-fpm container

Sources: [docker-compose.yml:13-21](), [docker/nginx/nginx.conf:1-26]()

#### MariaDB Container

The MariaDB container:
- Stores the application database
- Uses a persistent volume for data storage
- Is configured with environment variables for database name and root password

Sources: [docker-compose.yml:3-12]()

#### Adminer Container

The Adminer container:
- Provides a web interface for database management
- Is accessible on port 8081 of the host

Sources: [docker-compose.yml:30-35]()

### Docker Installation Process

```mermaid
sequenceDiagram
    participant User
    participant Docker
    participant Composer
    participant PMS
    
    User->>Docker: "docker-compose up"
    Docker->>Docker: "Create containers"
    User->>Docker: "Execute docker-first-run.sh"
    Docker->>Composer: "composer install"
    Composer->>PMS: "Install dependencies"
    Docker->>PMS: "composer pms-installer-docker"
    PMS->>PMS: "Configure system"
    Docker->>PMS: "chmod 777 .env"
    PMS->>User: "System ready"
```

To deploy the system using Docker:

1. Clone the repository
   ```
   git clone https://github.com/Volmarg/personal-management-system.git
   cd personal-management-system
   ```

2. Start the Docker containers
   ```
   docker-compose up -d
   ```

3. Run the first-time setup script
   ```
   docker exec -it php-fpm bash -c "./docker-first-run.sh"
   ```

This script performs the following operations:
- Installs Composer dependencies
- Runs the Docker-specific installer
- Sets appropriate permissions for the .env file

After completion, the system should be accessible at http://localhost:8001

Sources: [docker-first-run.sh:1-3](), [docker-compose.yml:1-35]()

## Configuration Options

### Environment Variables

Key environment variables configured during deployment:

| Variable | Purpose | Default |
|----------|---------|---------|
| MYSQL_DATABASE | Database name | pms |
| MYSQL_ROOT_PASSWORD | Database root password | password |
| DATABASE_URL | Database connection string | mysql://root:password@mariadb:3306/pms |

### Persistent Data

Docker deployment uses volumes for data persistence:

- MariaDB data: `./data:/var/lib/mysql`
- Application files: `.:/application`
- Uploaded files: Stored in `/public/upload/` (excluded from Git)

Sources: [docker-compose.yml:10-11](), [docker-compose.yml:17-18](), [.gitignore:42]()

### PHP Configuration

The PHP container is configured with:

- 4GB memory limit
- APCu caching enabled
- Various PHP extensions for database, internationalization, and image processing

Sources: [docker/php-fpm/php.ini:1-6](), [docker/php-fpm/Dockerfile:3-30]()

## Post-Deployment Access

After successful deployment:

1. The application is accessible:
   - Standard installation: Depends on web server configuration
   - Docker: http://localhost:8001

2. Database management interface (Docker only):
   - http://localhost:8081

3. Default credentials from the demo:
   - Username: admin
   - Password: admin

Sources: [README.md:18-22](), [docker-compose.yml:21](), [docker-compose.yml:34]()

## Troubleshooting

### Common Issues

1. **Permissions problems**:
   - Ensure proper permissions for `var/cache/`, `var/sessions/`, and `public/upload/` directories
   - Docker: The first-run script should set these automatically

2. **Database connection issues**:
   - Check the `DATABASE_URL` in `.env`
   - For Docker: Ensure the MariaDB container is running

3. **Missing environment configuration**:
   - Verify `.env` file exists and contains necessary configurations

### Log Locations

- Application logs: `var/log/`
- Docker logs: `docker logs [container_name]`
- Nginx access logs (Docker): `/var/log/nginx/application.access.log` within the Nginx container
- PHP errors (Docker): `/var/log/nginx/application_php_errors.log` within the Nginx container

Sources: [docker/nginx/nginx.conf:6](), [docker/nginx/nginx.conf:20]()

---


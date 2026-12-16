<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 15 Docker and Development Environment · fetched 2026-11-17 -->

# Docker and Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.editorconfig](.editorconfig)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/Lint.yml](.github/workflows/Lint.yml)
- [.gitignore](.gitignore)
- [.php-cs-fixer.php](.php-cs-fixer.php)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [composer.json](composer.json)
- [docker-compose.yml](docker-compose.yml)
- [docker/.env.docker.example](docker/.env.docker.example)
- [docker/apache/Dockerfile](docker/apache/Dockerfile)
- [docker/apache/conf/httpd.conf](docker/apache/conf/httpd.conf)
- [docker/apache/conf/opencart.conf](docker/apache/conf/opencart.conf)
- [docker/nginx/Dockerfile](docker/nginx/Dockerfile)
- [docker/nginx/conf/default.conf](docker/nginx/conf/default.conf)
- [docker/nginx/conf/nginx.conf](docker/nginx/conf/nginx.conf)
- [docker/php/Dockerfile](docker/php/Dockerfile)
- [docker/php/cron/crontab](docker/php/cron/crontab)
- [docker/php/docker-opencart-entrypoint](docker/php/docker-opencart-entrypoint)
- [docker/php/supervisor/services/cron.conf](docker/php/supervisor/services/cron.conf)
- [docker/php/supervisor/services/php-fpm.conf](docker/php/supervisor/services/php-fpm.conf)
- [docker/php/supervisor/supervisord.conf](docker/php/supervisor/supervisord.conf)
- [phpstan.neon](phpstan.neon)
- [tools/Dockerfile](tools/Dockerfile)
- [tools/php-cs-fixer.phar](tools/php-cs-fixer.phar)
- [tools/phpstan.phar](tools/phpstan.phar)
- [tools/phpstan/LoadedProperty.php](tools/phpstan/LoadedProperty.php)
- [tools/phpstan/RegistryPropertyReflectionExtension.php](tools/phpstan/RegistryPropertyReflectionExtension.php)
- [upload/system/library/session/redis.php](upload/system/library/session/redis.php)
- [upload/system/storage/vendor/autoload.php](upload/system/storage/vendor/autoload.php)
- [upload/system/storage/vendor/bin/pscss](upload/system/storage/vendor/bin/pscss)
- [upload/system/storage/vendor/composer/autoload_static.php](upload/system/storage/vendor/composer/autoload_static.php)

</details>



OpenCart provides a standardized, containerized development environment using Docker and Docker Compose. This environment is designed to streamline the onboarding process by automating system requirement checks, database initialization, and web server configuration.

## Overview and Architecture

The development environment is orchestrated via `docker-compose.yml` and managed through a `Makefile` for ease of use. It supports multiple PHP versions and various web server configurations (Apache or Nginx).

### System Components
The environment consists of several core and optional services:
*   **PHP/Apache/Nginx**: The application layer, supporting PHP 8.0+ as required by the core [composer.json:25]().
*   **MySQL**: The default database engine, using MariaDB image [docker-compose.yml:117]().
*   **Optional Services**: Adminer (DB management), Redis/Memcached (caching), and PostgreSQL (alternative DB). These are enabled via Docker Compose profiles [README.md:123-141]().

### Code-to-Service Mapping
The following diagram maps the high-level system names used in the documentation to the specific Docker entities and entrypoint scripts.

**Service and Entity Mapping**
```mermaid
graph TD
    subgraph "Host Machine"
        M["Makefile"]
    end

    subgraph "Docker Compose Space"
        subgraph "App Container (PHP-FPM/Apache)"
            EP["docker-opencart-entrypoint"]
            CRON["Cron Service"]
            CLI["cli_install.php"]
        end

        subgraph "DB Container"
            MYSQL["MySQL Server"]
        end
    end

    M -- "make up" --> EP
    EP -- "Executes" --> CLI
    CLI -- "Initializes" --> MYSQL
    CRON -- "Runs Tasks" --> CLI
```
Sources: [README.md:72-83](), [docker/php/docker-opencart-entrypoint:1-50](), [docker/php/docker-opencart-entrypoint:81-96]()

## Configuration and Environment Variables

The environment configuration is primarily managed through `docker/.env.docker`. Note that OpenCart itself does not use `.env` files for application logic; this file is strictly for the Docker Compose orchestration [README.md:63-68]().

### Key Environment Variables
| Variable | Description | Default |
| :--- | :--- | :--- |
| `PHP_VERSION` | Sets the PHP version for the build | `8.4` |
| `DB_DRIVER` | Database driver for installation | `mysqli` |
| `OPENCART_HTTP_SERVER` | The base URL for the local site | `http://localhost/` |
| `OPENCART_USERNAME` | Default admin username | `admin` |
| `OPENCART_PASSWORD` | Default admin password | `admin` |
| `OPENCART_ADMIN_EMAIL` | Default admin email | `admin@example.com` |

Sources: [README.md:106-115](), [docker-compose.yml:76-89](), [docker/php/docker-opencart-entrypoint:82-92]()

## Automated Installation (Entrypoint)

The PHP container utilizes a custom entrypoint script, `docker-opencart-entrypoint` [docker/php/docker-opencart-entrypoint:1-150](), to handle the "cold start" of the application.

### Data Flow: Auto-Installation
When the container starts, the entrypoint script checks for the existence of `install.lock` [docker/php/docker-opencart-entrypoint:66](). If `install.lock` is not found and `install/cli_install.php` exists, it triggers the CLI installer to bootstrap the system. It also syncs database-related environment variables to `config.php` and `admin/config.php` if these files already exist [docker/php/docker-opencart-entrypoint:41-60]().

```mermaid
sequenceDiagram
    participant D as Docker Engine
    participant E as docker-opencart-entrypoint
    participant CLI as cli_install.php
    participant DB as MySQL
    participant FS as File System

    D->>E: Start Container (docker-opencart-entrypoint)
    E->>FS: Check for config.php and admin/config.php
    alt config.php or admin/config.php exists
        E->>E: Sync DB_DRIVER, DB_HOSTNAME, etc. from ENV to config files
    end
    E->>FS: Check for install.lock
    alt install.lock not found AND cli_install.php exists
        E->>FS: Copy config-dist.php to config.php (if not exists)
        E->>FS: Copy admin/config-dist.php to admin/config.php (if not exists)
        E->>CLI: php install/cli_install.php install --username ...
        CLI->>DB: Create database schema and import data
        CLI->>FS: Create install.lock
        E->>FS: Copy .htaccess.txt to .htaccess (if not exists)
        E->>FS: Fix file permissions (chown, chmod)
        E->>E: Setup cron
    end
    E->>D: Start Supervisord (PHP-FPM, Cron)
```
Sources: [docker/php/docker-opencart-entrypoint:1-150](), [docker/php/docker-opencart-entrypoint:66-96]()

## The CLI Installer

The `cli_install.php` script [docker/php/docker-opencart-entrypoint:81]() is the engine behind the automated setup. It bypasses the web-based wizard to perform:
1.  **Requirement Validation**: Checks for PHP version, `gd`, `curl`, `openssl`, and `mysqli` extensions.
2.  **Database Schema Creation**: Loads `db_schema.php` and executes `CREATE TABLE` statements.
3.  **Data Seeding**: Imports default data from `opencart.sql` and sets the initial admin user.

Sources: [docker/php/docker-opencart-entrypoint:81-92]()

## Task System and Cron Setup

The Docker environment includes a pre-configured cron service to handle background tasks introduced in OpenCart 4.x.

*   **Configuration**: The crontab is defined in `docker/php/cron/crontab` [docker/php/cron/crontab:1-5](). This file is copied to `/etc/cron.d/opencart` by the entrypoint script [docker/php/docker-opencart-entrypoint:128]().
*   **Execution**: It typically invokes the OpenCart task runner via CLI to process mail queues and scheduled tasks.
*   **Process Management**: In the PHP container, `supervisord` is used to manage both the PHP-FPM process and the `cron` daemon simultaneously [docker/php/supervisor/supervisord.conf:1-15](), [docker/php/supervisor/services/cron.conf:1-5](), [docker/php/supervisor/services/php-fpm.conf:1-5]().

Sources: [docker/php/supervisor/supervisord.conf:1-15](), [docker/php/cron/crontab:1-5](), [docker/php/docker-opencart-entrypoint:126-139]()

## Makefile Targets

The `Makefile` provides a high-level interface for common development tasks, abstracting complex Docker commands.

| Target | Command | Purpose |
| :--- | :--- | :--- |
| `make init` | `cp docker/.env.docker.example docker/.env.docker` | Initializes the local env file [README.md:74](). |
| `make build` | `docker-compose build` | Builds the PHP and Web server images [README.md:78](). |
| `make up` | `docker-compose up -d` | Starts the environment [README.md:82](). |
| `make down` | `docker-compose down` | Stops and removes containers [README.md:91](). |
| `make php` | `docker-compose exec php bash` | Opens a shell inside the PHP container [README.md:99](). |
| `make logs` | `docker-compose logs -f` | Follows logs from all services [README.md:95](). |
| `make help` | `grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \| sort \| awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'` | Displays all available commands [README.md:103-104](). |

Sources: [README.md:87-104](), [Makefile:1-50]()

---


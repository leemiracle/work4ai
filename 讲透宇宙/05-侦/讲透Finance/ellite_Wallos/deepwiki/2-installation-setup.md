<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 2 Installation & Setup · fetched 2026-11-12 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [admin.php](admin.php)
- [docker-compose.yaml](docker-compose.yaml)
- [health.php](health.php)
- [includes/oidc_settings.php](includes/oidc_settings.php)
- [migrations/000001.php](migrations/000001.php)
- [startup.sh](startup.sh)

</details>



This document provides comprehensive instructions for installing and configuring Wallos, an open-source personal subscription tracker. Whether you're deploying using Docker (recommended) or installing directly on a server (baremetal), this guide covers all necessary steps to get your instance up and running.

## System Requirements

Before installing Wallos, ensure your system meets the following requirements:

### Docker Deployment Requirements

- Docker Engine.
- Docker Compose (optional but recommended).

### Baremetal Deployment Requirements

- Web server (NGINX or Apache).
- PHP 8.3 with the following modules:
  - `curl`, `dom`, `gd`, `intl`, `openssl`, `sqlite3`, `zip`, `mbstring`, `fpm`.

Sources: [README.md:78-98](), [Dockerfile:1-17]()

## Deployment Options Comparison

Wallos offers two primary installation methods. Choose the one that best suits your environment and technical expertise:

| Feature | Docker Deployment | Baremetal Deployment |
|---------|-------------------|----------------------|
| **Ease of installation** | Simple one-command setup | Requires manual configuration |
| **Dependency management** | Handled automatically via `Dockerfile` | Manual installation required |
| **Updating** | Pull new image | Manual `git pull` and migration |
| **System isolation** | Containerized (Alpine-based) | Integrated with host system |
| **Init Logic** | Managed by `startup.sh` | Manual setup of DB and Crons |

### Installation Method Decision Flow

```mermaid
flowchart TD
    start["Choose Installation Method"]
    hasDocker{"Do you have Docker?"}
    expertiseLevel{"Comfortable with 
    server configuration?"}
    customization{"Need deep customization?"}
    resources{"Limited system resources?"}
    chooseDocker["Use Docker Installation
    (Recommended)"]
    chooseBaremetal["Use Baremetal Installation"]
    
    start --> hasDocker
    hasDocker -->|"Yes"| expertiseLevel
    hasDocker -->|"No"| chooseBaremetal
    expertiseLevel -->|"No"| chooseDocker
    expertiseLevel -->|"Yes"| customization
    customization -->|"Yes"| chooseBaremetal
    customization -->|"No"| resources
    resources -->|"Yes"| chooseBaremetal
    resources -->|"No"| chooseDocker
```

Sources: [README.md:74-139](), [Dockerfile:1-53]()

## Docker Installation

The Docker installation is the simplest method to deploy Wallos, with all dependencies pre-configured in a `php:8.3-fpm-alpine` base image. For details, see [Docker Deployment](#2.1).

### Docker Compose (Recommended)
The project provides a `docker-compose.yaml` for easy orchestration, supporting both basic setup and advanced configurations like OIDC and SSRF allowlists.

```yaml
services:
  wallos:
    container_name: wallos
    image: bellamy/wallos:latest
    ports:
      - "8282:80/tcp"
    environment:
      TZ: 'America/Toronto'
    volumes:
      - './db:/var/www/html/db'
      - './logos:/var/www/html/images/uploads/logos'
    restart: unless-stopped
```

### Docker Runtime Architecture
The following diagram bridges the high-level Docker components to the specific scripts and configurations defined in the codebase.

```mermaid
graph TD
    subgraph "Container_Runtime"
        ENTRY["startup.sh"]
        INIT["dumb-init"]
        NGINX_CFG["nginx.conf"]
    end

    subgraph "Code_Entities"
        PHP_FPM["php-fpm -F"]
        CRON_D["crond -f"]
        NGINX["nginx"]
        MIGRATE["endpoints/db/migrate.php"]
        HEALTH["health.php"]
        DB_INIT["endpoints/cronjobs/createdatabase.php"]
    end

    INIT --> ENTRY
    ENTRY --> PHP_FPM
    ENTRY --> CRON_D
    ENTRY --> NGINX
    ENTRY -- "Creates DB if missing" --> DB_INIT
    ENTRY -- "Runs migrations" --> MIGRATE
    NGINX_CFG -- "Configures" --> NGINX
    HEALTH -- "Used by" --> HEALTHCHECK
```

Sources: [Dockerfile:22-53](), [startup.sh:45-67](), [docker-compose.yaml:1-32](), [health.php:1-8]()

## Baremetal Installation

For direct server installation, you must manually manage the environment and background tasks. For details, see [Baremetal Deployment](#2.2).

### Installation Steps

1. **Clone & Move**: Move files to web root (e.g., `/var/www/html`).
2. **Database Init**: Rename `/db/wallos.empty.db` to `/db/wallos.db`.
3. **Permissions**: Ensure `www-data` has write access to `/db` and `/images/uploads/logos`.
4. **Migrations**: Run `php /var/www/html/endpoints/db/migrate.php`.
5. **Cron Jobs**: Add the mandatory schedules to `crontab -e`.

### Background Task Mapping
This diagram maps the natural language "Background Tasks" to the specific PHP entities that execute them via Cron.

```mermaid
graph LR
    subgraph "Natural_Language_Tasks"
        T1["Update Next Payments"]
        T2["Currency Exchange"]
        T3["Send Notifications"]
        T4["Check Updates"]
        T5["AI Recommendations"]
        T6["Yearly Cost Storage"]
    end

    subgraph "PHP_Cron_Entities"
        C1["endpoints/cronjobs/updatenextpayment.php"]
        C2["endpoints/cronjobs/updateexchange.php"]
        C3["endpoints/cronjobs/sendnotifications.php"]
        C4["endpoints/cronjobs/checkforupdates.php"]
        C5["endpoints/cronjobs/generaterecommendations.php"]
        C6["endpoints/cronjobs/storetotalyearlycost.php"]
    end

    T1 --> C1
    T2 --> C2
    T3 --> C3
    T4 --> C4
    T5 --> C5
    T6 --> C6
```

Sources: [README.md:101-119](), [startup.sh:82-89](), [Dockerfile:27-33]()

## Post-Installation Configuration

Once installed, Wallos requires initial configuration through the web interface.

- **Admin Settings**: Accessed via `admin.php`, allowing for registration management, OIDC setup, and SMTP configuration. [admin.php:11-120]()
- **OIDC/OAuth**: Can be configured via environment variables (e.g., `OIDC_ENABLED`, `OIDC_ISSUER`) or the Admin UI. [includes/oidc_settings.php:126-200]()
- **Security**: SSRF protection for webhooks and OIDC can be managed via the `SSRF_ALLOWLIST`. [admin.php:21-27](), [docker-compose.yaml:26-27]()

## Update Procedures

### Updating Docker
Simply pull the latest image and recreate the container. The `startup.sh` script will automatically run `migrate.php` to ensure the database schema is current.

### Updating Baremetal
1. Perform a `git pull`.
2. Execute the migration script manually: `php /var/www/html/endpoints/db/migrate.php`.
3. Verify that any new PHP dependencies are installed.

Sources: [README.md:123-131](), [startup.sh:67](), [migrations/000001.php:1-8]()

---


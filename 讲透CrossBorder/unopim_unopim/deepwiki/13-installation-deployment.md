<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 13 Installation & Deployment · fetched 2026-11-17 -->

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [dockerfiles/q-entrypoint.sh](dockerfiles/q-entrypoint.sh)
- [dockerfiles/q.Dockerfile](dockerfiles/q.Dockerfile)
- [dockerfiles/web-entrypoint.sh](dockerfiles/web-entrypoint.sh)
- [dockerfiles/web.Dockerfile](dockerfiles/web.Dockerfile)
- [packages/Webkul/ElasticSearch/src/Client/Fake/FakeElasticClient.php](packages/Webkul/ElasticSearch/src/Client/Fake/FakeElasticClient.php)
- [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php](packages/Webkul/Installer/src/Console/Commands/DefaultUser.php)
- [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php](packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php)
- [packages/Webkul/Installer/src/Providers/InstallerServiceProvider.php](packages/Webkul/Installer/src/Providers/InstallerServiceProvider.php)
- [packages/Webkul/Installer/tests/Feature/CommandTest.php](packages/Webkul/Installer/tests/Feature/CommandTest.php)
- [packages/Webkul/Installer/tests/UserCreateCommandTestCase.php](packages/Webkul/Installer/tests/UserCreateCommandTestCase.php)
- [phpunit.xml](phpunit.xml)
- [tests/Pest.php](tests/Pest.php)

</details>



This page provides comprehensive instructions for installing and deploying the UnoPim Product Information Management system. It covers system requirements, installation methods (traditional and Docker-based), and post-installation maintenance commands. For information about configuring the system after installation, refer to relevant sections in the [Core Components](#2.1) and [Admin Interface](#4) pages.

## System Requirements

Before installing UnoPim, ensure your server meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Server    | Apache 2    |
| RAM       | 8GB or more |
| Node.js   | 18.17.1 LTS or higher |
| PHP       | 8.2 or higher |
| Composer  | 2.5 or higher |
| MySQL     | 8.0.32 or higher |

Sources: [README.md:15-22]()

## Installation Methods

UnoPim can be installed using either traditional installation methods or Docker containers.

### Traditional Installation

Follow these steps to install UnoPim using Composer:

1. **Project Setup**:
   ```bash
   composer create-project unopim/unopim
   cd unopim
   ```

2. **Run Installer**:
   ```bash
   php artisan unopim:install
   ```

3. **Start the Application**:
   ```bash
   php artisan serve
   ```

4. **Access UnoPim**:
   Open your browser and navigate to `http://localhost:8000`.

5. **Start Queue Worker** (required for import/export operations):
   ```bash
   php artisan queue:work
   ```

Sources: [README.md:84-109]()

### Docker Installation

If you prefer using Docker, follow these steps:

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/unopim/unopim.git
   cd unopim
   ```

2. **Start Docker Containers**:
   ```bash
   docker-compose up -d
   ```

3. **Access the Application**:
   - Web Application: `http://localhost:8000`
   - MySQL Database: `localhost:3306`
   - Mailpit (for email testing): `http://localhost:8025`

> **Note**: If MySQL is already running on your system, you may need to modify the port in the `docker-compose.yml` and `.env` files.

Sources: [README.md:115-136](), [docker-compose.yml:1-49]()

## Docker Deployment Architecture

### Docker Container Architecture

```mermaid
graph TD
    subgraph "UnoPim Docker Environment"
        A["unopim-web"]
        B["unopim-mysql"]
        C["unopim-q"]
        D["unopim-mailpit"]
        E[("unopim-mysql-disk")]
    end

    A -->|"depends on"| B
    C -->|"depends on"| B
    B -->|"persists data to"| E
    
    A -->|"runs"| F["web-entrypoint.sh"]
    C -->|"runs"| G["q-entrypoint.sh"]
    
    F -->|"executes"| H["php artisan unopim:install -n"]
    G -->|"executes"| I["php artisan queue:listen"]
    
    subgraph "Exposed Ports"
        J["8000:80 (Web Application)"]
        K["3306:3306 (MySQL)"]
        L["8025:8025 (Mail Testing)"]
    end
    
    A --> J
    B --> K
    D --> L
```

The Docker setup includes:

1. **unopim-web**: Web application container that runs Apache and serves the application
2. **unopim-mysql**: MySQL database container for persistent data storage
3. **unopim-q**: Queue worker container that processes background tasks
4. **unopim-mailpit**: Mail testing container for capturing outgoing emails

The web container automatically runs the installation process on first launch and serves the application. The queue container continuously processes background jobs such as imports, exports, and notifications.

Sources: [docker-compose.yml:1-49](), [dockerfiles/web-entrypoint.sh:1-17](), [dockerfiles/q-entrypoint.sh:1-4]()

## Command-line Tools

UnoPim provides several command-line tools to manage and maintain the system.

### User Management

The `unopim:user:create` command allows you to create new users with specific roles and permissions:

```bash
php artisan unopim:user:create [options]
```

Available options:

| Option | Description |
|--------|-------------|
| `--name=` | The name of the user |
| `--email=` | The email address of the user |
| `--password=` | The password for the user |
| `--ui_locale=` | The UI locale (e.g., en_US) |
| `--timezone=` | The timezone of the user |
| `--admin` | Specify if the user is an admin |

Example for creating an admin user:

```bash
php artisan unopim:user:create --name="Admin User" --email=admin@example.com --password=securepassword --ui_locale=en_US --timezone=UTC --admin
```

If any options are omitted, the command will prompt you to provide them interactively.

Sources: [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:21-28](), [packages/Webkul/Installer/src/Console/Commands/DefaultUser.php:296-351]()

### System Maintenance

#### Image Management

The `unopim:images:purge-unused` command helps you identify and remove unused product images to free up storage space:

```bash
php artisan unopim:images:purge-unused [--dry-run]
```

Options:
- `--dry-run`: Lists unused images without deleting them

This command scans all product data, identifies images stored in the system that are no longer referenced by any product, and removes them. The dry-run option allows you to preview what would be deleted.

Sources: [packages/Webkul/Installer/src/Console/Commands/PurgeUnusedImages.php:16-191]()

## Installation Process Flow

```mermaid
flowchart TD
    A["Start Installation"] --> B{["Installation Method"]}
    
    B -->|"Traditional"| C["Run composer create-project unopim/unopim"]
    B -->|"Docker"| K["Run docker-compose up -d"]
    
    C --> D["php artisan unopim:install"]
    D --> E["Database Migration"]
    E --> F["Default User Setup"]
    F --> G["Initial Configuration"]
    G --> H["Publish Assets"]
    H --> I["php artisan serve"]
    I --> J["Access http://localhost:8000"]
    
    K --> L["Container Setup"]
    L --> M["Automatic Installation via entrypoint.sh"]
    M --> N["Database Setup in unopim-mysql"]
    N --> O["Access http://localhost:8000"]
    
    J & O --> P["Post-Installation Configuration"]
    P --> Q["Create Additional Users"]
    Q --> R["Configure Channels & Locales"]
    R --> S["Setup Products & Categories"]
```

This diagram illustrates the flow of both installation methods, from initiation to post-installation configuration.

Sources: [README.md:84-109](), [dockerfiles/web-entrypoint.sh:1-17]()

## Post-Installation Steps

After successful installation, regardless of the method used, you should:

1. **Set Up Additional Users**: Create users with appropriate roles and permissions.
   ```bash
   php artisan unopim:user:create
   ```

2. **Configure the Queue Worker**: For production use, set up a persistent queue worker using Supervisor or a similar tool.
   ```bash
   # Development environment
   php artisan queue:work
   
   # Production environment
   # Use Supervisor or systemd to keep the queue running
   ```

3. **Set Up ElasticSearch** (if needed): Configure ElasticSearch for improved product and category searching.

Sources: [README.md:105-109]()

## Troubleshooting

### Common Installation Issues

1. **Database Connection Issues**:
   - Verify database credentials in `.env` file
   - Ensure MySQL server is running and accessible

2. **Permission Problems**:
   - Ensure storage and bootstrap/cache directories are writable by the web server
   - For Docker: `chown -R 1001:1001 /var/www/html` is run automatically, but may need manual adjustment in some environments

3. **Queue Worker Not Processing Jobs**:
   - Verify queue worker is running (`php artisan queue:work`)
   - Check for errors in the Laravel log files

4. **Docker Port Conflicts**:
   - If port 8000 or 3306 is already in use, modify port mappings in `docker-compose.yml`

Sources: [dockerfiles/web-entrypoint.sh:1-17](), [README.md:134-136]()

## Testing the Installation

UnoPim includes a test suite to verify system functionality:

```bash
# Run all tests
php artisan test

# Run specific test suites
php artisan test --testsuite="Installer Test"
```

The Installer test suite specifically tests the installation and user creation commands to ensure they function correctly.

Sources: [phpunit.xml:32-34](), [packages/Webkul/Installer/tests/Feature/CommandTest.php:1-167]()

---


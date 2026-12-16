<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 9 Command Line Tools · fetched 2026-11-17 -->

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Command/AbstractCommand.php](src/Command/AbstractCommand.php)
- [src/Command/JobsCommand.php](src/Command/JobsCommand.php)
- [src/Command/SetupCommand.php](src/Command/SetupCommand.php)
- [tests/Command/JobsCommandTest.php](tests/Command/JobsCommandTest.php)
- [tests/Command/SetupCommandTest.php](tests/Command/SetupCommandTest.php)

</details>



Aimeos Laravel provides a set of command line tools that extend Laravel's Artisan command system. These tools facilitate various administrative tasks such as initializing the database, running background jobs, managing user accounts, and clearing caches. This page documents the available command line tools, their purpose, usage patterns, and implementation details.

For information about installation and setup, see [Installation and Setup](#2).

## Command Architecture

Aimeos commands follow a consistent architecture pattern, with all commands extending the `AbstractCommand` class, which itself extends Laravel's `Command` class. This provides a common foundation for all commands.

```mermaid
classDiagram
    class Command {
        <<Laravel>>
        #signature: string
        #description: string
        +handle()
    }
    
    class AbstractCommand {
        #addConfig(ctx): ContextIface
        #exec(context, fcn, sites): void
    }
    
    class SetupCommand {
        #signature: string
        #description: string
        +handle(): void
    }
    
    class JobsCommand {
        #signature: string
        #description: string
        +handle(): void
        #context(): ContextIface
    }
    
    class AccountCommand {
        #signature: string
        #description: string
        +handle(): void
    }
    
    class ClearCommand {
        #signature: string
        #description: string
        +handle(): void
    }
    
    Command <|-- AbstractCommand
    AbstractCommand <|-- SetupCommand
    AbstractCommand <|-- JobsCommand
    AbstractCommand <|-- AccountCommand
    AbstractCommand <|-- ClearCommand
```

Sources: [src/Command/AbstractCommand.php](), [src/Command/SetupCommand.php](), [src/Command/JobsCommand.php]()

### Common Command Features

The `AbstractCommand` class provides shared functionality for all Aimeos commands:

1. **Configuration Management**: The `addConfig()` method allows commands to apply configuration options passed via the command line.
2. **Multi-site Execution**: The `exec()` method provides a way to execute functions across multiple sites.

```php
// Example usage of an Aimeos command
php artisan aimeos:setup --option="setup/default/demo:1"
```

Sources: [src/Command/AbstractCommand.php:24-35]()

## Available Commands

### Setup Command

The Setup command initializes or updates the Aimeos database tables for a specific site.

#### Signature
```
aimeos:setup
    {site? : Site for updating database entries}
    {tplsite=default : Site used as template for creating the new one}
    {--q : Quiet}
    {--v=v : Verbosity level}
    {--option=* : Setup configuration, name and value are separated by colon like "setup/default/demo:1"}
```

#### Purpose
This command creates or updates database tables required by Aimeos. It can be used during initial installation and when updating to a new version.

```mermaid
flowchart TD
    A["Begin Setup Command"] --> B["Disable MShop/MAdmin Cache"]
    B --> C["Get Site Code"]
    C --> D["Get Bootstrap and Context"]
    D --> E["Run Setup with Context"]
    E --> F{"Has Demo Option?"}
    F -->|"Yes"| G["Create Demo Data"]
    F -->|"No"| H["End Setup"]
    G --> H
```

Sources: [src/Command/SetupCommand.php:46-66](), [tests/Command/SetupCommandTest.php:5-9]()

#### Example Usage
```bash
# Initialize database for default site
php artisan aimeos:setup

# Initialize database for specific site
php artisan aimeos:setup myshop

# Initialize database without demo data
php artisan aimeos:setup --option=setup/default/demo:0

# Update database with detailed output
php artisan aimeos:setup --v=vv
```

### Jobs Command

The Jobs command executes Aimeos background job controllers.

#### Signature
```
aimeos:jobs
    {jobs : One or more job controller names like "admin/job customer/email/watch"}
    {site? : Site codes to execute the jobs for like "default unittest" (none for all)}
    {--option= : Setup configuration, name and value are separated by colon like "setup/default/demo:1"}
```

#### Purpose
This command runs scheduled or maintenance tasks defined as job controllers. Jobs can be run for specific sites or all sites.

```mermaid
flowchart TD
    A["Begin Jobs Command"] --> B["Parse Job Names"]
    B --> C["Create Context Object"]
    C --> D["Get View & I18n Objects"]
    D --> E["Loop Through Sites"]
    E --> F["For Each Site"]
    F --> G["Setup Site Context"]
    G --> H["Process Jobs in Parallel"]
    H --> I["Wait for Completion"]
    I --> J["End Jobs Command"]
```

Sources: [src/Command/JobsCommand.php:43-67](), [tests/Command/JobsCommandTest.php:5-8]()

#### Common Job Controllers
| Controller Path | Purpose |
|-----------------|---------|
| `admin/job` | Administrative maintenance tasks |
| `customer/email/watch` | Sends notifications for product watches |
| `catalog/import/csv` | Imports catalog data from CSV files |
| `order/email/delivery` | Sends delivery status emails |
| `order/email/payment` | Sends payment status emails |
| `product/export` | Exports product data |
| `supplier/import/csv` | Imports supplier data from CSV files |

#### Example Usage
```bash
# Run email watch job for the default site
php artisan aimeos:jobs "customer/email/watch"

# Run multiple jobs for multiple sites
php artisan aimeos:jobs "admin/job order/email/payment" "default myshop"

# Run job with specific configuration
php artisan aimeos:jobs "catalog/index" --option="controller/jobs/catalog/index/domains:product,price,text"
```

### Account Command

The Account command manages user accounts in the Aimeos system.

#### Signature
```
aimeos:account
    {email : E-Mail address of the user}
    {site=default : Site code to create the user in}
    {--password= : Password for the account}
    {--super : If account should have super user privileges}
    {--admin : If account should have admin privileges}
    {--editor : If account should have editor privileges}
    {--api : If account should have API privileges}
```

#### Purpose
This command creates or updates user accounts in the Aimeos system with various privilege levels.

```mermaid
flowchart TD
    A["Begin Account Command"] --> B["Get Site & Email"]
    B --> C["Create Context"]
    C --> D{"Account Exists?"}
    D -->|"No"| E["Create New Account"]
    D -->|"Yes"| F["Update Existing Account"]
    E --> G{"Set Privileges"}
    F --> G
    G -->|"--super"| H["Grant Super User Rights"]
    G -->|"--admin"| I["Grant Admin Rights"]
    G -->|"--editor"| J["Grant Editor Rights"]
    G -->|"--api"| K["Grant API Rights"]
    H --> L["Save Account"]
    I --> L
    J --> L
    K --> L
    L --> M["End Account Command"]
```

#### Example Usage
```bash
# Create a regular user
php artisan aimeos:account user@example.com --password=secret

# Create an admin user for specific site
php artisan aimeos:account admin@example.com myshop --password=secret --admin

# Create a super user with all privileges
php artisan aimeos:account super@example.com --password=secret --super
```

### Clear Command

The Clear command clears various caches used by Aimeos.

#### Signature
```
aimeos:clear
    {site? : Site codes to clear the caches for like "default unittest" (none for all)}
    {--a|all : Clear all caches}
    {--c|config : Clear configuration cache}
    {--t|template : Clear template cache}
```

#### Purpose
This command clears different types of caches to ensure that changes to configuration, templates, or other elements take effect.

```mermaid
flowchart TD
    A["Begin Clear Command"] --> B["Parse Options"]
    B --> C{"Which Cache to Clear?"}
    C -->|"--all"| D["Clear All Caches"]
    C -->|"--config"| E["Clear Config Cache"]
    C -->|"--template"| F["Clear Template Cache"]
    D --> G["For Each Site"]
    E --> G
    F --> G
    G --> H["Apply Site-Specific Clearing"]
    H --> I["End Clear Command"]
```

#### Example Usage
```bash
# Clear all caches for all sites
php artisan aimeos:clear --all

# Clear template cache for default site
php artisan aimeos:clear default --template

# Clear configuration cache for specific site
php artisan aimeos:clear myshop --config
```

## Command Execution Process

The following diagram illustrates the general process of how Aimeos commands execute across multiple sites:

```mermaid
sequenceDiagram
    participant User
    participant Artisan as "Laravel Artisan"
    participant Command as "Aimeos Command"
    participant AbstractCommand as "AbstractCommand.exec()"
    participant SiteManager as "Site Manager"
    participant Context as "Context Object"
    participant Core as "Aimeos Core"
    
    User->>Artisan: php artisan aimeos:command
    Artisan->>Command: handle()
    Command->>AbstractCommand: exec(context, function, sites)
    AbstractCommand->>SiteManager: search(filter)
    SiteManager-->>AbstractCommand: Site Items
    
    loop For Each Site
        AbstractCommand->>Context: Clone & Configure for Site
        AbstractCommand->>Core: Execute Command Function
        Core-->>AbstractCommand: Result
    end
    
    AbstractCommand-->>Command: Return
    Command-->>Artisan: Return Status
    Artisan-->>User: Display Output
```

Sources: [src/Command/AbstractCommand.php:44-91]()

## Integration with Laravel Task Scheduling

Aimeos commands can be integrated into Laravel's task scheduling system to run them automatically at specified intervals:

```php
// In app/Console/Kernel.php
protected function schedule(Schedule $schedule)
{
    // Run email watch job daily
    $schedule->command('aimeos:jobs "customer/email/watch"')
             ->daily();
    
    // Run order cleanup weekly
    $schedule->command('aimeos:jobs "order/cleanup"')
             ->weekly();
    
    // Run full index rebuild nightly
    $schedule->command('aimeos:jobs "index/rebuild"')
             ->dailyAt('01:00');
}
```

## Command Implementation Architecture

The following diagram shows how the commands integrate with the overall Aimeos architecture:

```mermaid
graph TD
    subgraph "Laravel Framework"
        Artisan["Artisan Command System"]
        Schedule["Task Scheduler"]
    end
    
    subgraph "Aimeos Commands"
        AbstractCommand["AbstractCommand Base Class"]
        SetupCmd["SetupCommand"]
        JobsCmd["JobsCommand"]
        AccountCmd["AccountCommand"]
        ClearCmd["ClearCommand"]
    end
    
    subgraph "Aimeos Core Services"
        Context["Context Service"]
        Bootstrap["Aimeos Bootstrap"]
        Setup["Setup Manager"]
        JobController["Job Controllers"]
        UserManager["User Manager"]
        CacheManager["Cache Manager"]
    end
    
    subgraph "External Systems"
        Database[(Database)]
        FileSystem[(File System)]
        CacheStorage[(Cache Storage)]
    end
    
    Artisan --> AbstractCommand
    Schedule --> Artisan
    
    AbstractCommand --> SetupCmd
    AbstractCommand --> JobsCmd
    AbstractCommand --> AccountCmd
    AbstractCommand --> ClearCmd
    
    SetupCmd --> Context
    SetupCmd --> Bootstrap
    SetupCmd --> Setup
    
    JobsCmd --> Context
    JobsCmd --> JobController
    
    AccountCmd --> Context
    AccountCmd --> UserManager
    
    ClearCmd --> Context
    ClearCmd --> CacheManager
    
    Context --> Database
    Context --> FileSystem
    Context --> CacheStorage
    
    Setup --> Database
    JobController --> Database
    UserManager --> Database
    CacheManager --> CacheStorage
```

Sources: [src/Command/AbstractCommand.php](), [src/Command/SetupCommand.php](), [src/Command/JobsCommand.php]()

## Best Practices for Command Usage

1. **Always specify site codes** when working with multi-site installations to avoid unintended operations on all sites.
2. **Run setup commands during maintenance windows** as they may temporarily affect database performance.
3. **Schedule resource-intensive jobs** during off-peak hours to minimize impact on performance.
4. **Use appropriate verbosity levels** to diagnose issues (e.g., `--v=vv` for detailed output).
5. **Test commands on staging environments** before running them on production.
6. **Add commands to version-controlled deployment scripts** to ensure consistency across environments.

## Troubleshooting

| Issue | Possible Solution |
|-------|-------------------|
| Command times out | Increase PHP CLI timeout settings or run resource-intensive parts separately |
| Database errors | Verify database credentials and permissions in your Laravel `.env` file |
| Memory exhaustion | Increase PHP memory limit for CLI (`memory_limit` in php.ini) |
| Job failures | Check logs for specific error messages; run with increased verbosity |
| Site not found | Verify site code exists in database; check for typos |

---


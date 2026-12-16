<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 2 Installation and Setup · fetched 2026-11-17 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.coveralls.yml](.coveralls.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [tests/AimeosTestAbstract.php](tests/AimeosTestAbstract.php)

</details>



This document provides a comprehensive guide for installing and configuring the Aimeos Laravel e-commerce package in your existing Laravel application. It covers system requirements, database preparation, package installation, and initial configuration steps.

For more detailed information about specific aspects of the setup process, please refer to the sub-pages:
- [Basic Installation](#2.1) - Step-by-step instructions for installing via Composer
- [Configuration](#2.2) - Detailed configuration options after installation
- [Database Setup](#2.3) - Database configuration specifics
- [Multi-shop Setup](#2.4) - Instructions for setting up multiple shops in one installation

## System Requirements

Before installing Aimeos, ensure your environment meets these prerequisites:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Linux/Unix, WAMP/XAMP, or MacOS |
| PHP | >= 8.1 |
| Database | MySQL >= 5.7.8, MariaDB >= 10.2.2, PostgreSQL 9.6+, or SQL Server 2019+ |
| Web Server | Apache, Nginx, or PHP's built-in server (for testing only) |
| Composer | 2.1+ |

Sources: [README.md:142-151](), [.circleci/config.yml:6-86]()

## Installation Process Overview

The following diagram illustrates the complete Aimeos installation flow from prerequisites to verification:

```mermaid
flowchart TD
    A["System Requirements Check"] --> B["Database Setup"]
    B --> C["Composer Package Installation"]
    C --> D["Publish Assets & Config"]
    D --> E["Database Migration"]
    E --> F["aimeos:setup Command"]
    F --> G["Authentication Configuration"]
    G --> H["Admin Account Creation"]
    H --> I["Environment Configuration"]
    I --> J["Installation Verification"]

    subgraph "Laravel Application"
        C
        D
        E
        F
        G
        H
        I
    end
```

Sources: [README.md:119-130](), [README.md:205-252]()

## Database Setup

Aimeos stores all shop data in a database, which must be created before installation.

### Supported Databases

| Database | Support Level | Minimum Version |
|----------|---------------|-----------------|
| MySQL | Full | 5.7.8+ |
| MariaDB | Full | 10.2.2+ |
| PostgreSQL | Full | 9.6+ |
| SQL Server | Full | 2019+ |

**Note:** SQLite is NOT supported.

### Database Configuration

1. Create a database for your Aimeos shop
2. Configure the database connection in your Laravel `.env` file:

```
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=aimeos
DB_USERNAME=root
DB_PASSWORD=
```

For MySQL versions prior to 5.7.8 or MariaDB versions prior to 10.2.2, you must modify the charset configuration in `config/database.php`:

```php
'connections' => [
    'mysql' => [
        // ...
        'charset' => 'utf8',
        'collation' => 'utf8_unicode_ci',
        // ...
    ]
]
```

**Important:** Ensure your MySQL server creates InnoDB tables by default, as MyISAM tables will cause foreign key constraint errors.

Sources: [README.md:156-207](), [tests/AimeosTestAbstract.php:11-37]()

## Composer Installation

Aimeos is installed via Composer using the following steps:

1. Ensure Composer 2.1+ is available:
   ```bash
   wget https://getcomposer.org/download/latest-stable/composer.phar -O composer
   ```

2. Add these lines to your Laravel application's `composer.json`:
   ```json
   "prefer-stable": true,
   "minimum-stability": "dev",
   "require": {
       "aimeos/aimeos-laravel": "~2024.10",
       ...
   },
   "scripts": {
       "post-update-cmd": [
           "@php artisan vendor:publish --tag=laravel-assets --ansi --force",
           "@php artisan vendor:publish --tag=public --ansi",
           "\\Aimeos\\Shop\\Composer::join"
       ],
       ...
   }
   ```

3. Install the package:
   ```bash
   php composer update -W
   ```

Sources: [README.md:210-240](), [composer.json:1-60]()

## Package Dependencies

This diagram shows the main Aimeos package dependencies that will be installed with the Laravel package:

```mermaid
graph TD
    subgraph "Core Package"
        A["aimeos/aimeos-core"] --> B["Core Libraries"]
    end
    
    subgraph "Integration Packages"
        C["aimeos/ai-laravel"] --> D["Laravel Integration"]
    end
    
    subgraph "Interface Packages"
        E["aimeos/ai-admin-jqadm"] --> F["Admin Interface"]
        G["aimeos/ai-admin-jsonadm"] --> H["Admin JSON API"]
        I["aimeos/ai-admin-graphql"] --> J["GraphQL API"]
        K["aimeos/ai-client-html"] --> L["Shop Frontend"]
        M["aimeos/ai-client-jsonapi"] --> N["JSON REST API"]
        O["aimeos/ai-cms-grapesjs"] --> P["CMS Editor"]
    end
    
    subgraph "Controller Packages"
        Q["aimeos/ai-controller-jobs"] --> R["Background Jobs"]
        S["aimeos/ai-controller-frontend"] --> T["Frontend Controllers"]
    end
    
    AimeosLaravel["aimeos/aimeos-laravel"] --> A
    AimeosLaravel --> C
    AimeosLaravel --> E
    AimeosLaravel --> G
    AimeosLaravel --> I
    AimeosLaravel --> K
    AimeosLaravel --> M
    AimeosLaravel --> O
    AimeosLaravel --> Q
    AimeosLaravel --> S
```

Sources: [composer.json:16-31]()

## Post-Installation Setup

After installing the Aimeos package, complete the following steps:

### Publishing Assets and Configuration

Publish configuration files and assets:

```bash
php artisan vendor:publish --tag=config --tag=public
```

This command publishes:
- Configuration files to `config/shop.php`
- Public assets to the `public/` directory

### Database Migration

Run Laravel migrations to create required database tables:

```bash
php artisan migrate
```

### Initial Setup

Initialize the shop with the Aimeos setup command:

```bash
php artisan aimeos:setup
```

To install demo data (recommended for new installations), add the `--option` flag:

```bash
php artisan aimeos:setup --option=setup/default/demo:1
```

Sources: [README.md:242-252]()

## Authentication Setup

Aimeos requires Laravel's authentication system for user management and admin access.

### Installing Authentication

1. Install a Laravel authentication system (Breeze is recommended for simplicity):

```bash
composer require laravel/breeze
php artisan breeze:install
npm install && npm run build
```

When prompted, select "Blade" as the stack type.

2. Modify the profile routes in `routes/web.php` to avoid conflicts with Aimeos routes:

```php
Route::middleware('auth')->group(function () {
    Route::get('/profile/me', [ProfileController::class, 'edit'])->name('profile.edit');
    Route::patch('/profile/me', [ProfileController::class, 'update'])->name('profile.update');
    Route::delete('/profile/me', [ProfileController::class, 'destroy'])->name('profile.destroy');
});
```

### Configuring Admin Authorization

Add this code to the `boot()` method in `app/Providers/AppServiceProvider.php`:

```php
public function boot()
{
    // Keep any existing code here

    \Illuminate\Support\Facades\Gate::define('admin', function($user, $class, $roles) {
        if( isset( $user->superuser ) && $user->superuser ) {
            return true;
        }
        return app( '\Aimeos\Shop\Base\Support' )->checkUserGroup( $user, $roles );
    });
}
```

### Creating an Admin Account

Create an admin account with superuser privileges:

```bash
php artisan aimeos:account --super <email>
```

You will be prompted to enter a password for this account.

Sources: [README.md:254-319]()

## Final Configuration

### Environment Configuration

Update your `.env` file with the correct URL and session driver:

```
APP_URL=http://127.0.0.1:8000
SESSION_DRIVER=file
```

**Important:** The `file` session driver is required for proper shopping basket functionality.

### Directory Permissions

If your `./public` directory isn't writable by the web server, create these directories with appropriate permissions:

```bash
mkdir public/aimeos public/vendor
chmod 777 public/aimeos public/vendor
```

For production environments, use more specific permissions based on your server setup.

Sources: [README.md:321-345]()

## Service Provider Integration

This diagram shows how the Aimeos `ShopServiceProvider` integrates with Laravel:

```mermaid
flowchart TD
    subgraph "Laravel Application"
        A["Laravel Service Container"]
        B["Route Service Provider"]
        C["View Service Provider"]
    end
    
    subgraph "Aimeos Integration"
        D["ShopServiceProvider"]
        E["Aimeos\\Shop\\Composer"]
        
        subgraph "Services"
            F["Context Service"]
            G["Shop Service"]
            H["Locale Service"]
            I["I18n Service"]
            J["View Service"]
        end
        
        subgraph "Commands"
            K["aimeos:setup"]
            L["aimeos:account"]
            M["aimeos:jobs"]
            N["aimeos:clear"]
        end
        
        subgraph "Routes"
            O["Frontend Routes"]
            P["Admin Routes"]
            Q["JSON API Routes"]
            R["GraphQL Routes"]
        end
    end
    
    A --> D
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
    D --> N
    D --> O
    D --> P
    D --> Q
    D --> R
    
    B <--> O
    B <--> P
    B <--> Q
    B <--> R
    
    C <--> J
```

Sources: [composer.json:53-59]()

## Testing Installation

### Starting the Development Server

For testing, use Laravel's built-in development server:

```bash
php artisan serve
```

### Accessing the Frontend

Access the shop frontend at:
- For Aimeos 2024.x+: http://127.0.0.1:8000/shop/search
- For Aimeos 2023.x: http://127.0.0.1:8000/shop

### Accessing the Backend

Access the admin interface at:
http://127.0.0.1:8000/admin

Log in with the email address and password of the admin account you created earlier.

**Note:** Ensure you're not already logged in as a non-admin user when trying to access the admin interface.

### Home Page Integration (Optional)

To replace Laravel's default home page with the Aimeos catalog page, add this route to `routes/web.php`:

```php
Route::group(['middleware' => ['web']], function () {
    Route::get('/', '\Aimeos\Shop\Controller\CatalogController@homeAction')->name('aimeos_home');
});
```

Sources: [README.md:346-395]()

## Development Configuration

For development environments, disable the content cache by adding this configuration to `config/shop.php`:

```php
'madmin' => [
    'cache' => [
        'manager' => [
            'name' => 'None',
        ],
    ],
],
```

Sources: [README.md:397-411]()

## Next Steps

After completing the installation and setup, you can:

- Learn about further configuration options: [Configuration](#2.2)
- Configure database settings: [Database Setup](#2.3)
- Set up multiple shops: [Multi-shop Setup](#2.4)
- Explore front-end customization: [Frontend Shop](#4)
- Understand the admin interface: [Admin Interface](#5)
- Integrate via API: [API Layer](#6)

---


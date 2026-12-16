<!-- source: DeepWiki mcp.deepwiki.com · repo Sylius/Sylius · page 7 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/routes/sylius_api.yaml](config/routes/sylius_api.yaml)

</details>



This guide provides practical guidance for developers working with or extending the Sylius e-commerce platform. It covers environment setup, configuration patterns, extension points, and the CI/CD infrastructure.

Sylius is built on **Symfony 6.4/7.2** and requires **PHP 8.2+**. It utilizes a monorepo structure where business logic is separated into decoupled Components and Symfony integration is handled via Bundles.

## 7.1 Installation & Setup

Sylius supports multiple installation methods, with Docker being the recommended approach for a consistent development environment.

### Environment Architecture
The development environment orchestrates several containers to provide a full e-commerce stack.

```mermaid
graph TD
    subgraph "Docker Development Stack"
        PHP["php (PHP-FPM 8.2+)"]
        NGINX["nginx (Web Server)"]
        DB["mysql (Database)"]
        MAIL["mailhog (Email Testing)"]
        NODE["node (Asset Compilation)"]
    end

    USER["Developer"] -- "HTTP :80" --> NGINX
    NGINX -- "FastCGI" --> PHP
    PHP -- "PDO" --> DB
    PHP -- "SMTP" --> MAIL
    NODE -- "Yarn/Encore" --> PHP
```

*   **Docker:** Uses `.docker/` configurations and `docker-compose.yml` to define services.
*   **Composer:** Primary dependency manager for PHP packages.
*   **Yarn/Webpack Encore:** Manages frontend assets for Admin and Shop bundles.
*   **Bunnyshell:** Used for ephemeral preview environments in PRs.

For detailed instructions, see [Installation & Setup](#7.1).

Sources: [docker-compose.yml:1-50](), [composer.json:1-20]()

## 7.2 Configuration System

Sylius leverages Symfony's flexible configuration system, using a hierarchy of YAML and XML files to manage bundle settings, security, and routing.

### Routing Configuration
The API routing is prefixed and imported from the `SyliusApiBundle`.

```yaml
sylius_api:
    resource: "@SyliusApiBundle/Resources/config/routing.yml"
    prefix: "%sylius.security.api_route%"
```

*   **Bundle Configs:** Located in `src/Sylius/Bundle/*/Resources/config/`.
*   **App Configs:** Located in `config/packages/`.
*   **Environment Overrides:** Managed via `.env` files and `config/packages/{env}/`.

For details on the configuration processing and parameters, see [Configuration System](#7.2).

Sources: [config/routes/sylius_api.yaml:1-4](), [config/bundles.php:1-30]()

## 7.3 Extending Sylius

Sylius is designed for extensibility. Developers can customize almost every part of the system without modifying core files.

### Extension Strategies
| Strategy | Use Case | Code Entity |
| :--- | :--- | :--- |
| **Service Decoration** | Modify or wrap existing service logic | `Symfony\Component\DependencyInjection\Compiler\CompilerPassInterface` |
| **Event Listeners** | Hook into the lifecycle of orders or products | `Symfony\Component\EventDispatcher\EventSubscriberInterface` |
| **Resource Overriding** | Change the model class for an entity | `sylius_resource.resources` configuration |
| **Grid Customization** | Add columns or filters to admin tables | `sylius_grid.grids` configuration |

For a deep dive into plugin development and decoration patterns, see [Extending Sylius](#7.3).

Sources: [src/Sylius/Bundle/ResourceBundle/Resources/config/services.xml:1-50]()

## 7.4 CI/CD Pipeline

The project uses **GitHub Actions** for continuous integration, ensuring code quality through a rigorous matrix of tests and static analysis.

### CI Workflow Mapping
The pipeline associates specific checks with the codebase to prevent regressions.

```mermaid
graph LR
    subgraph "GitHub Actions Pipeline"
        STATIC["Static Analysis (PHPStan)"]
        SPEC["Specs (PHPSpec)"]
        UNIT["Unit Tests (PHPUnit)"]
        BEHAT["BDD Tests (Behat)"]
    end

    SRC["src/Sylius/Component"] --> SPEC
    SRC["src/Sylius/Bundle"] --> UNIT
    SRC --> STATIC
    APP["Features/"] --> BEHAT
```

*   **Matrix:** Tests are run against MySQL, MariaDB, and PostgreSQL.
*   **Quality Gates:** Includes PHPStan (Level 8+), Psalm, and ECS for coding standards.
*   **Bunnyshell:** Automatically deploys a "Preview Environment" for each Pull Request.

For details on workflow definitions and test suites, see [CI/CD Pipeline](#7.4).

Sources: [Makefile:1-100](), [behat.yml.dist:1-50]()

## 7.5 Dependency Management

Sylius is managed as a monorepo. While it appears as one repository, it consists of multiple standalone components and bundles.

*   **Composer:** Manages PHP dependencies and version constraints.
*   **Monorepo Split:** Components (e.g., `Sylius/Component/Order`) can be used independently of the full framework.
*   **Asset Management:** Uses `package.json` and `yarn.lock` for managing JavaScript and CSS dependencies.

For details on conflict resolution and the monorepo structure, see [Dependency Management](#7.5).

Sources: [composer.json:1-150](), [package.json:1-50]()

---


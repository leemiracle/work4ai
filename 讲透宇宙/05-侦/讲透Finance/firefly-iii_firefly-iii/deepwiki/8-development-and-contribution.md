<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · page 8 Development and Contribution · fetched 2026-11-12 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/fr.yml](.github/ISSUE_TEMPLATE/fr.yml)
- [.github/contributing.md](.github/contributing.md)
- [.github/label-actions.yml](.github/label-actions.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/security.md](.github/security.md)
- [.github/support.md](.github/support.md)
- [.github/workflows/cleanup.yml](.github/workflows/cleanup.yml)
- [.github/workflows/close-duplicates.yml](.github/workflows/close-duplicates.yml)
- [.github/workflows/closed-issues.yml](.github/workflows/closed-issues.yml)
- [.github/workflows/depsreview.yml](.github/workflows/depsreview.yml)
- [.github/workflows/issues-reply-old-versions.yml](.github/workflows/issues-reply-old-versions.yml)
- [.github/workflows/label-actions.yml](.github/workflows/label-actions.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [THANKS.md](THANKS.md)
- [agents.md](agents.md)
- [app/Handlers/Observer/DeletedAccountObserver.php](app/Handlers/Observer/DeletedAccountObserver.php)
- [app/Http/Controllers/Auth/TwoFactorController.php](app/Http/Controllers/Auth/TwoFactorController.php)
- [app/Http/Controllers/Json/IntroController.php](app/Http/Controllers/Json/IntroController.php)
- [app/Http/Controllers/Profile/MfaController.php](app/Http/Controllers/Profile/MfaController.php)
- [app/Providers/FireflySessionProvider.php](app/Providers/FireflySessionProvider.php)
- [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php](app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php)
- [config/breadcrumbs.php](config/breadcrumbs.php)
- [config/google2fa.php](config/google2fa.php)
- [config/intro.php](config/intro.php)
- [readme.md](readme.md)
- [releases.md](releases.md)

</details>



This guide provides a high-level overview for developers who want to contribute to Firefly III. It covers the development environment, project architecture, contribution rules, release process, and points to detailed child pages for testing, console commands, and CI/CD pipelines.

## Development Environment Setup

Firefly III is a Laravel-based application requiring standard PHP and Node.js tooling.

### Requirements
*   **PHP 8.3+**: The core runtime and language environment. [`composer.json:67-83`]()
*   **Extensions**: `mbstring`, `intl`, `zip`, `bcmath`, `gd`, and standard database drivers. `[.github/workflows/release.yml:83-86]()`
*   **Composer**: For PHP dependency management.
*   **Node.js & npm**: For compiling frontend assets via npm workspaces and Vite. `[.github/workflows/release.yml:45-47]()`

### Local Setup
1.  **Clone and Install**:
    ```bash
    git clone https://github.com/firefly-iii/firefly-iii.git
    composer install
    npm install
    ```
2.  **Environment Configuration**: Copy `.env.example` to `.env` and configure your database credentials.
3.  **Build Assets**: Compile frontend assets using npm workspaces.
    ```bash
    npm run build --workspace=v3
    ```
    Sources: `[.github/workflows/release.yml:184-189]()`

## Project Architecture

Firefly III follows a layered architecture that separates the HTTP and API request layers from core services, repositories, and Eloquent models.

### System Flow Diagram
This diagram maps high-level request handling to specific code entities across the system.

```mermaid
graph TD
    subgraph "Entry Points"
        Web["Web Routes"] --> Controller["BaseController"]
        API["API Routes"] --> APIController["FireflyIII\Api\V1\Controllers\Controller"]
        CLI["Artisan CLI"] --> Commands["Console Commands"]
    end

    subgraph "Logic Layer"
        APIController --> Services["Services"]
        APIController --> Repositories["Repositories"]
        Services --> Repositories
    end

    subgraph "Data Access"
        Repositories --> Models["Eloquent Models"]
        Models --> DB[("Database")]
    end

    subgraph "Response Formatting"
        APIController --> Transformers["FireflyIII\Transformers\AbstractTransformer"]
        Controller --> Twig["Blade/Twig Templates"]
    end
```
Sources: [`app/Api/V1/Controllers/Controller.php:1-60`]()

## Contribution Guidelines and Rules

To maintain code quality and prevent low-effort spam or automated pull requests, Firefly III enforces strict contribution policies:

*   **Pre-approval**: Pull requests introducing new financial concepts, or exceeding 25 lines of changes, must be discussed with the maintainer prior to submission. `[.github/pull_request_template.md:5-7]()`
*   **Security Policy**: Security vulnerabilities must be reported privately to `james@firefly-iii.org` rather than through public GitHub issues. `[.github/security.md:50-64]()`
*   **AI Disclosure**: Contributors must explicitly disclose any AI tool usage (such as for code generation or documentation) within the pull request template. `[.github/pull_request_template.md:38-54]()`

Sources: `[.github/pull_request_template.md:1-61]()`, `[.github/security.md:1-106]()`

## Child Pages Overview

For deeper technical details, refer to the following child pages:

-   **Testing Infrastructure** (#8.1) — Test suite structure, PHPUnit configuration, database factories, and common test patterns.
-   **Console Commands and Maintenance** (#8.2) — Artisan commands across Correction, Upgrade, Integrity, Tools, and System namespaces, plus the cron runner.
-   **CI, Code Quality and Release Pipeline** (#8.3) — GitHub Actions workflows, issue automation configurations, Mago, PHPStan, PHPCS rules, and the release mechanism.

## Release and Versioning Pipeline

Releases are handled automatically via GitHub Actions workflows defined in `[.github/workflows/release.yml]()`. The pipeline validates code style, runs static analysis, updates translations via Crowdin, builds frontend assets, and tags new versions.

```mermaid
graph LR
    Dev["develop"] -- "Merge" --> Main["main"]
    Main -- "Workflow: release.yml" --> Tag["Tag (vX.Y.Z)"]
    Tag --> Docker["Docker Build"]
    Tag --> GHRelease["GitHub Release"]
```
Sources: `[.github/workflows/release.yml:1-21]()`

### Key Development Entities

| Entity | Path | Role |
| :--- | :--- | :--- |
| **API Base Controller** | `app/Api/V1/Controllers/Controller.php` | Base controller class for all V1 REST API endpoints. |
| **Pull Request Template** | `.github/pull_request_template.md` | Enforces contribution rules and AI usage disclosures. |
| **Security Policy** | `.github/security.md` | Outlines vulnerability reporting procedures and private disclosure rules. |
| **Release Workflow** | `.github/workflows/release.yml` | CI/CD automation pipeline for testing, linting, and releases. |

Sources: [`app/Api/V1/Controllers/Controller.php:1-60`]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 10 Development & Operations · fetched 2026-11-12 -->

# Development & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chart-ci.yml](.github/workflows/chart-ci.yml)
- [.github/workflows/chart-release.yml](.github/workflows/chart-release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/flutter-build.yml](.github/workflows/flutter-build.yml)
- [.github/workflows/google-play-upload.yml](.github/workflows/google-play-upload.yml)
- [.github/workflows/helm-publish.yml](.github/workflows/helm-publish.yml)
- [.github/workflows/ios-testflight.yml](.github/workflows/ios-testflight.yml)
- [.github/workflows/llm-evals.yml](.github/workflows/llm-evals.yml)
- [.github/workflows/mobile-build.yml](.github/workflows/mobile-build.yml)
- [.github/workflows/mobile-release.yml](.github/workflows/mobile-release.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.sure-version](.sure-version)
- [README.md](README.md)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/users/_user_menu.html.erb](app/views/users/_user_menu.html.erb)
- [charts/sure/Chart.yaml](charts/sure/Chart.yaml)
- [charts/sure/templates/cnpg-cluster.yaml](charts/sure/templates/cnpg-cluster.yaml)
- [charts/sure/templates/redis-operator-replication.yaml](charts/sure/templates/redis-operator-replication.yaml)
- [charts/sure/templates/redis-operator-sentinel.yaml](charts/sure/templates/redis-operator-sentinel.yaml)
- [charts/sure/tests/cnpg-backup_test.yaml](charts/sure/tests/cnpg-backup_test.yaml)
- [charts/sure/tests/cnpg-plugins_test.yaml](charts/sure/tests/cnpg-plugins_test.yaml)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/version.rb](config/initializers/version.rb)
- [config/storage.yml](config/storage.yml)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [mobile/assets/icon/app_icon.png](mobile/assets/icon/app_icon.png)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



This page provides an overview of the development workflow, testing infrastructure, CI/CD pipelines, and operational practices for the Sure application. It covers the complete lifecycle from local development through production deployment, including code quality checks, automated testing, multi-platform builds, and release management.

For detailed instructions on specific topics:
- Setting up a local development environment: see [Local Development Setup](#10.1)
- Test suite structure and execution: see [Testing Strategy](#10.2)
- Detailed CI/CD pipeline configuration: see [CI/CD Pipeline](#10.3)
- Error tracking and analytics setup: see [Monitoring & Observability](#10.4)
- Generating sample data: see [Demo Data & Development Tools](#10.5)
- Extending financial providers: see [Provider Generator & Extension Points](#10.6)

---

## Development Lifecycle Overview

Sure follows a modern Rails development lifecycle enhanced by containerization and automated GitHub Actions workflows. The project uses a Rails 8.1 stack with PostgreSQL and Redis [config/application.rb:12](). The development environment is managed primarily through `bin/` stubs and can be run via native Ruby environment, Dev Containers, or Docker.

### Workflow Diagram: Code to Deployment

Titled: Development and Deployment Pipeline
```mermaid
graph TB
    subgraph "Local_Development_Space"
        bin_setup["bin/setup"] --> bin_dev["bin/dev"]
        bin_rails_test["bin/rails test"]
    end
    
    subgraph "CI_CD_Pipeline_GitHub_Actions"
        ci_yml["ci.yml"] --> scan_ruby["scan_ruby (bin/brakeman)"]
        ci_yml --> scan_js["scan_js (bin/importmap audit)"]
        ci_yml --> test_unit["test_unit (bin/rails test)"]
        ci_yml --> test_system["test_system (bin/rails test:system)"]
        
        test_unit --> publish_yml["publish.yml"]
        publish_yml --> build_docker["build (Docker Buildx)"]
        build_docker --> merge_multiarch["merge (Multi-arch Manifest)"]
    end
    
    subgraph "Artifact_Registry"
        ghcr_io["ghcr.io"] -- "Multi-arch_Images" --> Docker_Compose["Docker_Compose"]
        ghcr_io -- "Helm_Charts" --> K8s_Deployment["Kubernetes/Helm"]
    end

    bin_rails_test -.-> ci_yml
    merge_multiarch --> ghcr_io
```

**Sources:** [.github/workflows/ci.yml:7-133](), [.github/workflows/publish.yml:12-169](), [README.md:80-84]()

---

## Local Development Environment

The core stack is defined for Rails 8.1, requiring PostgreSQL (>9.3) and Redis (>5.4) [README.md:75-78](). The application version is managed via a dedicated `.sure-version` file [config/initializers/version.rb:19-20]().

### Core Development Stack & Commands

| Tool / Command | Purpose | Implementation Reference |
|---------|---------|----------------|
| `bin/setup` | Initial setup | Prepares environment [README.md:83]() |
| `bin/dev` | Start dev server | Runs app via Foreman [README.md:84]() |
| `rake demo_data:default` | Seed test data | Populates realistic accounts [lib/tasks/demo_data.rake:25-38]() |
| `PostgreSQL` | Primary Database | Persistence layer [README.md:76]() |
| `Redis` | Background Jobs | Sidekiq storage [config/environments/production.rb:72-74]() |
| `Sidekiq` | Async Processing | Background worker adapter [config/environments/production.rb:113]() |

**Sources:** [README.md:73-90](), [config/application.rb:10-65](), [config/initializers/version.rb:1-25]()

---

## Testing Strategy

The application employs a multi-layered testing strategy including unit, integration, and system tests. The CI pipeline executes these in parallel using GitHub Actions services for PostgreSQL and Redis [.github/workflows/ci.yml:94-109]().

### Test Space Mapping

Titled: Testing Infrastructure and Entity Mapping
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        test_unit["bin/rails test"] --> unit_integration["Unit/Integration Tests"]
        test_system["bin/rails test:system"] --> chrome["System Tests (Chrome)"]
        fixtures["test/fixtures/*.yml"] --> models["ActiveRecord Models"]
    end

    subgraph "Quality_Tools"
        rubocop["bin/rubocop"] -- "Linting" --> code_style["Ruby Style Guide"]
        brakeman["bin/brakeman"] -- "Security" --> vuln_scan["Vulnerability Scan"]
        importmap_audit["bin/importmap audit"] -- "JS Security" --> js_scan["JS Vulnerabilities"]
    end
```

**Sources:** [.github/workflows/ci.yml:7-183](), [test/fixtures/transactions.yml:1-5](), [test/fixtures/valuations.yml:1-2]()

---

## CI/CD Pipeline

The Sure project uses GitHub Actions for a comprehensive CI/CD pipeline.

- **Docker Publishing**: Multi-arch images (amd64/arm64) are built using `docker/build-push-action` and pushed to `ghcr.io` [.github/workflows/publish.yml:54-62]().
- **Automated Versioning**: The application version is tracked in `.sure-version` [.sure-version:1]() and exposed via `Sure.version` [config/initializers/version.rb:3-5]().
- **Helm Releases**: Official charts are maintained for Kubernetes deployments, including optional subcharts for `cloudnative-pg` and `redis-operator` [charts/sure/Chart.yaml:25-34]().
- **Mobile Releases**: Workflows handle Flutter builds and uploads to Google Play and TestFlight [.github/workflows/mobile-release.yml:74-91]().

**Sources:** [.github/workflows/publish.yml:12-169](), [charts/sure/Chart.yaml:1-34](), [.github/workflows/mobile-release.yml:1-202]()

---

## Demo Data & Development Tools

The `Demo::Generator` class provides sophisticated tools for populating development environments with deterministic or random datasets [app/models/demo/generator.rb:3-29]().

- **Seeding**: Basic application data is loaded via `db/seeds.rb`.
- **Realistic Data**: The generator creates realistic categories, accounts, and transactions for a "Demo Family" [app/models/demo/generator.rb:102-105]().
- **Validation**: The `validate_demo_data` helper ensures the generated dataset meets specific criteria for transaction coverage and entry counts [lib/tasks/demo_data.rake:43-67]().

**Sources:** [app/models/demo/generator.rb:3-114](), [lib/tasks/demo_data.rake:1-74]()

---

## Monitoring & Observability

Sure integrates several services for production monitoring, primarily configured in the production environment [config/environments/production.rb:51-62]().

- **Logging**: **Logtail** is used for hosted log management, falling back to STDOUT in standard production environments [config/environments/production.rb:52-60]().
- **Performance**: **Skylight** provides instrumentation for request endpoints and background jobs [config/application.rb:44-49]().
- **Error Tracking**: Integration for Sentry is standard for Rails/Sidekiq apps.
- **Diagnostics**: The `config.x.debug_log` system manages sync diagnostics with a configurable retention period [config/application.rb:58-60]().

**Sources:** [config/environments/production.rb:51-70](), [config/application.rb:42-65](), [README.md:2-4]()

---


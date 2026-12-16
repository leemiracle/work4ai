<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · page 5 Development and Operations · fetched 2026-11-17 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/staging.yml](.github/workflows/staging.yml)
- [apps/api/README.md](apps/api/README.md)
- [apps/dashboard/README.md](apps/dashboard/README.md)
- [apps/website/README.md](apps/website/README.md)
- [docker-compose.test.yml](docker-compose.test.yml)
- [packages/db/drizzle.config.test.ts](packages/db/drizzle.config.test.ts)
- [packages/db/src/queries/invoice-recurring.ts](packages/db/src/queries/invoice-recurring.ts)
- [packages/db/src/test/invoice-recurring.test.ts](packages/db/src/test/invoice-recurring.test.ts)
- [packages/db/src/utils/invoice-recurring.ts](packages/db/src/utils/invoice-recurring.ts)
- [turbo.json](turbo.json)

</details>



This document covers the operational aspects of the Midday codebase, including monorepo build orchestration, deployment pipelines, environment configuration, monitoring, and testing strategies. It focuses on the tooling and processes that support development workflow and production operations.

For local development setup and running services, see [Development Setup](#1.3). For specific service configurations, see [Applications](#2).

## Monorepo Build Orchestration

Midday uses **TurboRepo** to orchestrate builds, tests, and development servers across the monorepo. The build system manages task dependencies, caching, and parallel execution.

### Task Pipeline

```mermaid
graph TB
    subgraph "TurboRepo Tasks"
        topo["topo<br/>Topological ordering"]
        lint["lint<br/>ESLint checks"]
        typecheck["typecheck<br/>TypeScript validation"]
        build["build<br/>Production builds"]
        test["test<br/>Test execution"]
        dev["dev<br/>Development servers"]
    end
    
    subgraph "Task Dependencies"
        topo_dep["^topo<br/>Wait for upstream"]
        build_dep["^build<br/>Wait for upstream"]
    end
    
    subgraph "Build Outputs"
        next_output[".next/**<br/>Next.js build"]
        dist_output["dist/**<br/>Package bundles"]
        lib_output["lib/**<br/>Compiled libraries"]
    end
    
    subgraph "Caching Strategy"
        cache_inputs["$TURBO_DEFAULT$<br/>.env files"]
        cache_outputs["Build artifacts<br/>Exclude .next/cache"]
    end
    
    topo --> topo_dep
    lint --> topo_dep
    build --> build_dep
    
    build --> next_output
    build --> dist_output
    build --> lib_output
    
    build -.uses.-> cache_inputs
    build -.produces.-> cache_outputs
    
    dev -.no cache.-> cache_inputs
    test -.no cache.-> cache_inputs
```

**Sources:** [turbo.json:1-86]()

### Build Configuration

The `build` task in [turbo.json:9-70]() defines the production build pipeline:

- **Inputs**: All default files (`$TURBO_DEFAULT$`) plus `.env` files [turbo.json:10]().
- **Dependency**: `^build` ensures upstream packages build first [turbo.json:11]().
- **Outputs**: 
  - `.next/**` (excluding `.next/cache/**`) for Next.js applications [turbo.json:13-14]().
  - `dist/**` for bundled packages [turbo.json:17]().
  - `lib/**` for compiled libraries [turbo.json:19]().
  - `.expo/**` for React Native builds [turbo.json:16]().

The `passThroughEnv` array [turbo.json:21-69]() explicitly lists environment variables that must be available during build time, including database credentials, monitoring tokens, and external service API keys.

## Environment Configuration

Environment variables are managed through multiple layers: build-time pass-through, runtime configuration, and encrypted secrets storage.

### Environment Variable Categories

| Category | Examples | Usage |
|----------|----------|-------|
| **Database** | `DATABASE_PRIMARY_URL`, `DATABASE_FRA_URL` | Runtime connection strings [apps/api/README.md:37-41]() |
| **Redis** | `REDIS_URL`, `REDIS_QUEUE_URL` | Caching and BullMQ queues [apps/api/README.md:10-16]() |
| **Authentication** | `SUPABASE_SECRET_KEY` | Auth client initialization [turbo.json:22]() |
| **Banking APIs** | `PLAID_CLIENT_ID`, `TELLER_CERTIFICATE` | Transaction sync [turbo.json:31-34]() |
| **Monitoring** | `SENTRY_AUTH_TOKEN`, `OPENPANEL_SECRET_KEY` | Error tracking and analytics [turbo.json:38, 60]() |

### Configuration Pattern

Midday uses a multi-region Redis strategy for the API. `REDIS_URL` points to Upstash for distributed caching (e.g., `apiKeyCache`, `teamPermissionsCache`), while `REDIS_QUEUE_URL` points to Railway internal Redis for BullMQ persistent connections [apps/api/README.md:18-21, 57-63]().

For details, see [Environment Configuration](#5.2).

**Sources:** [apps/api/README.md:1-65](), [turbo.json:21-69]()

## Deployment Architecture

Midday deploys across multiple infrastructure providers, managed by GitHub Actions.

### Deployment Workflow

```mermaid
graph TB
    subgraph "GitHub Actions"
        detect["detect-changes<br/>turbo build --affected --dry-run"]
        validate["validate<br/>lint, typecheck, test"]
        evals["eval-tool-selection<br/>AI regression tests"]
    end
    
    subgraph "Production Deployment"
        railway_api["Deploy API to Railway<br/>@railway/cli up --service api"]
        railway_dashboard["Deploy Dashboard to Railway"]
        e2e["E2E API tests<br/>Against production /health"]
    end
    
    detect --> validate
    validate --> evals
    evals --> railway_api
    railway_api --> e2e
    railway_api --> railway_dashboard
```

**Sources:** [.github/workflows/production.yml:23-193]()

### CI/CD and Environments

The system maintains separate workflows for `Production` (main branch) [.github/workflows/production.yml:1-11]() and `Staging` (other branches) [.github/workflows/staging.yml:1-13]().

- **Railway**: Hosts the API service, Dashboard, and Worker. Deployments are triggered via the Railway CLI using `railway.json` configurations.
- **Vercel**: Hosts the Marketing Website and Dashboard frontends.
- **Trigger.dev**: Manages background jobs.

The API utilizes multi-region replicas to maintain availability across geographic locations [apps/api/README.md:37-41]().

For details, see [CI/CD and Deployment](#5.1).

**Sources:** [.github/workflows/production.yml:1-193](), [.github/workflows/staging.yml:1-193](), [apps/api/README.md:1-65]()

## Monitoring and Observability

The platform integrates multiple monitoring tools to track errors, performance, and user behavior.

- **Sentry**: Integrated across runtimes via build-time tokens [turbo.json:60-64]().
- **OpenPanel**: Used for product analytics and user behavior tracking [turbo.json:38]().
- **Health Checks**: Production deployments include a step to wait for the API to be healthy via a `/health` endpoint before running E2E tests [.github/workflows/production.yml:171-182]().
- **Redis Caching**: The API uses a `replicationCache` with a 10-second TTL to track recent mutations for read-after-write consistency across regions [apps/api/README.md:63]().

For details, see [Monitoring and Error Tracking](#5.3).

**Sources:** [apps/api/README.md:55-65](), [turbo.json:38, 60-64](), [.github/workflows/production.yml:171-182]()

## Testing Strategy

Midday uses a distributed testing approach with the `test` task configured in TurboRepo.

### Test Configuration and Utilities

- **Turbo Task**: The `test` task is configured with `cache: false` and requires a `TEST_DATABASE_URL` [turbo.json:74-77]().
- **Database**: Tests run against a dedicated PostgreSQL instance (`midday_test`) using `pgvector/pgvector:pg16` [docker-compose.test.yml:2-9]().
- **Schema Setup**: Test schemas are pushed using `drizzle-kit` and a helper script `setup-test-db.sql` during CI [.github/workflows/production.yml:88-91]().

### Financial Logic Tests
The codebase includes extensive tests for financial logic, specifically for recurring invoice scheduling.

```mermaid
graph LR
    subgraph "Natural Language Space"
        weekly["Weekly Scheduling"]
        monthly["Monthly (Date) Scheduling"]
        leap["Leap Year Handling"]
        custom["Custom Interval Scheduling"]
    end
    
    subgraph "Code Entity Space"
        func1["calculateNextScheduledDate<br/>packages/db/src/utils/invoice-recurring.ts"]
        func2["calculateFirstScheduledDate<br/>packages/db/src/utils/invoice-recurring.ts"]
        test1["describe('weekly frequency')<br/>packages/db/src/test/invoice-recurring.test.ts"]
        test2["test('handles 29th in February')<br/>packages/db/src/test/invoice-recurring.test.ts"]
    end
    
    weekly --> test1
    monthly --> func1
    leap --> test2
    custom --> func1
```

**Sources:** [turbo.json:74-77](), [.github/workflows/production.yml:60-88](), [packages/db/src/test/invoice-recurring.test.ts:11-214](), [packages/db/src/utils/invoice-recurring.ts:114-224]()

For details, see [Testing Strategy](#5.4).

---


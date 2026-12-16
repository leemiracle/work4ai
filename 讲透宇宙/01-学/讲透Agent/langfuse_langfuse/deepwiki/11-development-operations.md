<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 11 Development & Operations · fetched 2026-11-13 -->

# Development & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_deploy_ecs_service.yml](.github/workflows/_deploy_ecs_service.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/licencecheck.yml](.github/workflows/licencecheck.yml)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [.github/workflows/promote-main-to-production.yml](.github/workflows/promote-main-to-production.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sdk-api-spec.yml](.github/workflows/sdk-api-spec.yml)
- [.github/workflows/snyk-web.yml](.github/workflows/snyk-web.yml)
- [.github/workflows/snyk-worker.yml](.github/workflows/snyk-worker.yml)

</details>



This page summarizes Langfuse’s development workflows, testing, deployment, and operations. It is a parent overview: each topic links to a child page for implementation details. The repository uses a `pnpm`/Turborepo monorepo with separate `web` and `worker` applications and shared packages [CONTRIBUTING.md:116-127]().

Sources: [CONTRIBUTING.md:116-127]()

---

## CI/CD Pipeline

GitHub Actions runs continuous integration across pull requests, merge groups, pushes to `main` and `v3`, and semantic version tags [.github/workflows/pipeline.yml:5-18](). The pipeline orchestrates checks with path-filtered jobs such as `llm-connections-filter` and `ai-gateway-filter` [.github/workflows/pipeline.yml:128-174](). Turborepo coordinates task dependencies and caching for build, lint, typecheck, and test tasks [`turbo.json:19-35`]().

Additional workflows handle SDK API specifications [.github/workflows/sdk-api-spec.yml:1-23](), Snyk container vulnerability scanning [.github/workflows/snyk-web.yml:1-8](), license compliance checks [.github/workflows/licencecheck.yml:1-16](), and CodeQL security analysis [.github/workflows/codeql.yml:1-22](). For detailed test matrices, container build jobs, and preview builds, see [CI/CD Pipeline](#11.1).

Sources: [.github/workflows/pipeline.yml:5-18](), [.github/workflows/pipeline.yml:128-174](), [`turbo.json:19-35`](), [.github/workflows/sdk-api-spec.yml:1-23](), [.github/workflows/snyk-web.yml:1-8](), [.github/workflows/licencecheck.yml:1-16](), [.github/workflows/codeql.yml:1-22]()

---

## Docker & Deployment

The deployment workflow (`deploy.yml`) selects target services and environments, orchestrating deployments through a reusable ECS deployment workflow (`_deploy_ecs_service.yml`) [.github/workflows/deploy.yml:7-29](), [.github/workflows/_deploy_ecs_service.yml:1-12](). Services include `web`, `web-ingestion`, `worker`, and `ai-gateway` [.github/workflows/deploy.yml:10-18](). 

Images are built using multi-stage Dockerfiles, leveraging Iron Bank UBI 9 base images [.github/workflows/_deploy_ecs_service.yml:33-36](), and pushed to Amazon ECR before updating ECS task definitions [.github/workflows/_deploy_ecs_service.yml:55-110](). Pushes to `main` target staging, while tagged releases validate against `main` prior to production promotion [.github/workflows/deploy.yml:77-99](), [.github/workflows/release.yml:21-38](). For Dockerfile variants, image optimization, and orchestration details, see [Docker & Deployment](#11.2).

Sources: [.github/workflows/deploy.yml:7-29](), [.github/workflows/_deploy_ecs_service.yml:1-36](), [.github/workflows/_deploy_ecs_service.yml:55-110](), [.github/workflows/deploy.yml:77-99](), [.github/workflows/release.yml:21-38]()

---

## Testing Strategy

The repository mandates running linting, type checking (`pnpm tc`), unused code verification (`knip`), and test suites prior to contribution [`CONTRIBUTING.md:34-49`](). Turborepo defines discrete test execution tasks for client components, Storybook, and backend workers [`turbo.json:113-154`]().

| Check or test task | Role in the workflow |
|---|---|
| `pnpm run lint` | Lint codebase before submitting changes [`CONTRIBUTING.md:40-47`]() |
| `pnpm tc` | Execute TypeScript type checking across workspace packages [`CONTRIBUTING.md:40-47`]() |
| `pnpm exec knip` | Scan for unused files, exports, and dependencies [`CONTRIBUTING.md:40-47`]() |
| `pnpm run test` | Execute unit and integration test suites [`CONTRIBUTING.md:40-47`]() |
| `test-client`, `test-storybook` | Turborepo tasks for React component and Storybook verification [`turbo.json:139-154`]() |

Seeding utilities assist in pre-filling local development data with deep links [agents/AGENTS.md:37-44](). For comprehensive details on unit tests, E2E suites, and evaluator runners, see [Testing Strategy](#11.3).

Sources: [`CONTRIBUTING.md:34-49`](), [`turbo.json:113-154`](), [agents/AGENTS.md:37-44]()

---

## Observability & Monitoring

Langfuse embeds operational monitoring directly into its deployment scripts, forwarding Sentry build configurations and PostHog analytics environment variables into container build steps [.github/workflows/_deploy_ecs_service.yml:88-102](). Runtime monitoring relies on OpenTelemetry instrumentation, Datadog APM, and dedicated health check endpoints. For full details on error tracking, metrics collection, and tracing configuration, see [Observability & Monitoring](#11.4).

Sources: [.github/workflows/_deploy_ecs_service.yml:88-102]()

---

## Database Migrations

Database schema lifecycles are managed through dedicated Turborepo tasks that handle Prisma migrations (`db:migrate`, `db:deploy`) and ClickHouse schema updates [`turbo.json:46-64`](). These workflows securely inject `DATABASE_URL` and `DIRECT_URL` during build and deployment phases [`turbo.json:46-64`](). For deeper information on migration scripts, background synchronization tasks, and seeding utilities, see [Database Migrations](#11.5).

Sources: [`turbo.json:46-64`]()

---

## Development and Operations: Code Entities

The development workflow connects repository checks to the deployed services via GitHub Actions configuration files.

### Diagram 1: Workflow names and deployment entities
```mermaid
flowchart LR
    subgraph "CI_Space"
        pipeline["pipeline.yml"]
        deploy["deploy.yml"]
        ecs_workflow["_deploy_ecs_service.yml"]
    end
    subgraph "Code_Entity_Space"
        turbo["turbo.json"]
        ecr["AWS ECR"]
        ecs["ECS Task Definition"]
    end
    pipeline -->|"executes tasks"| turbo
    deploy -->|"invokes"| ecs_workflow
    ecs_workflow -->|"pushes image"| ecr
    ecr -->|"deploys to"| ecs
```
Sources: [.github/workflows/pipeline.yml:5-18](), [.github/workflows/deploy.yml:7-29](), [.github/workflows/_deploy_ecs_service.yml:1-36](), [`turbo.json:19-35`]()

### Diagram 2: Test tasks and supporting files
```mermaid
flowchart LR
    subgraph "Execution_Commands"
        pnpmTest["pnpm run test"]
        seedCmd["pnpm run seed"]
    end
    subgraph "Code_Entities"
        turboJson["turbo.json"]
        nativeBuild["packages/native#build"]
        seeder["Seeder Utilities"]
    end
    pnpmTest -->|"triggers"| turboJson
    turboJson -->|"builds dependency"| nativeBuild
    seedCmd -->|"invokes"| seeder
```
Sources: [`CONTRIBUTING.md:40-47`](), [`turbo.json:117-154`](), [agents/AGENTS.md:37-44]()

---

## Summary

Langfuse’s operations workflow spans local checks, CI tasks, container builds, ECS deployment, and database task orchestration. For details, continue to [CI/CD Pipeline](#11.1), [Docker & Deployment](#11.2), [Testing Strategy](#11.3), [Observability & Monitoring](#11.4), and [Database Migrations](#11.5).

Sources: [`CONTRIBUTING.md:34-49`](), [`turbo.json:46-64`](), [.github/workflows/deploy.yml:109-128](), [.github/workflows/_deploy_ecs_service.yml:65-80]()

---


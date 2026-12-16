<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 13 Development and Operations · fetched 2026-11-13 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/audit-ci.jsonc](apps/api/audit-ci.jsonc)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/api/pnpm-workspace.yaml](apps/api/pnpm-workspace.yaml)
- [apps/js-sdk/firecrawl/audit-ci.jsonc](apps/js-sdk/firecrawl/audit-ci.jsonc)
- [apps/js-sdk/firecrawl/pnpm-lock.yaml](apps/js-sdk/firecrawl/pnpm-lock.yaml)
- [apps/js-sdk/firecrawl/pnpm-workspace.yaml](apps/js-sdk/firecrawl/pnpm-workspace.yaml)
- [apps/test-site/audit-ci.jsonc](apps/test-site/audit-ci.jsonc)
- [apps/test-site/package.json](apps/test-site/package.json)
- [apps/test-site/pnpm-lock.yaml](apps/test-site/pnpm-lock.yaml)
- [apps/test-site/pnpm-workspace.yaml](apps/test-site/pnpm-workspace.yaml)

</details>



This page provides a high-level guide for developers contributing to the Firecrawl codebase and operators managing self-hosted deployments. It covers the core development workflow, technology stack, testing infrastructure, CI/CD pipelines, observability systems, and integration options.

For step-by-step configuration and detailed subsystem guides, refer to the child pages:
- [Local Development Setup](#13.1)
- [Technology Stack](#13.2)
- [Testing](#13.3)
- [CI/CD Pipelines](#13.4)
- [Monitoring and Observability](#13.5)
- [Webhooks, Notifications, and Integrations](#13.6)
- [Examples, Skills, and CLI](#13.7)

---

## Local Development Setup

Local development revolves around Node.js [apps/api/package.json:7-11]() and `harness.ts` [apps/api/package.json:8](), which orchestrates the Express API server and background services alongside Docker Compose dependencies (Redis, PostgreSQL, Playwright microservice).

For a complete walkthrough of environment variables, database connections, and the harness runner, see [Local Development Setup](#13.1).

```mermaid
graph TB
    subgraph "Local Development Space"
        Harness["apps/api/src/harness.ts"]
        ApiServer["apps/api/src/index.ts"]
        Workers["Queue & Extraction Workers"]
    end

    subgraph "External Dependencies"
        Redis["Redis (Queue/Cache)"]
        Postgres["PostgreSQL / NuQ"]
        Playwright["Playwright Service"]
    end

    Harness -->|"Spawns"| ApiServer
    Harness -->|"Spawns"| Workers
    ApiServer -->|"REDIS_URL"| Redis
    ApiServer -->|"NUQ_DATABASE_URL"| Postgres
    ApiServer -->|"PLAYWRIGHT_MICROSERVICE_URL"| Playwright
```

Sources: [apps/api/package.json:7-11](), [apps/api/package.json:23-38]()

---

## Technology Stack

Firecrawl is built with a high-throughput TypeScript backend powered by Express 5.2.1 [apps/api/package.json:116](), BullMQ for distributed queueing [apps/api/package.json:106](), and native Rust bindings (`@mendable/firecrawl-rs`) for performance-critical text and rendering pipelines [apps/api/package.json:89]().

For a full breakdown of runtime versions, frameworks, and native dependencies, see [Technology Stack](#13.2).

```mermaid
graph LR
    subgraph "Natural Language Space"
        CoreRuntime["Core Runtime"]
        TaskQueue["Task Queue"]
        NativeEngine["Native Bindings"]
    end

    subgraph "Code Entity Space"
        Node["Node.js 22"]
        BullMQ["bullmq 5.56.7"]
        RustPkg["@mendable/firecrawl-rs"]
    end

    CoreRuntime --- Node
    TaskQueue --- BullMQ
    NativeEngine --- RustPkg
```

Sources: [apps/api/package.json:89,106](), [apps/api/Dockerfile:2]()

---

## Testing

Testing is organized into unit, integration, and end-to-end suites using **Vitest** [apps/api/package.json:71](). Specialized npm scripts handle isolated testing scopes such as local unauthenticated routes and versioned snippet testing (`test:snips`) [apps/api/package.json:17-21]().

For detailed test runner commands, helper utilities, and load testing instructions, see [Testing](#13.3).

Sources: [apps/api/package.json:17-21]()

---

## CI/CD Pipelines

Automated GitHub Actions workflows oversee dependency auditing [apps/api/audit-ci.jsonc:1-5](), test execution across various database and browser engines, container image publishing, and official SDK releases.

For comprehensive documentation on build pipelines and deployment workflows, see [CI/CD Pipelines](#13.4).

Sources: [apps/api/audit-ci.jsonc:1-5]()

---

## Monitoring and Observability

The platform incorporates error reporting, telemetry, and metrics export to maintain system health under high loads. Sentry handles error tracking, `prom-client` exports Prometheus metrics, and structured logs are managed via Winston [apps/api/package.json:137,152]().

For information on spans, custom metrics, and Zero-Downtime-Reindexing (ZDR) filtering, see [Monitoring and Observability](#13.5).

```mermaid
graph TD
    subgraph "Observability Subsystem"
        Sentry["Sentry Error Tracking"]
        Prometheus["prom-client Metrics"]
        Winston["winston Logging"]
    end

    subgraph "Code Entity Space"
        SentryNode["@sentry/node"]
        PromClient["prom-client"]
        WinstonLogger["winston"]
    end

    Sentry --> SentryNode
    Prometheus --> PromClient
    Winston --> WinstonLogger
```

Sources: [apps/api/package.json:137,152]()

---

## Webhooks, Notifications, and Integrations

Event-driven notifications support HMAC-authenticated webhooks, real-time WebSocket updates via `express-ws` [apps/api/package.json:117](), email delivery through Resend [apps/api/package.json:140](), and billing lifecycle updates via Autumn [apps/api/package.json:103]().

For webhook configuration specifics and SIEM logging integrations, see [Webhooks, Notifications, and Integrations](#13.6).

Sources: [apps/api/package.json:103,117,140]()

---

## Examples, Skills, and CLI

The repository includes a suite of usage examples, Kubernetes/Helm deployment templates, agent skill packs (`skills/`), and the `firecrawl-cli` tool.

For a comprehensive index of reference templates and workflow examples, see [Examples, Skills, and CLI](#13.7).

---


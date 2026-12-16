<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 13 Development and Operations · fetched 2026-11-17 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-api-core.yml](.github/workflows/test-api-core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/src/lib/crawl-redis.test.ts](apps/api/src/lib/crawl-redis.test.ts)
- [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts](apps/api/src/scraper/WebScraper/__tests__/utils.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts)
- [apps/api/vitest.core.config.ts](apps/api/vitest.core.config.ts)
- [apps/api/vitest.core.setup.ts](apps/api/vitest.core.setup.ts)

</details>



This page provides a high-level guide for developers contributing to the Firecrawl codebase and operators managing self-hosted deployments. It covers the core development workflow, technology stack, testing infrastructure, CI/CD pipelines, observability systems, and integration options.

For step-by-step configuration and detailed subsystem guides, refer to the child pages:
- [Local Development Setup](#13.1) — Step-by-step guide for setting up local development with Docker Compose, the harness runner, test-site, and contributing guidelines
- [Technology Stack](#13.2) — Document core dependencies, frameworks, Rust native bindings, the apps/local Rust CLI, Go services, and version requirements
- [Testing](#13.3) — Explain test suites (Vitest/Jest, snips e2e, unit tests, route tests, load testing) and test infrastructure helpers
- [CI/CD Pipelines](#13.4) — Document GitHub Actions workflows for building images, deploying services, publishing SDKs, dependency auditing, and version checks
- [Monitoring and Observability](#13.5) — Document Sentry, OpenTelemetry spans, Prometheus/admin metrics, AI usage telemetry, PostHog analytics, and ZDR filtering
- [Webhooks, Notifications, and Integrations](#13.6) — Explain webhook configuration, HMAC auth, email notifications, Slack integration, World ID, and SIEM logging to Azure Sentinel
- [Examples, Skills, and CLI](#13.7) — Overview of the examples/ directory, Kubernetes/Helm examples, firecrawl-cli, skills/ agent skill packs, and workflow references

---

## Local Development Setup

Local development relies on Node.js and the test harness runner to orchestrate the Express API server, background services, and local dependencies like Redis, PostgreSQL, and RabbitMQ [CONTRIBUTING.md:16-28](). Developers can use `pnpm start` within `apps/api` or leverage the harness for test suites [CONTRIBUTING.md:20-28,39-54]().

For a complete walkthrough of environment variables, database connections, and contributing workflows, see [Local Development Setup](#13.1).

Diagram: Local Development Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        Harness["API Harness Runner"]
        ApiServer["API Server"]
        Workers["Background Workers"]
    end

    subgraph "Code Entity Space"
        HarnessScript["apps/api/src/harness.ts"]
        IndexServer["apps/api/src/index.ts"]
        DockerCompose["Docker Compose Dependencies"]
    end

    Harness -->|"Spawns"| HarnessScript
    HarnessScript -->|"Manages"| IndexServer
    HarnessScript -->|"Starts"| DockerCompose
```

Sources: [CONTRIBUTING.md:16-54]()

---

## Technology Stack

Firecrawl is built with a high-throughput TypeScript backend powered by Express, BullMQ for distributed queueing, and native Rust bindings (`@mendable/firecrawl-rs` and native napi modules) for performance-critical text rendering and parsing pipelines [apps/api/native/src/html.rs:54-66]() [.github/workflows/test-api-core.yml:46-60]().

For a full breakdown of runtime versions, frameworks, and native dependencies, see [Technology Stack](#13.2).

Diagram: Technology Stack Integration
```mermaid
graph LR
    subgraph "Natural Language Space"
        CoreRuntime["Core Runtime"]
        TaskQueue["Task Queue"]
        NativeEngine["Native Rust Bindings"]
    end

    subgraph "Code Entity Space"
        Node["Node.js 22"]
        BullMQ["BullMQ Queue"]
        RustPkg["apps/api/native/src/html.rs"]
    end

    CoreRuntime --- Node
    TaskQueue --- BullMQ
    NativeEngine --- RustPkg
```

Sources: [apps/api/native/src/html.rs:54-66](), [.github/workflows/test-api-core.yml:33-60]()

---

## Testing

Testing is organized into core unit tests, integration suites, and end-to-end snippets using **Vitest** configuration files like `vitest.core.config.ts` [apps/api/vitest.core.config.ts:1-156](). Specialized npm scripts handle isolated test suites and harness-managed integration runs [CONTRIBUTING.md:39-64]().

For detailed test runner commands, helper utilities, and load testing instructions, see [Testing](#13.3).

Diagram: Testing Infrastructure
```mermaid
graph TD
    subgraph "Natural Language Space"
        CoreSuite["Core Unit Tests"]
        VitestConfig["Vitest Configuration"]
    end

    subgraph "Code Entity Space"
        TestCore["apps/api/vitest.core.config.ts"]
        TestSetup["apps/api/vitest.core.setup.ts"]
        Workflow[".github/workflows/test-api-core.yml"]
    end

    CoreSuite --> TestCore
    VitestConfig --> TestSetup
    CoreSuite --> Workflow
```

Sources: [apps/api/vitest.core.config.ts:1-156](), [apps/api/vitest.core.setup.ts:1-15](), [.github/workflows/test-api-core.yml:1-99]()

---

## CI/CD Pipelines

Automated GitHub Actions workflows oversee continuous integration, such as running core unit tests [.github/workflows/test-api-core.yml:1-99](), dependency auditing, container image publishing, and SDK releases.

For comprehensive documentation on build pipelines and deployment workflows, see [CI/CD Pipelines](#13.4).

Sources: [.github/workflows/test-api-core.yml:1-99]()

---

## Monitoring and Observability

The platform incorporates error reporting, telemetry, and metrics export to maintain system health under high loads. Sentry handles error tracking, Prometheus exports operational metrics, and Winston manages structured logging.

For information on spans, custom metrics, and Zero-Downtime-Reindexing (ZDR) filtering, see [Monitoring and Observability](#13.5).

Sources: [CONTRIBUTING.md:67-78]()

---

## Webhooks, Notifications, and Integrations

Event-driven notifications support HMAC-authenticated webhooks, real-time WebSocket updates, email delivery, and billing lifecycle integrations.

For webhook configuration specifics and SIEM logging integrations, see [Webhooks, Notifications, and Integrations](#13.6).

Sources: [CONTRIBUTING.md:70-78]()

---

## Examples, Skills, and CLI

The repository includes a suite of usage examples, Kubernetes/Helm deployment templates, agent skill packs (`skills/`), and CLI utilities to assist operators and developers.

For a comprehensive index of reference templates and workflow examples, see [Examples, Skills, and CLI](#13.7).

Sources: [CONTRIBUTING.md:1-12]()

---


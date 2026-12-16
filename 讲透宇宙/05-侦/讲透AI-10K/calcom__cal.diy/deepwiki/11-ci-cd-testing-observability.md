<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 11 CI/CD, Testing & Observability · fetched 2026-11-19 -->

# CI/CD, Testing & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/cache-db-key/action.yml](.github/actions/cache-db-key/action.yml)
- [.github/actions/cache-db/action.yml](.github/actions/cache-db/action.yml)
- [.github/workflows/all-checks.yml](.github/workflows/all-checks.yml)
- [.github/workflows/api-v2-production-build.yml](.github/workflows/api-v2-production-build.yml)
- [.github/workflows/api-v2-unit-tests.yml](.github/workflows/api-v2-unit-tests.yml)
- [.github/workflows/cache-clean.yml](.github/workflows/cache-clean.yml)
- [.github/workflows/check-prisma-migrations.yml](.github/workflows/check-prisma-migrations.yml)
- [.github/workflows/check-types.yml](.github/workflows/check-types.yml)
- [.github/workflows/e2e-api-v2.yml](.github/workflows/e2e-api-v2.yml)
- [.github/workflows/e2e-app-store.yml](.github/workflows/e2e-app-store.yml)
- [.github/workflows/e2e-atoms.yml](.github/workflows/e2e-atoms.yml)
- [.github/workflows/e2e-embed-react.yml](.github/workflows/e2e-embed-react.yml)
- [.github/workflows/e2e-embed.yml](.github/workflows/e2e-embed.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/nextjs-bundle-analysis-annotation.yml](.github/workflows/nextjs-bundle-analysis-annotation.yml)
- [.github/workflows/nextjs-bundle-analysis.yml](.github/workflows/nextjs-bundle-analysis.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/production-build-without-database.yml](.github/workflows/production-build-without-database.yml)
- [.github/workflows/setup-db.yml](.github/workflows/setup-db.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [apps/api/v2/jest-e2e.ts](apps/api/v2/jest-e2e.ts)
- [apps/api/v2/jest.config.ts](apps/api/v2/jest.config.ts)
- [apps/web/playwright/apps/analytics/analyticsApps.e2e.ts](apps/web/playwright/apps/analytics/analyticsApps.e2e.ts)
- [apps/web/playwright/booking-duplicate-api-calls.e2e.ts](apps/web/playwright/booking-duplicate-api-calls.e2e.ts)
- [apps/web/playwright/booking-pages.e2e.ts](apps/web/playwright/booking-pages.e2e.ts)
- [apps/web/playwright/booking-phone-autofill.e2e.ts](apps/web/playwright/booking-phone-autofill.e2e.ts)
- [apps/web/playwright/booking-seats.e2e.ts](apps/web/playwright/booking-seats.e2e.ts)
- [apps/web/playwright/dynamic-booking-pages.e2e.ts](apps/web/playwright/dynamic-booking-pages.e2e.ts)
- [apps/web/playwright/event-types.e2e.ts](apps/web/playwright/event-types.e2e.ts)
- [apps/web/playwright/eventType/limit-tab.e2e.ts](apps/web/playwright/eventType/limit-tab.e2e.ts)
- [apps/web/playwright/fixtures/apps.ts](apps/web/playwright/fixtures/apps.ts)
- [apps/web/playwright/fixtures/regularBookings.ts](apps/web/playwright/fixtures/regularBookings.ts)
- [apps/web/playwright/fixtures/users.ts](apps/web/playwright/fixtures/users.ts)
- [apps/web/playwright/lib/fixtures.ts](apps/web/playwright/lib/fixtures.ts)
- [apps/web/playwright/lib/testUtils.ts](apps/web/playwright/lib/testUtils.ts)
- [apps/web/playwright/login.api.e2e.ts](apps/web/playwright/login.api.e2e.ts)
- [apps/web/playwright/manage-booking-questions.e2e.ts](apps/web/playwright/manage-booking-questions.e2e.ts)
- [apps/web/playwright/out-of-office.e2e.ts](apps/web/playwright/out-of-office.e2e.ts)
- [apps/web/playwright/reschedule.e2e.ts](apps/web/playwright/reschedule.e2e.ts)
- [apps/web/playwright/webhook.e2e.ts](apps/web/playwright/webhook.e2e.ts)
- [packages/platform/atoms/event-types/hooks/useTabsNavigations.tsx](packages/platform/atoms/event-types/hooks/useTabsNavigations.tsx)

</details>



This section provides an overview of the infrastructure ensuring code quality, reliability, and operational visibility for the Cal.com platform. The codebase employs a rigorous CI/CD pipeline, a multi-tiered testing strategy (Unit, Integration, and E2E), and production monitoring via Sentry and feature flags.

## CI/CD Pipeline & GitHub Actions

The CI/CD pipeline is orchestrated primarily through GitHub Actions. It utilizes a security-first "Trust Check" gate for pull requests to prevent unauthorized execution of code with access to repository secrets.

*   **Orchestration**: The `pr.yml` workflow acts as the primary entry point, filtering changes and dispatching specialized sub-workflows based on modified files (e.g., API v2, Prisma schema, or web app) [.github/workflows/pr.yml:22-32]().
*   **Efficiency**: The pipeline heavily utilizes custom actions for caching, including `cache-db` to persist database states and `cache-build` to speed up Turborepo execution [.github/workflows/e2e.yml:91-92]().
*   **Bundle Analysis**: Automated analysis of Next.js bundles ensures that pull requests do not introduce significant performance regressions or bloat [.github/workflows/nextjs-bundle-analysis.yml:1-9]().
*   **Release Management**: Changesets are used to manage versioning and automated releases across the monorepo packages.

For details, see [GitHub Actions CI/CD Workflows](#11.1).

### Workflow Orchestration Logic
Title: CI/CD Workflow Dispatch Logic
```mermaid
graph TD
    Trigger["PR Opened/Sync"] --> TrustCheck["trust-check Job"]
    TrustCheck -- "is-trusted == 'true'" --> Yes["Prepare Job"]
    TrustCheck -- "External?" --> RunCILabel["Wait for 'run-ci' label"]
    
    Yes --> Filter["filter-inclusions"]
    Filter -- "has-api-v2-changes" --> API_V2["e2e-api-v2.yml"]
    Filter -- "has-files-requiring-all-checks" --> E2E_Web["e2e.yml"]
    Filter -- "Prisma changes" --> Migrations["check-prisma-migrations.yml"]
    
    E2E_Web --> Shards["Matrix Sharding (1-8)"]
    Shards --> Playwright["yarn e2e"]
```
Sources: [.github/workflows/pr.yml:22-175](), [.github/workflows/e2e.yml:75-78]()

## End-to-End Testing (Playwright)

End-to-End (E2E) testing is the primary defense against regressions in the user-facing booking flows. Tests are written using Playwright and run against a live environment with a real PostgreSQL database.

*   **Fixtures**: The system uses custom fixtures like `users` to programmatically seed test data directly into the database via `prisma`, bypassing the UI for setup [apps/web/playwright/fixtures/users.ts:78-136]().
*   **Test Utilities**: Helpers like `selectFirstAvailableTimeSlotNextMonth` standardize interactions with the Booker UI, mitigating common race conditions [apps/web/playwright/lib/testUtils.ts:116-145]().
*   **Coverage**: Tests cover critical paths including seated bookings [apps/web/playwright/booking-seats.e2e.ts:18-28](), out-of-office logic [apps/web/playwright/out-of-office.e2e.ts:18-37](), and complex form questions [apps/web/playwright/manage-booking-questions.e2e.ts:36-55]().

For details, see [End-to-End Testing with Playwright](#11.2).

## Unit & Integration Testing

The codebase utilizes Vitest for fast, isolated testing of business logic and integration tests that verify interactions between services and the database.

*   **Unit Tests**: Focus on pure functions and isolated services, such as slot calculation logic and notification parsing.
*   **Integration Tests**: Use specialized workflows to run tests for the NestJS-based API v2 and the core `@calcom/lib` packages [.github/workflows/api-v2-unit-tests.yml:1-10](), [.github/workflows/unit-tests.yml:1-10]().
*   **Database Migrations**: Automated checks ensure that Prisma migrations are valid and do not break the schema [.github/workflows/check-prisma-migrations.yml:1-5]().

For details, see [Unit & Integration Testing](#11.3).

## Observability & Production Safety

Cal.com maintains visibility into production health through integrated error tracking, performance monitoring, and runtime configuration.

*   **Error Tracking**: Sentry is integrated across the stack (Server, Client, and Edge) to capture exceptions and performance bottlenecks.
*   **Feature Flags**: A robust flag system (`AppFlags`) allows for gradual feature rollouts. Flags can be applied globally, per-team, or per-user [apps/web/playwright/fixtures/users.ts:31-37]().
*   **Rate Limiting**: Protection mechanisms ensure the scheduling engine is protected from abuse, with tests verifying API login limits and bot detection [apps/web/playwright/login.api.e2e.ts:1-10]().

For details, see [Observability: Sentry, Feature Flags & Rate Limiting](#11.4).

### Observability and Data Flow
Title: Production Observability Stack
```mermaid
graph LR
    subgraph "Application Runtime"
        Web["apps/web"]
        API["apps/api/v2"]
    end

    subgraph "Observability & Control"
        Sentry["Sentry SDK"]
        Flags["FeaturesRepository"]
        Prisma["prisma (PostgreSQL)"]
    end

    Web -->|"captureException"| Sentry
    Web -->|"FeaturesRepository.getFlags"| Flags
    Flags -->|"query"| Prisma
    API -->|"Rate Limiting Guard"| Prisma
```
Sources: [apps/web/playwright/fixtures/users.ts:2-7](), [apps/web/playwright/fixtures/users.ts:31-37]()

## Summary of Testing Infrastructure

| Test Type | Tool | Scope | Execution Trigger |
| :--- | :--- | :--- | :--- |
| **E2E** | Playwright | Full User Flows (Web/Embed) | PR Update (Trusted) |
| **App Store E2E** | Playwright | Integration Plugins | `e2e-app-store.yml` |
| **Integration** | Vitest | Service + Database Logic | `integration-tests.yml` |
| **Unit** | Vitest | Pure Functions / Logic | `unit-tests.yml` |
| **Type Check** | TypeScript | Static Analysis | `check-types.yml` |
| **Bundle Analysis** | nextjs-bundle-analysis | Frontend Performance | `nextjs-bundle-analysis.yml` |

Sources: [.github/workflows/e2e.yml:1-10](), [.github/workflows/unit-tests.yml:1-10](), [.github/workflows/check-types.yml:1-10](), [.github/workflows/nextjs-bundle-analysis.yml:1-9](), [.github/workflows/e2e-app-store.yml:1-5]()

---


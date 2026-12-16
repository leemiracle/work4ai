<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 12 Testing & Demos · fetched 2026-11-16 -->

# Testing & Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [demo/sdk/github/github.json](demo/sdk/github/github.json)
- [demo/sdk/github/jest.config.ts](demo/sdk/github/jest.config.ts)
- [demo/sdk/github/models.ts](demo/sdk/github/models.ts)
- [demo/sdk/github/package.json](demo/sdk/github/package.json)
- [demo/sdk/github/services.ts](demo/sdk/github/services.ts)
- [demo/sdk/gmail/get-tokens.ts](demo/sdk/gmail/get-tokens.ts)
- [demo/sdk/gmail/jest.config.ts](demo/sdk/gmail/jest.config.ts)
- [demo/sdk/gmail/models.ts](demo/sdk/gmail/models.ts)
- [demo/sdk/gmail/package.json](demo/sdk/gmail/package.json)
- [demo/sdk/gmail/start-watch.ts](demo/sdk/gmail/start-watch.ts)
- [demo/sdk/gmail/tests/WEBHOOK_TESTING.md](demo/sdk/gmail/tests/WEBHOOK_TESTING.md)
- [demo/sdk/gmail/tests/webhook-server.ts](demo/sdk/gmail/tests/webhook-server.ts)
- [demo/sdk/gmail/tests/webhooks.test.ts](demo/sdk/gmail/tests/webhooks.test.ts)
- [demo/sdk/gmail/trigger-events.ts](demo/sdk/gmail/trigger-events.ts)
- [demo/sdk/linear/jest.config.ts](demo/sdk/linear/jest.config.ts)
- [demo/sdk/linear/models.ts](demo/sdk/linear/models.ts)
- [demo/sdk/linear/package.json](demo/sdk/linear/package.json)
- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/docs.json](docs/docs.json)
- [docs/plugins/workable/api.mdx](docs/plugins/workable/api.mdx)
- [docs/plugins/workable/database.mdx](docs/plugins/workable/database.mdx)
- [docs/plugins/workable/overview.mdx](docs/plugins/workable/overview.mdx)
- [packages/corsair/core.ts](packages/corsair/core.ts)
- [packages/corsair/core/client/index.ts](packages/corsair/core/client/index.ts)
- [packages/corsair/core/constants.ts](packages/corsair/core/constants.ts)
- [packages/corsair/core/endpoints/bind.ts](packages/corsair/core/endpoints/bind.ts)
- [packages/corsair/core/index.ts](packages/corsair/core/index.ts)
- [packages/corsair/core/permissions/index.ts](packages/corsair/core/permissions/index.ts)
- [packages/corsair/core/plugins/index.ts](packages/corsair/core/plugins/index.ts)
- [packages/corsair/core/webhooks/bind.ts](packages/corsair/core/webhooks/bind.ts)
- [packages/corsair/core/webhooks/index.ts](packages/corsair/core/webhooks/index.ts)
- [packages/corsair/index.ts](packages/corsair/index.ts)
- [packages/corsair/jest-yaml-transform.cjs](packages/corsair/jest-yaml-transform.cjs)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

Corsair maintains a comprehensive testing strategy and a suite of demo applications to ensure end-to-end reliability across its core library, 400+ plugins, MCP integrations, and framework adapters. This parent page provides a high-level overview of the testing infrastructure and validation harnesses. 

For detailed implementation patterns and step-by-step guides, see the child pages:
- [Plugin & Core Test Patterns](#12.1)
- [Demo Apps & Webhook Harnesses](#12.2)

---

## Testing Strategy & Core Suites

The testing infrastructure relies on **Jest** configured for TypeScript and ESM environments [packages/corsair/jest.config.cjs:1-52](), alongside custom transformers like `jest-yaml-transform.cjs` to ingest test specifications [packages/corsair/jest-yaml-transform.cjs:1-8](). Test suites span unit checks for encryption and permission evaluation in `packages/corsair/tests`, database initialization routines via `setupCorsair()` [packages/corsair/setup/index.ts:142-147](), and plugin-specific integration tests.

**Testing Infrastructure & Core Validation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TestRunner["Test Runner & Suite"]
        DbSetup["Database Initialization"]
    end
    subgraph "Code Entity Space"
        Jest["jest.config.cjs"]
        Setup["setupCorsair()"]
        Kysely["createCorsairDatabase()"]
        TestsDir["packages/corsair/tests"]
    end
    TestRunner --> Jest
    Jest --> TestsDir
    DbSetup --> Setup
    Setup --> Kysely
```
Sources: [packages/corsair/jest.config.cjs:1-10](), [packages/corsair/setup/index.ts:142-147]()

For comprehensive details on per-plugin test suites, type-checking scripts, and core test suites, see [Plugin & Core Test Patterns](#12.1).

---

## Demo Apps & Webhook Harnesses

The repository includes various applications under the `demo/` directory—such as `testing`, `minimal`, `mcp`, `mastra`, `langchain`, and provider-specific SDK suites (`demo/sdk/*`) [demo/testing/src/server/corsair.ts:26-67](). These applications validate real-world scenarios, local webhook ingestion via `processWebhook()` [packages/corsair/webhooks/index.ts:176-180](), and authentication token exchange flows.

**Demo Apps & Webhook Processing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        WebhookServer["Local Webhook Server"]
        DemoIntegration["Demo Application"]
    end
    subgraph "Code Entity Space"
        ProcessWebhook["processWebhook()"]
        CreateCorsair["createCorsair()"]
        DemoServer["demo/testing/src/server/corsair.ts"]
    end
    WebhookServer --> ProcessWebhook
    ProcessWebhook --> CreateCorsair
    DemoIntegration --> DemoServer
    DemoServer --> CreateCorsair
```
Sources: [packages/corsair/webhooks/index.ts:176-180](), [packages/corsair/core/index.ts:71-74](), [demo/testing/src/server/corsair.ts:26-67]()

For detailed documentation on running local webhook servers, test token scripts, and harness route handlers, see [Demo Apps & Webhook Harnesses](#12.2).

---

## Child Pages

- [Plugin & Core Test Patterns](#12.1) — Per-plugin endpoints/schema/client/live.api tests, test-fixtures, jest.config.cjs + jest-yaml-transform, typecheck-test-files.ts, and packages/corsair/tests suites (hub, tunnel, management, permissions).
- [Demo Apps & Webhook Harnesses](#12.2) — demo/ apps (testing, minimal, mcp, mastra, langchain, sdk/* per-provider suites and unified-sdk): local webhook servers, token scripts, hub test scripts and route handlers.

Sources: [packages/corsair/jest.config.cjs:1-52](), [packages/corsair/webhooks/index.ts:176-180]()

---


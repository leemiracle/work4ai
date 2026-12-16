<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 9 Plugin Catalog · fetched 2026-11-16 -->

# Plugin Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/docs.json](docs/docs.json)
- [docs/plugins/render/api.mdx](docs/plugins/render/api.mdx)
- [docs/plugins/render/database.mdx](docs/plugins/render/database.mdx)
- [docs/plugins/render/overview.mdx](docs/plugins/render/overview.mdx)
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
- [packages/render/README.md](packages/render/README.md)
- [packages/render/client.ts](packages/render/client.ts)
- [packages/render/endpoints.test.ts](packages/render/endpoints.test.ts)
- [packages/render/endpoints/build-sources.ts](packages/render/endpoints/build-sources.ts)
- [packages/render/endpoints/environments.ts](packages/render/endpoints/environments.ts)
- [packages/render/endpoints/index.ts](packages/render/endpoints/index.ts)
- [packages/render/endpoints/metrics.ts](packages/render/endpoints/metrics.ts)
- [packages/render/endpoints/observability.ts](packages/render/endpoints/observability.ts)
- [packages/render/endpoints/path.ts](packages/render/endpoints/path.ts)
- [packages/render/endpoints/platform.ts](packages/render/endpoints/platform.ts)
- [packages/render/endpoints/remaining-resources.ts](packages/render/endpoints/remaining-resources.ts)
- [packages/render/endpoints/resources.ts](packages/render/endpoints/resources.ts)
- [packages/render/endpoints/services.ts](packages/render/endpoints/services.ts)
- [packages/render/endpoints/types.ts](packages/render/endpoints/types.ts)
- [packages/render/environments.test.ts](packages/render/environments.test.ts)
- [packages/render/error-handlers.ts](packages/render/error-handlers.ts)
- [packages/render/index.ts](packages/render/index.ts)
- [packages/render/jest.config.cjs](packages/render/jest.config.cjs)
- [packages/render/live.api.test.ts](packages/render/live.api.test.ts)
- [packages/render/package.json](packages/render/package.json)
- [packages/render/plugin-docs.yaml](packages/render/plugin-docs.yaml)
- [packages/render/plugin.test.ts](packages/render/plugin.test.ts)
- [packages/render/routes.test.ts](packages/render/routes.test.ts)
- [packages/render/save.test.ts](packages/render/save.test.ts)
- [packages/render/schema.test.ts](packages/render/schema.test.ts)
- [packages/render/schema/database.ts](packages/render/schema/database.ts)
- [packages/render/wire.test.ts](packages/render/wire.test.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Corsair provides a catalog of over 400 built-in plugin packages [packages/corsair/core/constants.ts:15-386]() covering communication, developer infrastructure, data, business, and commerce. Each plugin is a self-contained module exposing typed API endpoint trees, webhook handlers, Zod validation schemas, and local database entity persistence.

This page serves as a high-level parent overview of the plugin ecosystem, structural conventions, and categorization. For in-depth technical specifications, consult the respective child pages.

---

## 9.1. Plugin Anatomy & Request Lifecycle

Every plugin in the Corsair monorepo follows a canonical file layout and architectural pattern. Using reference implementations like Render [packages/render/index.ts:1-240](), Recall.ai, eSputnik, and Enginemailer, plugin packages are structured around predictable components:

*   `index.ts`: The main entry point exporting the plugin factory function, context types, and bound endpoints.
*   `client.ts`: Low-level HTTP transport builders (e.g., `makeRenderRequest`) handling authentication injection and base URLs.
*   `endpoints/`: Typed endpoint modules with Zod input/output validation schemas [packages/render/endpoints/types.ts:1-186]().
*   `schema/`: Entity persistence and Kysely table definitions.
*   `webhooks/`: Inbound event routers, signature verifiers, and tenant matchers.
*   `error-handlers.ts`: Custom error mapping, retry strategies, and rate limit recovery.
*   `plugin-docs.yaml`: Metadata configuration for documentation and Explorer indexing.
*   `tests/`: Comprehensive unit, schema validation [packages/render/schema.test.ts:27-70](), and live API integration tests [packages/render/endpoints.test.ts:156-267]().

```mermaid
graph TD
    subgraph "Plugin Directory"
        A["index.ts"] --> B["client.ts"]
        A --> C["endpoints/"]
        A --> D["schema/"]
        A --> E["webhooks/"]
        A --> F["error-handlers.ts"]
    end

    subgraph "Runtime Execution"
        C --> G["bindEndpointsRecursively"]
        E --> H["processWebhook"]
        D --> I["PluginEntityClient"]
    end

    style A stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
Sources: [packages/render/index.ts:1-240](), [packages/render/endpoints/types.ts:1-186](), [packages/render/schema.test.ts:27-70]()

For details, see [Plugin Anatomy & Request Lifecycle](#9.1).

---

## 9.2. Communication & Productivity Plugins

Communication and productivity plugins manage real-time messaging, calendars, document collaboration, and task tracking. These integrations frequently bind webhooks for live event updates and maintain local state for channels, threads, and documents.

*   **Messaging & Collaboration:** Slack, Microsoft Teams, Telegram, Discord, Google Chat.
*   **Email & Workspace:** Gmail, Outlook, Google Workspace (Calendar, Sheets, Docs, Drive), OneDrive, SharePoint, Dropbox.
*   **Project Tracking:** Notion, Linear, Jira, Todoist, Trello, Asana.

For details, see [Communication & Productivity Plugins](#9.2).

---

## 9.3. Developer, Infrastructure & Data Plugins

Developer and infrastructure plugins provide control planes for cloud hosting, vector databases, source code management, security filtering, and automated web scraping.

*   **Source Control & CI/CD:** GitHub, GitLab, Render, Buildkite, CircleCI.
*   **Data, Search & Vector Stores:** Snowflake, Qdrant, Pinecone, ClickHouse, Neon.
*   **Security & Automation:** DNSFilter, Codacy, Replicate, Apify, AgentQL, Reducto, Browser Use, Mem0.

For details, see [Developer, Infrastructure & Data Plugins](#9.3).

---

## 9.4. Business, Commerce & Marketing Plugins

Business and marketing integrations handle payment gateways, invoicing, applicant tracking systems, e-signatures, customer support desks, and marketing automation campaigns.

*   **Commerce & Payments:** Gumroad, Razorpay, Quaderno, Dodo Payments, Lemonsqueezy.
*   **HR & Operations:** ServiceNow, Lever, Workable, BambooHR, eSignatures, DocuSign.
*   **Marketing & Messaging:** EmailOctopus, eSputnik, Enginemailer, Enigma, FinerWorks, Ticketmaster, Vestaboard, Chaser, ZohoDesk, Instagram, Reddit, Spotify, HTMLtoImage, WakaTime, RetellAI, tl;dv, Bonsai.

For details, see [Business, Commerce & Marketing Plugins](#9.4).

---

## 9.5. Building a Custom Plugin

When a service is not covered by the 400+ built-in packages, developers can scaffold and validate custom plugins using Corsair's authoring workflow. 

The authoring pipeline relies on CLI scaffolding scripts like `generate-plugin.ts` and `generate-plugin-from-json.ts`, automated linting via `validate-plugins.ts`, required `plugin-docs.yaml` metadata, and registration within `BaseProviders` [packages/corsair/core/constants.ts:15-386](). Custom plugins adhere to strict TypeScript tsconfig, tsup bundling, and Jest testing conventions.

For details, see [Building a Custom Plugin](#9.5).

---


<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 7 Supporting Services and Libraries · fetched 2026-11-19 -->

# Supporting Services and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Supporting Services and Libraries domain encompasses auxiliary backend applications, serverless functions, AI integration packages, billing logic, and utility libraries that support the core HumanLayer (RIPTIDE) platform [README.md:1-24](). This parent page provides a high-level architectural overview of these auxiliary modules, which include serverless infrastructure workers, AI-driven assistant tools, Stripe billing integrations, and shared utility packages [README.md:16-22](). 

For detailed technical specifications, implementation guides, and operational workflows, consult the respective child pages:
- [AI Agents Package](#7.1)
- [Billing and Stripe](#7.2)
- [Lambda Jobs and Operational Services](#7.3)
- [Git Attribution and Misc Libraries](#7.4)

---

## 7.1 AI Agents Package

The AI agents package (`packages/ai`) provides intelligent assistant capabilities embedded across the HumanLayer ecosystem. Built on top of the Anthropic SDK and Vercel AI SDK, it powers features such as automated documentation research, session summarization, and task generation [README.md:22-22](). It also includes an evaluation harness designed to test agent prompt resilience and output accuracy.

For detailed documentation on prompt templates, SDK integrations, and evaluation procedures, see [AI Agents Package](#7.1).

### AI Services Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Doc Researcher"] --> B["Session Summarizer"]
        B --> C["Task Generator"]
    end

    subgraph "Code Entity Space (packages/ai)"
        D["packages/ai/src/researcher.ts"] --> E["packages/ai/src/summarizer.ts"]
        E --> F["packages/ai/src/task-gen.ts"]
        G["packages/ai/src/eval-harness.ts"] --> D
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: [README.md:22-22]()

---

## 7.2 Billing and Stripe

The billing domain handles customer subscriptions, plan tiers, and payment processing via Stripe [README.md:22-22](). It spans shared validation modules (`packages/billing`), server-side billing routes in `apps/riptide-api`, and admin UI components [README.md:13-22](). It also supports local testing workflows using Stripe test clocks and CLI integration tools.

For setup guides, webhook verification flows, and pricing tier configurations, see [Billing and Stripe](#7.2).

### Billing Workflow Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Subscription Verification"] --> B["Stripe Webhook Handler"]
        B --> C["Plan Tier Resolution"]
    end

    subgraph "Code Entity Space"
        D["packages/billing/src/stripe.ts"] --> E["apps/riptide-api/src/routes/billing.ts"]
        E --> F["apps/riptide-cloud/src/components/BillingSettings.tsx"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: [README.md:13-22]()

---

## 7.3 Lambda Jobs and Operational Services

Operational infrastructure includes serverless AWS Lambda functions and edge configuration services that handle database migrations, automated server updates, stale daemon sweeps, and periodic database maintenance [README.md:16-16](). These services operate asynchronously to maintain cluster health and state consistency.

| Service App | Primary Role | Reference |
| :--- | :--- | :--- |
| `apps/riptide-migrator` | Executes database migrations in serverless environments. | [README.md:16-16]() |
| `apps/updater-server` | Manages desktop client and CLI binary update distributions. | [README.md:16-16]() |
| `apps/stale-daemon-sweeper` | Reaps inactive daemon hosts and cleans up expired leases. | [README.md:16-16]() |
| `apps/database-maintenance-function` | Performs scheduled vacuuming and index upkeep on Postgres. | [README.md:16-16]() |

For deployment configurations, serverless handlers, and routing rules, see [Lambda Jobs and Operational Services](#7.3).

### Operational Infrastructure Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database Migration Job"] --> B["Stale Daemon Sweeper"]
        B --> C["Updater Server Distribution"]
    end

    subgraph "Code Entity Space"
        D["apps/riptide-migrator/src/index.ts"] --> E["apps/stale-daemon-sweeper/src/main.ts"]
        E --> F["apps/updater-server/src/server.ts"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: [README.md:16-16]()

---

## 7.4 Git Attribution and Misc Libraries

A collection of lightweight shared libraries provides specialized helper utilities across the monorepo [README.md:22-22](). These include `packages/git-attribution` for resolving commit authorship and developer metadata, infrastructure helper packages (`packages/pulumi-helpers`), and shared testing utilities (`packages/test-fixtures`).

For API definitions, helper functions, and usage guidelines, see [Git Attribution and Misc Libraries](#7.4).

Sources: [README.md:22-22]()

---


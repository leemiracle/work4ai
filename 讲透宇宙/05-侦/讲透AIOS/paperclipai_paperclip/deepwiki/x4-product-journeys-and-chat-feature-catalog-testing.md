<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · extra page Product Journeys and Chat Feature Catalog Testing · fetched 2026-11-16 -->

# Product Journeys and Chat Feature Catalog Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chat-catalog-testops.yml](.github/workflows/chat-catalog-testops.yml)
- [.github/workflows/chat-feature-testops-retained-verification.yml](.github/workflows/chat-feature-testops-retained-verification.yml)
- [server/src/__tests__/managed-skill-content.test.ts](server/src/__tests__/managed-skill-content.test.ts)
- [server/src/services/native-runtime/model-rejected-retry.test.ts](server/src/services/native-runtime/model-rejected-retry.test.ts)
- [server/src/services/native-runtime/model-rejected-retry.ts](server/src/services/native-runtime/model-rejected-retry.ts)
- [tests/e2e/board-attachment-receipts.spec.ts](tests/e2e/board-attachment-receipts.spec.ts)
- [tests/e2e/cloud-auth.spec.ts](tests/e2e/cloud-auth.spec.ts)
- [tests/runner-e2e/CHAT-FEATURES.md](tests/runner-e2e/CHAT-FEATURES.md)
- [tests/runner-e2e/PRODUCT-JOURNEYS.md](tests/runner-e2e/PRODUCT-JOURNEYS.md)
- [tests/runner-e2e/case-outcome.ts](tests/runner-e2e/case-outcome.ts)
- [tests/runner-e2e/chat-catalog-consistency.test.ts](tests/runner-e2e/chat-catalog-consistency.test.ts)
- [tests/runner-e2e/chat-catalog-contract.test.ts](tests/runner-e2e/chat-catalog-contract.test.ts)
- [tests/runner-e2e/chat-catalog-contract.ts](tests/runner-e2e/chat-catalog-contract.ts)
- [tests/runner-e2e/chat-catalog-descriptors.json](tests/runner-e2e/chat-catalog-descriptors.json)
- [tests/runner-e2e/chat-catalog-domains/external-assistant-revoke.test.ts](tests/runner-e2e/chat-catalog-domains/external-assistant-revoke.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-assistant-revoke.ts](tests/runner-e2e/chat-catalog-domains/external-assistant-revoke.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret-create-dialog.test.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret-create-dialog.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret-link.test.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret-link.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret-link.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret-link.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret.test.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-company-secret.ts](tests/runner-e2e/chat-catalog-domains/external-company-secret.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret-entry-dialog.test.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret-entry-dialog.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret-link.test.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret-link.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret-link.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret-link.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret-original-deadline.test.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret-original-deadline.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret.test.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret.test.ts)
- [tests/runner-e2e/chat-catalog-domains/external-personal-secret.ts](tests/runner-e2e/chat-catalog-domains/external-personal-secret.ts)
- [tests/runner-e2e/chat-catalog-domains/external-private-browser-worker.ts](tests/runner-e2e/chat-catalog-domains/external-private-browser-worker.ts)
- [tests/runner-e2e/chat-catalog-domains/external-secret-setup-link.ts](tests/runner-e2e/chat-catalog-domains/external-secret-setup-link.ts)
- [tests/runner-e2e/chat-catalog-domains/identity-budget-incidents.test.ts](tests/runner-e2e/chat-catalog-domains/identity-budget-incidents.test.ts)
- [tests/runner-e2e/chat-catalog-domains/internal-private-delegation.test.ts](tests/runner-e2e/chat-catalog-domains/internal-private-delegation.test.ts)
- [tests/runner-e2e/chat-catalog-domains/internal-private-delegation.ts](tests/runner-e2e/chat-catalog-domains/internal-private-delegation.ts)
- [tests/runner-e2e/chat-catalog-domains/internal-tasks.ts](tests/runner-e2e/chat-catalog-domains/internal-tasks.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-active-steering.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-active-steering.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-active-steering.ts](tests/runner-e2e/chat-catalog-domains/runtime-active-steering.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-discard.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-discard.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-discard.ts](tests/runner-e2e/chat-catalog-domains/runtime-discard.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-infrastructure-retry.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-infrastructure-retry.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-infrastructure-retry.ts](tests/runner-e2e/chat-catalog-domains/runtime-infrastructure-retry.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-multiple-handoffs.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-multiple-handoffs.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-multiple-handoffs.ts](tests/runner-e2e/chat-catalog-domains/runtime-multiple-handoffs.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-primary.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-primary.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-primary.ts](tests/runner-e2e/chat-catalog-domains/runtime-primary.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-queue-controls.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-queue-controls.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-queue-controls.ts](tests/runner-e2e/chat-catalog-domains/runtime-queue-controls.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-queue.test.ts](tests/runner-e2e/chat-catalog-domains/runtime-queue.test.ts)
- [tests/runner-e2e/chat-catalog-domains/runtime-queue.ts](tests/runner-e2e/chat-catalog-domains/runtime-queue.ts)
- [tests/runner-e2e/chat-catalog-testops-streaming.mjs](tests/runner-e2e/chat-catalog-testops-streaming.mjs)
- [tests/runner-e2e/chat-catalog-testops-streaming.test.mjs](tests/runner-e2e/chat-catalog-testops-streaming.test.mjs)
- [tests/runner-e2e/chat-completion-testops-api.mjs](tests/runner-e2e/chat-completion-testops-api.mjs)
- [tests/runner-e2e/chat-completion-testops-api.test.mjs](tests/runner-e2e/chat-completion-testops-api.test.mjs)
- [tests/runner-e2e/chat-completion-testops-cli.mjs](tests/runner-e2e/chat-completion-testops-cli.mjs)
- [tests/runner-e2e/chat-completion-testops-contract.d.mts](tests/runner-e2e/chat-completion-testops-contract.d.mts)
- [tests/runner-e2e/chat-completion-testops-contract.mjs](tests/runner-e2e/chat-completion-testops-contract.mjs)
- [tests/runner-e2e/chat-completion-testops-contract.test.mjs](tests/runner-e2e/chat-completion-testops-contract.test.mjs)
- [tests/runner-e2e/chat-completion-testops-host-control.mjs](tests/runner-e2e/chat-completion-testops-host-control.mjs)
- [tests/runner-e2e/chat-feature-testops-api.mjs](tests/runner-e2e/chat-feature-testops-api.mjs)
- [tests/runner-e2e/chat-feature-testops-api.test.mjs](tests/runner-e2e/chat-feature-testops-api.test.mjs)
- [tests/runner-e2e/chat-feature-testops-cli.test.mjs](tests/runner-e2e/chat-feature-testops-cli.test.mjs)
- [tests/runner-e2e/chat-feature-testops-retained-verification.node-test.mjs](tests/runner-e2e/chat-feature-testops-retained-verification.node-test.mjs)
- [tests/runner-e2e/chat-full-catalog-testops-adapter.test.mjs](tests/runner-e2e/chat-full-catalog-testops-adapter.test.mjs)
- [tests/runner-e2e/chat-full-catalog-testops-manifest.d.mts](tests/runner-e2e/chat-full-catalog-testops-manifest.d.mts)
- [tests/runner-e2e/chat-full-catalog-testops-manifest.json](tests/runner-e2e/chat-full-catalog-testops-manifest.json)
- [tests/runner-e2e/chat-full-catalog-testops-manifest.mjs](tests/runner-e2e/chat-full-catalog-testops-manifest.mjs)
- [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs](tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs)
- [tests/runner-e2e/chat-full-catalog-testops-reconcile.mjs](tests/runner-e2e/chat-full-catalog-testops-reconcile.mjs)
- [tests/runner-e2e/chat-linked-question.test.ts](tests/runner-e2e/chat-linked-question.test.ts)
- [tests/runner-e2e/chat-linked-question.ts](tests/runner-e2e/chat-linked-question.ts)
- [tests/runner-e2e/chat-scenarios/recovery.yaml](tests/runner-e2e/chat-scenarios/recovery.yaml)
- [tests/runner-e2e/feedback.test.ts](tests/runner-e2e/feedback.test.ts)
- [tests/runner-e2e/feedback.ts](tests/runner-e2e/feedback.ts)
- [tests/runner-e2e/fixtures/chat-repair-candidate-descriptors.json](tests/runner-e2e/fixtures/chat-repair-candidate-descriptors.json)
- [tests/runner-e2e/journey-features.ts](tests/runner-e2e/journey-features.ts)
- [tests/runner-e2e/playwright-support.config.ts](tests/runner-e2e/playwright-support.config.ts)
- [tests/runner-e2e/product-journeys/agent-flows.ts](tests/runner-e2e/product-journeys/agent-flows.ts)
- [tests/runner-e2e/product-journeys/campaign.test.ts](tests/runner-e2e/product-journeys/campaign.test.ts)
- [tests/runner-e2e/product-journeys/catalog.ts](tests/runner-e2e/product-journeys/catalog.ts)
- [tests/runner-e2e/product-journeys/cloud-onboarding.test.ts](tests/runner-e2e/product-journeys/cloud-onboarding.test.ts)
- [tests/runner-e2e/product-journeys/cloud-onboarding.ts](tests/runner-e2e/product-journeys/cloud-onboarding.ts)
- [tests/runner-e2e/product-journeys/contracts.test.ts](tests/runner-e2e/product-journeys/contracts.test.ts)
- [tests/runner-e2e/product-journeys/launch.ts](tests/runner-e2e/product-journeys/launch.ts)
- [tests/runner-e2e/product-journeys/onboarding-connect.test.ts](tests/runner-e2e/product-journeys/onboarding-connect.test.ts)
- [tests/runner-e2e/product-journeys/onboarding-connect.ts](tests/runner-e2e/product-journeys/onboarding-connect.ts)
- [tests/runner-e2e/product-journeys/onboarding-first-task.test.ts](tests/runner-e2e/product-journeys/onboarding-first-task.test.ts)
- [tests/runner-e2e/product-journeys/onboarding-first-task.ts](tests/runner-e2e/product-journeys/onboarding-first-task.ts)
- [tests/runner-e2e/product-journeys/success-contract.ts](tests/runner-e2e/product-journeys/success-contract.ts)
- [tests/runner-e2e/product-journeys/types.ts](tests/runner-e2e/product-journeys/types.ts)
- [tests/runner-e2e/product-journeys/workspace-deferral.ts](tests/runner-e2e/product-journeys/workspace-deferral.ts)
- [tests/runner-e2e/result-validation.ts](tests/runner-e2e/result-validation.ts)
- [tests/runner-e2e/testops-chat-reporter.mjs](tests/runner-e2e/testops-chat-reporter.mjs)
- [tests/runner-e2e/testops-chat-reporter.test.mjs](tests/runner-e2e/testops-chat-reporter.test.mjs)
- [tests/runner-e2e/testops-chat-retained-verification.mjs](tests/runner-e2e/testops-chat-retained-verification.mjs)

</details>



The product-journey launcher and the chat feature catalog test harness (`tests/runner-e2e/`) provide end-to-end validation for Paperclip. They execute scripted browser journeys and structured chat scenarios against a live running stack, verifying that agent executions, UI controls, API endpoints, and persisted records work correctly under realistic conditions.

---

## 1. The Product-Journey Launcher Architecture

The product-journey launcher orchestrates high-level user workflows (such as creating tasks, running agent loops, handling reviews, and maintaining session continuity) by combining a Playwright browser context with API-driven setup and assertions.

The launcher entry point is `launchProductJourneys` defined in `tests/runner-e2e/product-journeys/launch.ts` [tests/runner-e2e/product-journeys/launch.ts:82-120](). It parses target configurations (`TargetConfig`), establishes an isolated campaign directory, manages lifecycle deadlines, and executes targeted journeys through the `TargetSession` interface [tests/runner-e2e/product-journeys/types.ts:86-150]().

```mermaid
graph TD
    title "Product Journey Launch Flow to Code Entity Mapping"
    NL_Request[""User Journey Command Line Input"" --> Code_Launch["""launchProductJourneys()"" in tests/runner-e2e/product-journeys/launch.ts"]]
    Code_Launch --> Code_Config["""parseTargetConfig()"" in tests/runner-e2e/product-journeys/catalog.ts"]
    Code_Config --> Code_Session["""TargetSession.acquire()"" in tests/runner-e2e/product-journeys/types.ts"]
    Code_Session --> Code_Agent["""runAgentJourney()"" in tests/runner-e2e/product-journeys/agent-flows.ts"]
```

### Key Components and Data Flow
- **Target Configuration (`TargetConfig`)**: Specifies the test mode (`managed-self-hosted`, `existing-cloud`, `new-cloud`), execution environment (`local` or `daytona`), limits, feature baselines, and selected journeys [tests/runner-e2e/product-journeys/types.ts:86-98]().
- **Session Provisioning (`TargetSession`)**: Manages authentication, setup recipes, resource ownership (`own`), evidence collection, and safe teardown [tests/runner-e2e/product-journeys/types.ts:125-143]().
- **Journey Execution**: Dispatches specialized flows such as `runAgentJourney` [tests/runner-e2e/product-journeys/agent-flows.ts:94-95]() or `onboardingFirstTask` [tests/runner-e2e/product-journeys/onboarding-first-task.ts:65](), ensuring assertions run against isolated company and task scopes.

Sources: [tests/runner-e2e/product-journeys/launch.ts:82-120](), [tests/runner-e2e/product-journeys/types.ts:86-150](), [tests/runner-e2e/product-journeys/agent-flows.ts:94-95]()

---

## 2. Chat Feature Catalog and TestOps Manifests

The chat feature catalog scales evaluation coverage across hundreds of scenarios defined in human-readable YAML files [tests/runner-e2e/CHAT-FEATURES.md:3-9](). These scenarios verify how agent chat interactions, routing, permissions, and tool calls behave under test.

Scenarios are organized into domain files under `tests/runner-e2e/chat-scenarios/` [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:13-19](). Their metadata, provenance, and execution expectations are compiled into descriptors (`tests/runner-e2e/chat-catalog-descriptors.json`) and aggregated into the TestOps manifest (`tests/runner-e2e/chat-full-catalog-testops-manifest.json`) [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:9-10]().

```mermaid
graph TD
    title "Chat Scenario YAML to TestOps Manifest Validation"
    NL_Yaml[""Author YAML Scenario Definition"" --> Code_Yaml["""chat-scenarios/*.yaml"" in tests/runner-e2e/chat-scenarios/"]]
    Code_Yaml --> Code_Desc["""chat-catalog-descriptors.json"" in tests/runner-e2e/chat-catalog-descriptors.json"]
    Code_Desc --> Code_Manifest["""chat-full-catalog-testops-manifest.json"" in tests/runner-e2e/chat-full-catalog-testops-manifest.json"]
    Code_Manifest --> Code_Test["""validateFullCatalogManifest()"" in tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs"]
```

### Scenario Declaration and Validation
- **Source YAML Scenarios**: Each scenario defines an `id`, `query`, `context`, and `expected_outcome` [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:23-33]().
- **Descriptor Provenance**: `chat-catalog-descriptors.json` maps scenario IDs to specific domain modules, expected run counts, timeouts, and required credentials [tests/runner-e2e/chat-catalog-descriptors.json:1-23]().
- **Manifest Integrity**: `chat-full-catalog-testops-manifest.test.mjs` runs structural assertions over the full catalog, verifying that scenario counts match, source hashes are valid, and malformed identities or duplicate keys are strictly rejected [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:13-100]().

Sources: [tests/runner-e2e/CHAT-FEATURES.md:3-9](), [tests/runner-e2e/chat-full-catalog-testops-manifest.test.mjs:13-100](), [tests/runner-e2e/chat-catalog-descriptors.json:1-23]()

---

## 3. Execution against a Live Stack and Validation

When executed, the chat catalog and product journey harnesses interact with a fully running Paperclip server, real database instances, and provider mock adapters or live LLM runtimes.

1. **Stack Bootstrap**: The harness spins up or connects to an isolated instance with ephemeral database state.
2. **Fixture Seeding**: Required companies, users, projects, and initial tasks are created via public or internal API helpers [tests/runner-e2e/CHAT-FEATURES.md:66-67]().
3. **Driver Interaction**: The Playwright browser driver or API client inputs the catalog query into Agent Chat or the target UI surface [tests/runner-e2e/CHAT-FEATURES.md:68-69]().
4. **Observation & Grading**: The test runner collects run events, inspects task transition states (e.g., `agentTaskSettled` [tests/runner-e2e/product-journeys/agent-flows.ts:63-66]()), verifies document persistence, and rechecks results after browser reloads [tests/runner-e2e/CHAT-FEATURES.md:11-14]().

Sources: [tests/runner-e2e/CHAT-FEATURES.

---


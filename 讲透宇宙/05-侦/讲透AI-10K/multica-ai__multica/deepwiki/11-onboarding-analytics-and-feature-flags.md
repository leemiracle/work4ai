<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 11 Onboarding, Analytics and Feature Flags · fetched 2026-11-19 -->

# Onboarding, Analytics and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/renderer/src/platform/use-local-runtimes-pending.ts](apps/desktop/src/renderer/src/platform/use-local-runtimes-pending.ts)
- [packages/core/onboarding/index.ts](packages/core/onboarding/index.ts)
- [packages/core/onboarding/step-order.ts](packages/core/onboarding/step-order.ts)
- [packages/core/onboarding/store.ts](packages/core/onboarding/store.ts)
- [packages/core/onboarding/types.ts](packages/core/onboarding/types.ts)
- [packages/views/locales/en/onboarding.json](packages/views/locales/en/onboarding.json)
- [packages/views/locales/ja/onboarding.json](packages/views/locales/ja/onboarding.json)
- [packages/views/locales/ko/onboarding.json](packages/views/locales/ko/onboarding.json)
- [packages/views/locales/zh-Hans/onboarding.json](packages/views/locales/zh-Hans/onboarding.json)
- [packages/views/onboarding/onboarding-flow.tsx](packages/views/onboarding/onboarding-flow.tsx)
- [packages/views/onboarding/steps/step-platform-fork.tsx](packages/views/onboarding/steps/step-platform-fork.tsx)
- [packages/views/onboarding/steps/step-runtime-connect.test.tsx](packages/views/onboarding/steps/step-runtime-connect.test.tsx)
- [packages/views/onboarding/steps/step-runtime-connect.tsx](packages/views/onboarding/steps/step-runtime-connect.tsx)
- [server/internal/analytics/events.go](server/internal/analytics/events.go)
- [server/internal/analytics/events_test.go](server/internal/analytics/events_test.go)
- [server/internal/handler/onboarding.go](server/internal/handler/onboarding.go)
- [server/internal/metrics/business_events.go](server/internal/metrics/business_events.go)
- [server/internal/metrics/labels_pr3.go](server/internal/metrics/labels_pr3.go)
- [server/internal/metrics/labels_pr3_test.go](server/internal/metrics/labels_pr3_test.go)
- [server/internal/metrics/record_event_test.go](server/internal/metrics/record_event_test.go)

</details>



This page provides a high-level overview of the new-user onboarding experience, operational telemetry, and feature-flag plumbing in Multica. For detailed step-by-step implementations, runtime connection specifics, event taxonomies, and feature flag rules, see the child pages:
- [Onboarding Steps and Runtime Connect](#11.1)
- [Analytics, Telemetry and Feature Flags](#11.2)

---

## 1. System Architecture and Boot Sequence

The onboarding system, configuration initialization, and telemetry infrastructure are orchestrated across the frontend client packages and the Go backend. When a client boots up, the `CoreProvider` initializes singletons and establishes the API client [packages/core/platform/core-provider.tsx:79-102](). Concurrently, the `AuthInitializer` mounts to capture signup attribution sources, fetch instance configuration from `/api/config`, and initialize analytics clients [packages/core/platform/auth-initializer.tsx:59-111]().

```mermaid
graph TD
    subgraph "Frontend Runtime"
        CP["CoreProvider [packages/core/platform/core-provider.tsx]"]
        AI["AuthInitializer [packages/core/platform/auth-initializer.tsx]"]
        OF["OnboardingFlow [packages/views/onboarding/onboarding-flow.tsx]"]
    end

    subgraph "Backend API"
        GC["Handler.GetConfig [server/internal/handler/config.go]"]
        CO["Handler.CompleteOnboarding [server/internal/handler/onboarding.go]"]
        FF["featureflags.EvaluateFrontendPublicFlags [server/internal/featureflags/keys.go]"]
    end

    CP -- "initCore / ApiClient" --> AI
    AI -- "GET /api/config" --> GC
    GC -- "evaluates" --> FF
    OF -- "PATCH /api/me/onboarding" --> CO
```

The above diagram illustrates the key components involved during initialization. The `CoreProvider` prepares the API client and shared stores. The `AuthInitializer` fetches runtime configuration and initializes analytics telemetry such as PostHog when enabled by server config. The `/api/config` endpoint serves public runtime configuration including feature flags, enabling client behavior adaptation without rebuilds. The onboarding UI (`OnboardingFlow`) interacts with backend handlers to persist onboarding progress and user data.

Sources: [packages/core/platform/core-provider.tsx:79-102](), [packages/core/platform/auth-initializer.tsx:59-111](), [server/internal/handler/config.go:103-127](), [server/internal/featureflags/keys.go:72-81](), [server/internal/handler/onboarding.go:69-128]()

---

## 2. Onboarding Experience Overview

Multica’s onboarding flow guides new users through profile setup, workspace creation, and AI runtime connection. It is orchestrated as a multi-step sequence within the `OnboardingFlow` React component, which manages state across these main phases:

- **Welcome & Introduction** — The initial entry screen offers a friendly intro to Multica’s AI-driven workspace model with an option to skip if already onboarded. This is handled by the `StepWelcome` component [packages/views/locales/en/onboarding.json:15-45]().
- **Questionnaire** — Gathering user background including role, source, and intended use cases. Answers persist in user metadata to prefill on return. The `StepAboutYou` component manages this [packages/views/locales/en/onboarding.json:61-107]().
- **Workspace Setup** — Enables creation of a new workspace or continuation with an existing one, including URL slug and issue prefix configuration. This step is managed by `StepWorkspace` [packages/views/locales/en/onboarding.json:134-163]().
- **Runtime and Agent Setup** — Users install or connect AI agent runtimes (e.g., local CLI agents like Claude or Codex). Desktop clients scan for local runtimes automatically. This involves `StepPlatformFork` for web clients and `StepRuntimeConnect` for desktop clients [packages/views/onboarding/steps/step-platform-fork.tsx:31-49](), [packages/views/onboarding/steps/step-runtime-connect.tsx:40-46]().

Transitions between these steps use the `OnboardingFlow` component [packages/views/onboarding/onboarding-flow.tsx:161-164]() that handles loading states and persistence. On completion, the workflow can take one of several exit paths: launching the real agent chat runtime, skipping runtime connection, or proceeding with an existing workspace [packages/views/onboarding/onboarding-flow.tsx:127-156](). The `completeOnboarding` function is called to mark the user as onboarded [packages/core/onboarding/store.ts]().

For detailed walkthroughs of each onboarding step component, CLI installation instructions, and backend persistence logic, see [Onboarding Steps and Runtime Connect](#11.1).

Sources: [packages/views/onboarding/onboarding-flow.tsx:127-156](), [packages/views/onboarding/steps/step-runtime-connect.tsx:68-158](), [server/internal/handler/onboarding.go:69-128](), [packages/views/locales/en/onboarding.json:15-45](), [packages/views/locales/en/onboarding.json:61-107](), [packages/views/locales/en/onboarding.json:134-163](), [packages/views/onboarding/steps/step-platform-fork.tsx:31-49](), [packages/views/onboarding/steps/step-runtime-connect.tsx:40-46](), [packages/core/onboarding/store.ts]()

---

## 3. Configuration, Telemetry and Feature Flags

The Multica server exposes a public endpoint `/api/config` that delivers build/runtime configuration and feature flag states to the client at startup [server/internal/handler/config.go:103-127](). This setup supports dynamic adaptation of UI elements (e.g., signup enablement, workspace creation availability, Google OAuth setup) without requiring frontend rebuilds for self-hosted deployments.

```mermaid
graph TD
    subgraph "Backend Config Space"
        GC["Handler.GetConfig (config API) [server/internal/handler/config.go]"]
        FFK["featureflags.EvaluateFrontendPublicFlags [server/internal/featureflags/keys.go]"]
        AE["analytics.EnvironmentFromEnv [server/internal/analytics/events.go]"]
    end

    subgraph "Frontend Client Space"
        AI["AuthInitializer [packages/core/platform/auth-initializer.tsx]"]
        CS["configStore [packages/core/config/index.ts]"]
        PH["initAnalytics [packages/core/analytics]"]
    end

    GC -- "returns AppConfig JSON" --> AI
    AI -- "sets configStore" --> CS
    AI -- "initializes PostHog if key present" --> PH
    GC -- "reads feature flags" --> FFK
    GC -- "reads PostHog env" --> AE
```

**Feature Flags**  
Multica uses a structured set of feature flags to gate experimental or rollout features such as `BillingWorkspaceSubscriptions`, `ComposioMCPApps` (agent app management UI), and early plugins infrastructure (`PluginsV1`) [server/internal/featureflags/keys.go:9-54](). Flags are evaluated server-side and their boolean states are safely exposed in the public config JSON.

**Telemetry & Metrics**  
Server-side events are tracked for business metrics primarily via Prometheus counters. A categorized set of events (`metricsOnlyEvents`) are intentionally excluded from PostHog to reduce redundancy and privacy risk. As of MUL-4127, PostHog is no longer used for server-side product analytics; all server-side events are now metrics-only, recorded to Prometheus [server/internal/analytics/events.go:36-83](). PostHog on the frontend mainly captures client-side telemetry such as errors and exceptions.

**Dynamic Runtime Configuration**  
Other config properties include CDN domain/signing flags for secure media URLs, daemon server URLs for local runtime integration, and workspace creation toggles for controlled self-hosted environments. Config changes propagate reactively via `configStore` on the frontend to enable adaptive UI features without redeploys [packages/core/config/index.ts](). 

For a comprehensive breakdown of the PostHog analytics client, event taxonomy, business metrics instrumentation, self-hosted telemetry options, and core feature-flag keys and usage, see the [Analytics, Telemetry and Feature Flags](#11.2) child page.

Sources: [server/internal/handler/config.go:103-127](), [server/internal/featureflags/keys.go:9-54](), [server/internal/analytics/events.go:36-83](), [packages/core/platform/auth-initializer.tsx:59-111](), [packages/core/config/index.ts]()

---

# Additional Diagrams: Bridging Natural Language Space to Code Entities

### Diagram 1: Onboarding User Journey to Code Components

```mermaid
graph LR
    "User" --> "Welcome Screen"
    "Welcome Screen" --> "Questionnaire Form"
    "Questionnaire Form" --> "Workspace Selection / Creation"
    "Workspace Selection / Creation" --> "Runtime Setup Instructions"
    "Runtime Setup Instructions" --> "Runtime Connection & Agent Launch"

    "Welcome Screen" --->|React Component| StepWelcome["StepWelcome (react component) [packages/views/onboarding/steps/step-welcome.tsx]"]
    "Questionnaire Form" --->|React Component| StepAboutYou["StepAboutYou (react component) [packages/views/onboarding/steps/step-about-you.tsx]"]
    "Workspace Selection / Creation" --->|React Component| StepWorkspace["StepWorkspace (react component) [packages/views/onboarding/steps/step-workspace.tsx]"]
    "Runtime Setup Instructions" --->|React Component| StepPlatformFork["StepPlatformFork (react component) [packages/views/onboarding/steps/step-platform-fork.tsx]"]
    "Runtime Connection & Agent Launch" --->|React Component| StepRuntimeConnect["StepRuntimeConnect (react component) [packages/views/onboarding/steps/step-runtime-connect.tsx]"]

    StepWelcome --> OnboardingFlow["OnboardingFlow (state machine controller) [packages/views/onboarding/onboarding-flow.tsx]"]
    OnboardingFlow --> BackendOnboardingHandler["Onboarding backend handler [server/internal/handler/onboarding.go]"]
```

This diagram connects the user's natural mental flow through onboarding to the React components managing each step and backend persistence handlers responsible for saving progress and configuring runtimes.

Sources: [packages/views/onboarding/steps/step-welcome.tsx](), [packages/views/onboarding/steps/step-about-you.tsx](), [packages/views/onboarding/steps/step-workspace.tsx](), [packages/views/onboarding/steps/step-platform-fork.tsx](), [packages/views/onboarding/steps/step-runtime-connect.tsx](), [packages/views/onboarding/onboarding-flow.tsx](), [server/internal/handler/onboarding.go]()

### Diagram 2: Telemetry and Feature Flags Code Mapping

```mermaid
graph TD
    "Frontend Client" --> CoreProvider["CoreProvider (API Client Setup) [packages/core/platform/core-provider.tsx]"]
    CoreProvider --> AuthInitializer["AuthInitializer (Config + Analytics Init) [packages/core/platform/auth-initializer.tsx]"]
    AuthInitializer --> ConfigStore["configStore (runtime config) [packages/core/config/index.ts]"]
    AuthInitializer --> AnalyticsInit["PostHog Init [packages/core/analytics]"]

    "Backend Server" --> ConfigHandler["Handler.GetConfig (config API) [server/internal/handler/config.go]"]
    ConfigHandler --> FeatureFlags["featureflags.EvaluateFrontendPublicFlags (flags eval) [server/internal/featureflags/keys.go]"]
    ConfigHandler --> AnalyticsEnv["analytics.EnvironmentFromEnv (telemetry env) [server/internal/analytics/events.go]"]
```

This illustrates how the frontend initialization logic integrates with backend APIs to retrieve configuration, evaluate feature flags, and initialize telemetry for client sessions.

Sources: [packages/core/platform/core-provider.tsx](), [packages/core/platform/auth-initializer.tsx](), [packages/core/config/index.ts](), [packages/core/analytics](), [server/internal/handler/config.go](), [server/internal/featureflags/keys.go](), [server/internal/analytics/events.go]()

---

This overview sketches the interactions and high-level components for onboarding, runtime connectivity, analytics, and feature flag evaluation in Multica. For detailed usage, implementation, and testing patterns, refer to the dedicated child pages linked at the top.

Sources:  
- [packages/core/platform/core-provider.tsx:79-102]()  
- [packages/core/platform/auth-initializer.tsx:59-111]()  
- [packages/views/onboarding/onboarding-flow.tsx:127-156]()  
- [packages/views/onboarding/steps/step-runtime-connect.tsx:68-158]()  
- [server/internal/handler/onboarding.go:69-128]()  
- [server/internal/handler/config.go:103-127]()  
- [server/internal/featureflags/keys.go:9-54]()  
- [server/internal/analytics/events.go:36-83]()  
- [packages/core/config/index.ts]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 7 Onboarding & First-Run Experience · fetched 2026-11-19 -->

# Onboarding & First-Run Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/onboarding.md](docs/verification/onboarding.md)
- [scripts/testing/cloud-welcome-preview.tsx](scripts/testing/cloud-welcome-preview.tsx)
- [scripts/verify-cloud-welcome.ts](scripts/verify-cloud-welcome.ts)
- [scripts/verify-onboarding-ui.ts](scripts/verify-onboarding-ui.ts)
- [server/routes/setup-import.test.ts](server/routes/setup-import.test.ts)
- [server/routes/setup-import.ts](server/routes/setup-import.ts)
- [server/setup-import.e2e.test.ts](server/setup-import.e2e.test.ts)
- [server/setup-import.test.ts](server/setup-import.test.ts)
- [server/setup-import.ts](server/setup-import.ts)
- [server/toml-lite.test.ts](server/toml-lite.test.ts)
- [server/toml-lite.ts](server/toml-lite.ts)
- [shared/setup-import.ts](shared/setup-import.ts)
- [src/components/onboarding/WelcomeFlow.test.ts](src/components/onboarding/WelcomeFlow.test.ts)
- [src/components/onboarding/WelcomeFlow.tsx](src/components/onboarding/WelcomeFlow.tsx)
- [src/lib/onboarding.test.ts](src/lib/onboarding.test.ts)
- [src/lib/onboarding.ts](src/lib/onboarding.ts)
- [src/lib/setup-import.test.ts](src/lib/setup-import.test.ts)
- [src/lib/setup-import.ts](src/lib/setup-import.ts)
- [src/onboarding-preview.tsx](src/onboarding-preview.tsx)

</details>



The onboarding and first-run experience establishes the initial state of OpenMausBot upon launch. It guides users through welcome flows, engine verification via the harness server, native operating system permissions provisioning, and cloud backend choice.

This is a parent page. For deep technical details, refer to the child pages:
- [Desktop Onboarding Flow](#7.1) — src/components/onboarding/ steps, MausBotWelcome, engine detection via `/api/instances`, TCC permission polling, setup suggestions and initial greeting.
- [Analytics & Diagnostics](#7.2) — src/lib/analytics.ts PostHog funnel events, opt-out, desktop prefs, electron/diagnostics.mjs redacted log export, update error reporting.

---

## 1. Desktop Onboarding Flow

The desktop onboarding process is structured as a multi-step guided sequence implemented primarily within the React component tree under `src/components/onboarding/` [src/components/onboarding/WelcomeFlow.tsx:51-105](). The welcome flow handles binary verification through `/api/instances`, profile initialization via `nameFromComputer`, and transitions into the Chief of Staff chat interface upon completion [src/components/onboarding/WelcomeFlow.tsx:19-29](). 

Additionally, the onboarding process incorporates setup detection (`server/setup-import.ts`) to optionally bring in existing configurations, skills, and MCP servers from other local AI tools without exposing sensitive credentials or chat histories [server/setup-import.ts:1-10](). For comprehensive technical details on step progression, state machine transitions, and persistent drafts, see [Desktop Onboarding Flow](#7.1).

Title: First-Run Welcome Flow Architecture
```mermaid
graph TD
    subgraph "Frontend Space (React)"
        WF["WelcomeFlow.tsx"]
        MBW["MausBotWelcome.tsx"]
    end

    subgraph "Harness Server API"
        CFG["/api/config"]
        INS["/api/instances"]
        IMP["/api/setup-import"]
    end

    subgraph "State & Storage Space"
        ONB["OnboardingStatus (src/lib/onboarding.ts)"]
        DRF["readWelcomeDraft() / saveWelcomeDraft()"]
    end

    WF -->|reads/writes| CFG
    WF -->|polls instances| INS
    WF -->|imports setup| IMP
    WF -->|persists draft| DRF
    MBW -->|checks due status| ONB
```

**Sources:**
- [src/components/onboarding/WelcomeFlow.tsx:19-105]()
- [src/lib/onboarding.ts:1-58]()
- [server/setup-import.ts:1-10]()

---

## 2. Analytics & Diagnostics

Telemetry and error reporting are integrated into the first-run experience to track installation funnels while strictly preserving user privacy. Analytics are managed via `src/lib/analytics.ts` using a write-only PostHog public key, with autocapture explicitly disabled to prevent capturing sensitive conversation text or UI states [src/lib/analytics.ts:1-10](). Users can opt out of telemetry at any time via application settings, triggering immediate capture disabling [src/lib/analytics.ts:48-68]().

Additionally, system diagnostics and redacted log exports assist in troubleshooting engine verification failures or update errors [electron/diagnostics.mjs](). For deep technical details on funnel events, opt-out states, and log redaction pipelines, see [Analytics & Diagnostics](#7.2).

Title: Analytics and Telemetry Pipeline Architecture
```mermaid
graph TD
    subgraph "Client Telemetry Space"
        ANL["src/lib/analytics.ts"]
        LOC["localStorage (omb-analytics-opt-out)"]
        PH["posthog.init()"]
    end

    subgraph "Diagnostics Space"
        DIAG["electron/diagnostics.mjs"]
        LOG["Redacted Log Export"]
    end

    ANL -->|checks opt-out status| LOC
    ANL -->|conditions initialization| PH
    DIAG -->|gathers & strips secrets| LOG
```

**Sources:**
- [src/lib/analytics.ts:1-68]()

---


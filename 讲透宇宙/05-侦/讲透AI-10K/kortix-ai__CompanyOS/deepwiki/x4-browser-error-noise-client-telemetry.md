<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · extra page Browser Error Noise & Client Telemetry · fetched 2026-11-19 -->

# Browser Error Noise & Client Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/app/[locale]/(public)/share/session/[token]/page.tsx](apps/web/src/app/[locale]/(public)/share/session/[token]/page.tsx)
- [apps/web/src/app/[locale]/(public)/share/session/[token]/start-session.test.tsx](apps/web/src/app/[locale]/(public)/share/session/[token]/start-session.test.tsx)
- [apps/web/src/hooks/marketplace.ts](apps/web/src/hooks/marketplace.ts)
- [apps/web/src/lib/agent-discovery.test.ts](apps/web/src/lib/agent-discovery.test.ts)
- [apps/web/src/lib/agent-discovery.ts](apps/web/src/lib/agent-discovery.ts)
- [apps/web/src/lib/analytics/gtm.test.ts](apps/web/src/lib/analytics/gtm.test.ts)
- [apps/web/src/lib/analytics/posthog-config.ts](apps/web/src/lib/analytics/posthog-config.ts)
- [apps/web/src/lib/analytics/url-policy.ts](apps/web/src/lib/analytics/url-policy.ts)
- [apps/web/src/lib/auth-token.test.ts](apps/web/src/lib/auth-token.test.ts)
- [apps/web/src/lib/auth-token.ts](apps/web/src/lib/auth-token.ts)
- [apps/web/src/lib/browser-error-noise.test.mts](apps/web/src/lib/browser-error-noise.test.mts)
- [apps/web/src/lib/browser-noise/golden-verdicts.json](apps/web/src/lib/browser-noise/golden-verdicts.json)
- [apps/web/src/lib/marketplace-client.ts](apps/web/src/lib/marketplace-client.ts)
- [packages/ui/src/internal/lib/browser-error-noise.ts](packages/ui/src/internal/lib/browser-error-noise.ts)
- [packages/ui/src/internal/lib/browser-noise/csp-eval.test.ts](packages/ui/src/internal/lib/browser-noise/csp-eval.test.ts)
- [packages/ui/src/internal/lib/browser-noise/google-jsloader.test.ts](packages/ui/src/internal/lib/browser-noise/google-jsloader.test.ts)
- [packages/ui/src/internal/lib/browser-noise/host-browser-bridge.test.ts](packages/ui/src/internal/lib/browser-noise/host-browser-bridge.test.ts)
- [packages/ui/src/internal/lib/browser-noise/rules/injected-scripts.ts](packages/ui/src/internal/lib/browser-noise/rules/injected-scripts.ts)
- [packages/ui/src/internal/lib/browser-noise/rules/old-browsers.ts](packages/ui/src/internal/lib/browser-noise/rules/old-browsers.ts)
- [packages/ui/src/internal/lib/browser-noise/rules/rejections.ts](packages/ui/src/internal/lib/browser-noise/rules/rejections.ts)
- [packages/ui/src/internal/lib/browser-noise/rules/webview.ts](packages/ui/src/internal/lib/browser-noise/rules/webview.ts)
- [packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts](packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts)

</details>



## Purpose and Scope
This page details the implementation of client-side error filtering, noise suppression rules, golden verdicts, analytics configuration (PostHog and URL sanitization), and Supabase auth token management with epoch-based deduplication within the Kortix CompanyOS web frontend (`apps/web` and `@packages/ui`).

---

## 1. Browser Error Noise Architecture & Suppression Rules

Client-side error tracking surfaces a high volume of unactionable third-party noise, extension errors, browser-specific quirk rejections, and benign runtime states. Kortix CompanyOS centralizes error filtering into two primary evaluation gates: `shouldIgnoreBrowserRuntimeNoise` (for `window.onerror`, `unhandledrejection`, and local boundaries) and `shouldIgnoreSentryBrowserNoise` (for Sentry `beforeSend` client/server/edge configurations).

These functions consult a shared array of rule modules defined in `packages/ui/src/internal/lib/browser-noise/rules/*` and orchestrated via `packages/ui/src/internal/lib/browser-error-noise.ts` [packages/ui/src/internal/lib/browser-error-noise.ts:17-30](). Each rule evaluates evidence against specific patterns, ensuring that genuine application errors—such as React hydration failures (#425) or undefined variable reads—continue to page error tracking.

```mermaid
graph TD
    subgraph "Error Sources"
        A["window.onerror"]
        B["unhandledrejection"]
        C["Sentry beforeSend"]
    end

    subgraph "Evaluation Gates"
        D["shouldIgnoreBrowserRuntimeNoise<br/>packages/ui/src/internal/lib/browser-error-noise.ts:138"]
        E["shouldIgnoreSentryBrowserNoise<br/>packages/ui/src/internal/lib/browser-error-noise.ts:143"]
    end

    subgraph "Rule Engine & Families"
        F["NOISE_RULES<br/>packages/ui/src/internal/lib/browser-error-noise.ts:119"]
        G["MESSAGE_RULES & STORAGE_RULES"]
        H["INJECTED_SCRIPT_RULES<br/>OneTrust / Vector Pixel"]
        I["REACT_RULES & REJECTION_RULES"]
    end

    A --> D
    B --> D
    C --> E
    D --> F
    E --> F
    F --> G
    F --> H
    F --> I

    classDef default stroke:#000,fill:#fff;
```
*Sources: `packages/ui/src/internal/lib/browser-error-noise.ts:17-150`*

For instance, third-party cookie consent SDKs like OneTrust inject bootstrap stubs (`otSDKStub.js`) that may encounter empty bodies or truncated responses on older browsers, triggering unhandled JSON parse exceptions. The noise suppressor requires both the exact error message and the presence of the OneTrust frame while maintaining a negative guard to preserve first-party parsing errors [packages/ui/src/internal/lib/browser-noise/rules/injected-scripts.ts:108-120]().

Sources: `packages/ui/src/internal/lib/browser-error-noise.ts:1-150`, `packages/ui/src/internal/lib/browser-noise/rules/injected-scripts.ts:1-120`, `apps/web/src/lib/browser-error-noise.test.mts:1-86`

---

## 2. Golden Verdicts & Test Infrastructure

To prevent regressions in noise filtering, Kortix maintains a dataset of golden verdicts [apps/web/src/lib/browser-noise/golden-verdicts.json:1-41]() and test suites that validate individual rules against known production exceptions.

```mermaid
graph TD
    subgraph "Test Execution Space"
        J["browser-error-noise.test.mts<br/>apps/web/src/lib/browser-error-noise.test.mts:1"]
        K["vector-pixel.test.ts<br/>packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts:1"]
    end

    subgraph "Verification Assets"
        L["golden-verdicts.json<br/>apps/web/src/lib/browser-noise/golden-verdicts.json:1"]
    end

    subgraph "Evaluation Assertions"
        M["shouldIgnoreSentryBrowserNoise()"]
        N["isTrackingPixelResponseJsonNoise()"]
    end

    J --> M
    K --> N
    L -.- J
    L -.- K

    classDef default stroke:#000,fill:#fff;
```
*Sources: `apps/web/src/lib/browser-error-noise.test.mts:1-115`, `apps/web/src/lib/browser-noise/golden-verdicts.json:1-41`, `packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts:1-76`*

Test assertions verify that Safari runtime messaging noise (`Invalid call to runtime.sendMessage(). Tab not found.`) or tracking pixel `Response.json()` rejections are successfully suppressed, whereas de-minified first-party bundle exceptions bypass the filter [apps/web/src/lib/browser-error-noise.test.mts:68-115](), [packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts:47-76]().

Sources: `apps/web/src/lib/browser-error-noise.test.mts:1-115`, `apps/web/src/lib/browser-noise/golden-verdicts.json:1-41`, `packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts:1-76`

---

## 3. Client Telemetry & Analytics Configuration (PostHog & Sanitization)

Client analytics inside `apps/web` are governed by strict host boundaries, consent checks, and URL scrubbing policies to prevent customer data leakage [apps/web/src/lib/analytics/posthog-config.ts:1-18]() [apps/web/src/lib/analytics/posthog-config.ts:103-106]().

```mermaid
graph TD
    subgraph "Telemetry Pipeline"
        O["Browser Navigation / Event"] --> P["posthogProjectForHost()<br/>apps/web/src/lib/analytics/posthog-config.ts:58"]
        P --> Q{"Is Production Host?"}
        Q -->|Yes| R["Use POSTHOG_PROJECT_KEY"]
        Q -->|No/Local| S{"Local Key Provided?"}
        S -->|Yes| T["Use Local Key"]
        S -->|No| U["Drop Telemetry Event"]
        
        R --> V["readAnalyticsConsent()<br/>apps/web/src/lib/analytics/posthog-config.ts:80"]
        T --> V
        
        V --> W{"CookieYes Consent Granted?"}
        W -->|Yes| X["sanitizeUrl()<br/>apps/web/src/lib/analytics/posthog-config.ts:205"]
        W -->|No| Y["Keep IDs In Memory Only"]
        
        X --> Z["routeTemplate()<br/>apps/web/src/lib/analytics/posthog-config.ts:188"]
        Z --> AA["Dispatch to /ingest"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: `apps/web/src/lib/analytics/posthog-config.ts:58-205`*

### Key Telemetry Functions
* `posthogProjectForHost(hostname, localKey)`: Validates hostnames against production targets (`kortix.com`) or verifies local keys starting with `phc_` [apps/web/src/lib/analytics/posthog-config.ts:58-69]().
* `readAnalyticsConsent(cookieHeader)`: Parses CookieYes consent structures to verify if analytics cookies are granted or denied [apps/web/src/lib/analytics/posthog-config.ts:80-101]().
* `routeTemplate(pathname)`: Replaces dynamic identifiers, slugs, and file names with `:id` on private routes to ensure user data is abstracted [apps/web/src/lib/analytics/posthog-config.ts:188-198]().

Sources: `apps/web/src/lib/analytics/posthog-config.ts:1-214`

---

## 4. Auth Tokens in Browser, Deduplication & Epoch Safety

Client components interacting with sandboxes and APIs retrieve Supabase JWTs via `getSupabaseAccessToken()` [apps/web/src/lib/auth-token.ts:81-141](). To prevent redundant parallel network roundtrips during initial hydration, the module provides in-flight promise deduplication combined with `authEpoch` generation tracking [apps/web/src/lib/auth-token.ts:39-60]().

```mermaid
graph TD
    subgraph "Auth Request Flow"
        AB["getSupabaseAccessToken()<br/>apps/web/src/lib/auth-token.ts:81"] --> AC{"Bootstrap Token Set?"}
        AC -->|Yes| AD["Return bootstrapToken"]
        AC -->|No| AE{"Token Within TTL (30s)?"}
        AE -->|Yes| AF["Return cachedToken"]
        AE -->|No| AG{"Inflight Fetch Active?"}
        
        AG -->|Yes| AH["Piggyback on inflight Promise<br/>Share inflightEpoch"]
        AG -->|No| AI["Capture inflightEpoch = authEpoch<br/>Start fetchTokenImpl()"]
        
        AI --> AJ["Await pending fetch"]
        AH --> AJ
        
        AJ --> AK{"authEpoch === epochAtStart?"}
        AK -->|No| AL["Discard Stale Result<br/>Verify sign-out / clear fences"]
        AK -->|Yes| AM["Cache Token & Commit"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: `apps/web/src/lib/auth-token.ts:81-141`*

### Epoch Invalidation Safety
When an authoritative write occurs (such as sign-out, token refresh, or a 401 recovery via `setCachedAuthToken(null)`), `authEpoch` increments [apps/web/src/lib/auth-token.ts:39-50](). If an in-flight token fetch resolves after an invalidation event, its result is discarded rather than overwriting the new identity state [apps/web/src/lib/auth-token.test.ts:99-123]().

Sources: `apps/web/src/lib/auth-token.ts:1-158`, `apps/web/src/lib/auth-token.test.ts:1-160`

---


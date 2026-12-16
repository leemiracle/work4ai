<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 10 Infrastructure & Security · fetched 2026-11-12 -->

# Infrastructure & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/dependabot.yml
- .github/workflows/ci.yml
- app/api/api-status/route.ts
- app/api/auth/lib.ts
- app/api/comic/crop/route.ts
- [app/api/projects/[id]/health/route.ts](app/api/projects/[id]/health/route.ts)
- [app/api/series/[id]/health/route.ts](app/api/series/[id]/health/route.ts)
- app/api/serve-file/route.ts
- app/api/tools/url-to-brief/route.ts
- components/create/engine-weather.tsx
- e2e/publish.spec.ts
- lib/asset-storage.ts
- lib/comic-crop.ts
- lib/consumer-gate/baseline.ts
- lib/engine-capability-notes.ts
- lib/film-health-io.ts
- lib/film-health.ts
- lib/plan-gate.ts
- lib/ssrf-guard.ts
- package-lock.json
- scripts/license-check.mjs
- services/voice-clone.service.ts
- tests/plan-gate.test.ts
- tests/v12-153-film-health.test.ts
- tests/v12-161-weather-pulse.test.ts
- tests/v12-216-capability-notes.test.ts
- tests/v12-219-secret-hardening.test.ts
- tests/v12-235-ssrf-redirect.test.ts
- tests/v12-239-recheck5.test.ts

</details>



This section covers the foundational layers of the Wind Comic platform, focusing on how the system ensures data integrity, protects against common web vulnerabilities (like SSRF and IDOR), manages user access through a multi-tier subscription model, and maintains system health via real-time observability and CI/CD governance.

### System Security & Identity Diagram

The following diagram illustrates the relationship between security entities, such as JWT secrets, SSRF guards, and the file signing system.

```mermaid
graph TD
    subgraph "Auth & Identity"
        A["JWT_SECRET"] -- "signs" --> B["signToken"]
        B -- "extracts" --> C["getUserFromRequest"]
        C -- "validates" --> D["checkPlan"]
    end

    subgraph "Asset Protection"
        E["serve-file API"] -- "calls" --> F["verifyServeFileSig"]
        E -- "calls" --> G["safeFetch"]
        G -- "validates" --> H["isBlockedIp"]
        G -- "validates" --> I["normalizeHost"]
    end

    subgraph "Storage Entities"
        J["persistAsset"] -- "hashes" --> K["SHA-256 Key"]
        K -- "resolves" --> L["resolveByKey"]
    end

    D -- "Gatekeeper" --> E
    C -- "Identity Context" --> E
```
**Sources:** [app/api/auth/lib.ts:49-80](), [lib/ssrf-guard.ts:27-71](), [lib/asset-storage.ts:140-143](), [lib/plan-gate.ts:43-69]().

---

### 1. Authentication, Authorization & Plan Gates
Wind Comic uses a JWT-based session management system. It employs a **dual-read strategy** for authentication, prioritizing `Authorization: Bearer` headers while falling back to `HttpOnly` cookies for compatibility with SSE (Server-Sent Events) [app/api/auth/lib.ts:121-137]().

To prevent security regressions, the system implements **Secret Hardening**:
*   **Weak Secret Blacklist**: A set of known placeholder secrets (e.g., `change_me_...`) is checked at runtime [app/api/auth/lib.ts:16-32]().
*   **Fail-Fast Mechanism**: In `production` environments, the system will refuse to start if the `JWT_SECRET` is missing or matches a weak entry [app/api/auth/lib.ts:53-63]().
*   **Subscription Tiers**: A 4-tier system (`free`, `creator`, `pro`, `enterprise`) gates features like 4K exports and long-duration video generation [lib/plan-gate.ts:22-30](), [lib/plan-gate.ts:102-114]().

For details, see [Authentication, Authorization & Plan Gates](#10.1).

---

### 2. Asset Storage & SSRF Protection
The platform uses a **Content-Addressable Storage (CAS)** system. Every generated asset (image, video, or audio) is hashed using SHA-256 to create a unique, immutable key [lib/asset-storage.ts:85-87]().

Security for external resource fetching is managed by `safeFetch`, which provides:
*   **SSRF Guard**: A two-layer defense that validates IP literals (blocking `127.0.0.1`, `169.254.169.254`, etc.) and performs DNS-layer resolution to prevent DNS rebinding attacks [lib/ssrf-guard.ts:14-22]().
*   **Redirect Chain Validation**: Each hop in a redirect chain is re-verified against the blocklist [app/api/serve-file/route.ts:65-67]().
*   **File Signing**: Access to local paths via the `serve-file` API requires an HMAC signature (`sig`) to prevent IDOR (Insecure Direct Object Reference) and path traversal [app/api/serve-file/route.ts:115-119]().

For details, see [Asset Storage & SSRF Protection](#10.2).

---

### 3. Observability & CI/CD Governance
Wind Comic monitors provider health and infrastructure integrity through several specialized tools:
*   **Engine Weather (引擎天气)**: A real-time dashboard component that displays the health of AI providers (Minimax, Kling, Midjourney) based on recent failure rates and quota alerts [app/api/api-status/route.ts:21-41](), [components/create/engine-weather.tsx:25-45]().
*   **Film Health**: FFprobe-based diagnostics to detect corrupted video frames or audio sync issues.
*   **Consumer Gate**: A baseline snapshot system in CI that prevents new bypasses of security guards [lib/consumer-gate/baseline.ts:1-10]().
*   **CI/CD Pipeline**: Automated checks for type safety, unit tests, E2E smoke tests (Playwright), and license compliance [ .github/workflows/ci.yml:16-79]().

For details, see [Observability, Health Monitoring & CI/CD](#10.3).

---

### Infrastructure Code Map

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `getUserFromRequest` | [app/api/auth/lib.ts:125-137]() | Extracts user identity from headers/cookies. |
| `safeFetch` | [lib/ssrf-guard.ts:175-200]() | Securely fetches remote assets with IP/DNS checks. |
| `persistAsset` | [lib/asset-storage.ts:140-209]() | Downloads and hashes assets for local persistence. |
| `checkPlan` | [lib/plan-gate.ts:43-69]() | Validates user tier against feature requirements. |
| `verifyServeFileSig` | [lib/serve-file-sign.ts:1-20]() | Verifies HMAC signatures for local file access. |
| `listActiveQuotaAlerts`| [app/api/api-status/route.ts:11-18]() | Queries the DB for active provider outages. |

**Sources:** [app/api/auth/lib.ts:125](), [lib/ssrf-guard.ts:175](), [lib/asset-storage.ts:140](), [lib/plan-gate.ts:43](), [app/api/api-status/route.ts:11]().

---

